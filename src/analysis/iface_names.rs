//! Real method-name recovery for **registered** interfaces.
//!
//! Registered interfaces (`synthetic: false`) are reached by walking a live
//! singleton, so their slots carry an RVA but no name. The Pattern database
//! names *some* of them (see [`super::recover_names`]); the rest are recovered
//! here, purely from evidence inside the current binary:
//!
//! * **A — slot cross-reference.** Any table in the dump that already carries
//!   a real name at the same `(module, rva)` names this slot too. The RTTI
//!   sweep is Pattern-named over ~400k slots, so it covers far more functions
//!   than the ~110 live-walked tables.
//! * **B — unique scope string.** Source 2 compiles an assert/scope idiom into
//!   many methods that embeds the method's own qualified name as a string
//!   literal — `"CBaseFileSystem::FileExists"`, `"CSteamAudio::BakeReverb"`.
//!   A literal that exactly **one** function in the module references cannot
//!   be an inlined helper's scope name, so the slot function referencing it is
//!   that method. The class part only has to be *consistent* with the table's
//!   RTTI class (same name, prefix/suffix relation, or a shared ≥6-char
//!   CamelCase token — `CFileSystem_Stdio` vs `CBaseFileSystem`).
//!
//! Nothing is invented: a slot with no evidence keeps `name: None` and is
//! never emitted as `vfunc_N`. Everything here is a pure function of the
//! module image, so it re-derives on every dump instead of carrying a
//! hand-maintained table of RVAs.
//!
//! No disassembler is needed: MSVC loads string addresses with
//! `REX.W 8D /r` + RIP-relative `mod=00 rm=101`, so a byte scan for
//! `48|4C 8D (modrm & 0xC7 == 0x05)` enumerates every such reference.
//! `.pdata` gives exact function bounds, which is what makes "referenced by
//! exactly one function" decidable.

use std::collections::{BTreeMap, HashMap, HashSet};

use anyhow::{Result, anyhow};
use log::{debug, warn};
use memflow::prelude::v1::*;

use super::vtables::{VTableInfo, VTableMap, VTableMethod};

/// Bytes of a function body scanned for scope strings.
const BODY_LIMIT: u64 = 0x1200;
/// Longest string literal considered (longer is prose, not a scope name).
const MAX_STR: usize = 160;
/// Shortest shared CamelCase token that still proves class kinship.
const MIN_TOKEN: usize = 6;
/// Tokens that are not method names.
const JUNK: &[&str] = &[
    "NULL", "null", "none", "None", "true", "false", "auto", "void", "self", "this", "unknown",
    "Unknown", "TODO", "nullptr", "empty", "Empty",
];

#[derive(Debug, Default, Clone, Copy)]
pub struct Stats {
    /// Slots named from another table's real name at the same RVA.
    pub cross_ref: usize,
    /// Slots named from a unique `Class::Method` scope literal.
    pub scope_string: usize,
    /// Slots named by the overload-pair rule (every referrer of the literal
    /// is a registered slot of the same table at adjacent indices).
    pub pair: usize,
    /// Slots named by multi-xref consensus (slot body carries one class_ok
    /// method name; literal shared with ≤2 non-slot functions).
    pub consensus: usize,
}

impl Stats {
    pub fn total(&self) -> usize {
        self.cross_ref + self.scope_string + self.pair + self.consensus
    }
}

/// `true` for a name that is a real symbol rather than a synthetic sweep slot
/// (`Foo::vfunc_12`).
fn is_real(name: &str) -> bool {
    match name.rsplit_once("::vfunc_") {
        Some((_, n)) => !(!n.is_empty() && n.bytes().all(|c| c.is_ascii_digit())),
        None => true,
    }
}

struct Pe<'a> {
    image: &'a [u8],
    text: (u64, u64),
    /// Sorted, non-overlapping `.pdata` `(start_rva, end_rva)` pairs.
    pdata: Vec<(u32, u32)>,
}

impl Pe<'_> {
    /// `(start, end)` of the function containing `rva`, when `.pdata` knows it.
    fn func_of(&self, rva: u64) -> Option<(u32, u32)> {
        let i = self.pdata.partition_point(|e| e.0 as u64 <= rva);
        if i == 0 {
            return None;
        }
        let (s, e) = self.pdata[i - 1];
        (rva >= s as u64 && rva < e as u64).then_some((s, e))
    }

    fn cstr_at(&self, rva: u32) -> Option<&str> {
        let start = rva as usize;
        if start + 3 >= self.image.len() {
            return None;
        }
        let end = (start + MAX_STR).min(self.image.len());
        let nul = self.image[start..end].iter().position(|&c| c == 0)? + start;
        if nul - start < 3 {
            return None;
        }
        let s = std::str::from_utf8(&self.image[start..nul]).ok()?;
        // Scope literals are often emitted with a trailing newline.
        let s = s.strip_suffix('\n').unwrap_or(s);
        s.is_ascii().then_some(s)
    }
}

/// Rebuild a memory-layout image from raw file bytes. Test-only helper for
/// the equivalence probes below — the live path reads process memory.
#[cfg(test)]
fn file_to_mem_layout(raw: &[u8]) -> Option<Vec<u8>> {
    let e = u32::from_le_bytes(raw.get(0x3C..0x40)?.try_into().ok()?) as usize;
    let nsec = u16::from_le_bytes(raw[e + 6..e + 8].try_into().ok()?) as usize;
    let optsz = u16::from_le_bytes(raw[e + 20..e + 22].try_into().ok()?) as usize;
    let sec = e + 24 + optsz;
    struct S {
        va: u32,
        rawptr: u32,
        rawsz: u32,
    }
    let mut secs = Vec::new();
    let mut size = 0u32;
    // Total header bytes (section table end) so the headers themselves land
    // at offset 0 in the rebuilt image.
    let hs = (sec + nsec * 40) as u32;
    for i in 0..nsec {
        let o = sec + i * 40;
        let va = u32::from_le_bytes(raw[o + 12..o + 16].try_into().ok()?);
        let rawsz = u32::from_le_bytes(raw[o + 16..o + 20].try_into().ok()?);
        let rawptr = u32::from_le_bytes(raw[o + 20..o + 24].try_into().ok()?);
        secs.push(S { va, rawptr, rawsz });
        size = size.max(va.saturating_add(rawsz));
    }
    let mut mem = vec![0u8; size as usize + hs as usize];
    mem[..hs as usize].copy_from_slice(&raw[..hs as usize]);
    for s in &secs {
        let (rp, rs, va) = (s.rawptr as usize, s.rawsz as usize, s.va as usize);
        if rs > 0 && rp + rs <= raw.len() && va + rs <= mem.len() {
            mem[va..va + rs].copy_from_slice(&raw[rp..rp + rs]);
        }
    }
    Some(mem)
}

fn parse_pe(image: &[u8]) -> Result<Pe<'_>> {
    if image.len() < 0x40 {
        return Err(anyhow!("header too short"));
    }
    let e = u32::from_le_bytes(image[0x3C..0x40].try_into()?) as usize;
    if e + 24 > image.len() {
        return Err(anyhow!("bad e_lfanew"));
    }
    let nsec = u16::from_le_bytes(image[e + 6..e + 8].try_into()?) as usize;
    let optsz = u16::from_le_bytes(image[e + 20..e + 22].try_into()?) as usize;
    // e_lfanew -> 4-byte PE signature, then 20-byte COFF header, then the
    // optional header: sections start at e + 4 + 20 + optsz.
    let sec = e + 24 + optsz;
    let mut text = (0u64, 0u64);
    let mut pdata = Vec::new();
    for i in 0..nsec {
        let o = sec + i * 40;
        if o + 40 > image.len() {
            break;
        }
        let name = &image[o..o + 8];
        let vsz = u32::from_le_bytes(image[o + 8..o + 12].try_into()?) as u64;
        let va = u32::from_le_bytes(image[o + 12..o + 16].try_into()?) as u64;
        if name.starts_with(b".text") {
            text = (va, va + vsz);
        }
        if name.starts_with(b".pdata") {
            let lo = va as usize;
            let hi = ((va + vsz) as usize).min(image.len());
            if lo < hi {
                for c in image[lo..hi].chunks_exact(12) {
                    let s = u32::from_le_bytes(c[0..4].try_into().unwrap());
                    let en = u32::from_le_bytes(c[4..8].try_into().unwrap());
                    if s != 0 && en > s {
                        pdata.push((s, en));
                    }
                }
            }
        }
    }
    if text.1 <= text.0 {
        return Err(anyhow!("no .text section"));
    }
    pdata.sort_unstable();
    Ok(Pe { image, text, pdata })
}

/// Every `lea reg, [rip+disp]` in `bytes` (which starts at `rva0`), yielding
/// `(site_rva, target_rva)`.
fn lea_refs(bytes: &[u8], rva0: u64, mut f: impl FnMut(u64, u32)) {
    let mut i = 0;
    while i + 7 <= bytes.len() {
        let b0 = bytes[i];
        if (b0 == 0x48 || b0 == 0x4C) && bytes[i + 1] == 0x8D && bytes[i + 2] & 0xC7 == 0x05 {
            let disp = i32::from_le_bytes(bytes[i + 3..i + 7].try_into().unwrap());
            let site = rva0 + i as u64;
            let tgt = site as i64 + 7 + disp as i64;
            if (0..=u32::MAX as i64).contains(&tgt) {
                f(site, tgt as u32);
            }
            i += 7;
            continue;
        }
        i += 1;
    }
}

/// `("CBaseFileSystem", "FileExists")` from a literal that *starts* with a
/// qualified name (an assert/scope prefix may follow).
fn qual(s: &str) -> Option<(&str, &str)> {
    let b = s.as_bytes();
    let mut i = 0;
    while i + 3 < b.len() {
        if b[i] == b':' && b[i + 1] == b':' {
            let mut st = i;
            while st > 0
                && i - st < 80
                && (b[st - 1].is_ascii_alphanumeric() || b[st - 1] == b'_' || b[st - 1] == b':')
            {
                st -= 1;
            }
            // The class must begin with an identifier start character.
            while st < i && !(b[st].is_ascii_alphabetic() || b[st] == b'_') {
                st += 1;
            }
            let mut en = i + 2;
            while en < b.len() && en - i - 2 < 80 && (b[en].is_ascii_alphanumeric() || b[en] == b'_')
            {
                en += 1;
            }
            let method_head = b[i + 2];
            if en - i - 2 >= 3
                && i - st >= 3
                && st <= 24
                && (method_head.is_ascii_alphabetic() || method_head == b'_' || method_head == b'~')
            {
                return Some((&s[st..i], &s[i + 2..en]));
            }
        }
        i += 1;
    }
    None
}

/// CamelCase / underscore tokens of length ≥ 3: `CBaseFileSystem` →
/// `["Base", "File", "System"]`.
fn tokens(s: &str) -> Vec<&str> {
    let mut out = Vec::new();
    for part in s.split(['_', ':']) {
        let b = part.as_bytes();
        let mut start = 0;
        for i in 1..=b.len() {
            let boundary = i == b.len()
                || (b[i].is_ascii_uppercase()
                    && (b[i - 1].is_ascii_lowercase()
                        || b[i - 1].is_ascii_digit()
                        || (b[i - 1].is_ascii_uppercase()
                            && i + 1 < b.len()
                            && b[i + 1].is_ascii_lowercase())));
            if boundary {
                let t = &part[start..i];
                if t.len() >= 3 {
                    out.push(t);
                }
                start = i;
            }
        }
    }
    out
}

/// Is `cand` plausibly the class the table's RTTI names?
fn class_ok(cls: &str, cand: &str) -> bool {
    if cls.is_empty() {
        return true;
    }
    let last = cand.rsplit("::").next().unwrap_or(cand);
    if last == cls || cls.ends_with(last) || last.ends_with(cls) {
        return true;
    }
    let shared = tokens(last);
    tokens(cls)
        .into_iter()
        .any(|t| t.len() >= MIN_TOKEN && shared.contains(&t))
}

/// One registered slot that still needs a name, plus its candidate literals.
struct Slot {
    table_mod: String,
    iface: String,
    idx: usize,
    cls: String,
    /// `(string_rva, literal)` referenced from the slot function's body.
    strs: Vec<(u32, String)>,
}

/// Name every unnamed slot of the registered tables in `map`, using `image`
/// as the module named `module`. Pure — the unit tests drive it directly.
pub fn scan_module(image: &[u8], module: &str, map: &mut VTableMap, stats: &mut Stats) -> usize {
    let mut slots: Vec<Slot> = Vec::new();
    if let Some(ifaces) = map.get(module) {
        for (iface, info) in ifaces {
            if info.synthetic {
                continue;
            }
            for (idx, m) in info.methods.iter().enumerate() {
                if m.name.as_deref().map(is_real).unwrap_or(false) {
                    continue;
                }
                slots.push(Slot {
                    table_mod: module.to_string(),
                    iface: iface.clone(),
                    idx,
                    cls: info.rtti_class.clone().unwrap_or_default(),
                    strs: Vec::new(),
                });
            }
        }
    }
    if slots.is_empty() {
        return 0;
    }

    let Ok(pe) = parse_pe(image) else {
        return 0;
    };

    // Phase 1 — literals referenced from each slot function's own body.
    let mut cand: HashSet<u32> = HashSet::new();
    for s in slots.iter_mut() {
        let rva = {
            let m = &map[module][&s.iface].methods[s.idx];
            m.rva
        };
        let Some((lo, hi)) = pe.func_of(rva) else {
            continue;
        };
        let lo = lo as usize;
        let hi = ((hi as u64).min(rva + BODY_LIMIT) as usize).min(image.len());
        if lo >= hi {
            continue;
        }
        let mut found: Vec<(u32, String)> = Vec::new();
        lea_refs(&image[lo..hi], lo as u64, |_site, tgt| {
            if let Some(t) = pe.cstr_at(tgt) {
                if t.len() <= MAX_STR {
                    found.push((tgt, t.to_string()));
                }
            }
        });
        for (r, _) in &found {
            cand.insert(*r);
        }
        s.strs = found;
    }
    if cand.is_empty() {
        return 0;
    }

    // Phase 2 — one pass over .text: which functions reference those literals.
    let mut hits: HashMap<u32, Vec<u64>> = HashMap::new();
    let tb_lo = pe.text.0 as usize;
    let tb_hi = (pe.text.1 as usize).min(image.len());
    if tb_lo < tb_hi {
        lea_refs(&image[tb_lo..tb_hi], pe.text.0, |site, tgt| {
            if cand.contains(&tgt) {
                hits.entry(tgt).or_default().push(site);
            }
        });
    }
    let unique_ref = |tgt: u32| -> bool {
        let Some(sites) = hits.get(&tgt) else {
            return false;
        };
        let mut funcs: Vec<u32> = sites
            .iter()
            .map(|&site| pe.func_of(site).map(|f| f.0).unwrap_or(u32::MAX))
            .collect();
        funcs.sort_unstable();
        funcs.dedup();
        funcs.len() == 1 && funcs[0] != u32::MAX
    };

    // Phase 3 — accept the best literal per slot.
    let mut named = 0usize;
    for s in &slots {
        let mut best: Option<(bool, usize, String)> = None;
        for (tgt, lit) in &s.strs {
            if lit.len() > MAX_STR || lit.starts_with("C:\\") || lit.starts_with('/') {
                continue;
            }
            if !unique_ref(*tgt) {
                continue;
            }
            let Some((c, meth)) = qual(lit) else {
                continue;
            };
            if JUNK.contains(&meth) || meth.bytes().all(|b| !b.is_ascii_lowercase()) {
                continue;
            }
            if !class_ok(&s.cls, c) {
                continue;
            }
            let last = c.rsplit("::").next().unwrap_or(c);
            let rank = (last == s.cls, c.len());
            let better = match &best {
                None => true,
                Some((eq, len, _)) => (rank.0, rank.1) > (*eq, *len),
            };
            if better {
                best = Some((rank.0, rank.1, meth.to_string()));
            }
        }
        let Some((_, _, name)) = best else {
            continue;
        };
        let m = &mut map
            .get_mut(&s.table_mod)
            .expect("table module")
            .get_mut(&s.iface)
            .expect("table")
            .methods[s.idx];
        m.name = Some(name);
        stats.scope_string += 1;
        named += 1;
    }

    // Membership for the pair / consensus rules: registered slots of this
    // module by rva (table → index), every registered rva, and the RTTI
    // classes of synthetic tables claiming an rva. Owned keys: these maps
    // must outlive the mutable `map` writes below.
    let mut reg: HashMap<u32, HashMap<String, usize>> = HashMap::new();
    let mut any_reg: HashSet<u32> = HashSet::new();
    let mut syn: HashMap<u32, HashSet<String>> = HashMap::new();
    if let Some(ifaces) = map.get(module) {
        for (iface, info) in ifaces {
            for (idx, m) in info.methods.iter().enumerate() {
                if info.synthetic {
                    syn.entry(m.rva as u32)
                        .or_default()
                        .insert(info.rtti_class.clone().unwrap_or_default());
                } else {
                    reg.entry(m.rva as u32)
                        .or_default()
                        .insert(iface.clone(), idx);
                    any_reg.insert(m.rva as u32);
                }
            }
        }
    }
    // Distinct function starts referencing a candidate literal.
    let ref_funcs = |tgt: u32| -> Vec<u32> {
        let Some(sites) = hits.get(&tgt) else {
            return Vec::new();
        };
        let mut funcs: Vec<u32> = sites
            .iter()
            .map(|&site| pe.func_of(site).map(|f| f.0).unwrap_or(u32::MAX))
            .collect();
        funcs.sort_unstable();
        funcs.dedup();
        funcs.retain(|&f| f != u32::MAX);
        funcs
    };

    // Phase 4 — overload pair: every global referrer of the literal is a
    // registered slot of this same table at adjacent indices, each a real
    // body (≥100 bytes, no thunk), and this slot's index is among them.
    for s in &slots {
        if !slot_still_unnamed(map, s) {
            continue;
        }
        let mut accept: Option<String> = None;
        for (tgt, lit) in &s.strs {
            if bad_lit(lit) {
                continue;
            }
            let Some((c, meth)) = qual(lit) else {
                continue;
            };
            if JUNK.contains(&meth) || meth.bytes().all(|b| !b.is_ascii_lowercase()) {
                continue;
            }
            if !class_ok(&s.cls, c) {
                continue;
            }
            let funcs = ref_funcs(*tgt);
            if funcs.len() < 2 {
                continue;
            }
            let mut idxs: Vec<usize> = Vec::new();
            let mut ok = true;
            for &f in &funcs {
                let Some(&i) = reg.get(&f).and_then(|m| m.get(&s.iface)) else {
                    ok = false;
                    break;
                };
                match pe.func_of(f as u64) {
                    Some((lo, hi)) if hi - lo >= 100 => idxs.push(i),
                    _ => {
                        ok = false;
                        break;
                    }
                }
            }
            if !ok {
                continue;
            }
            idxs.sort_unstable();
            if idxs.last().map(|l| l - idxs[0] + 1) != Some(idxs.len()) {
                continue;
            }
            if !idxs.contains(&s.idx) {
                continue;
            }
            accept = Some(meth.to_string());
            break;
        }
        if let Some(name) = accept {
            map.get_mut(&s.table_mod)
                .expect("table module")
                .get_mut(&s.iface)
                .expect("table")
                .methods[s.idx]
                .name = Some(name);
            stats.pair += 1;
            named += 1;
        }
    }

    // Phase 5 — multi-xref consensus: the slot body carries exactly one
    // class_ok method name; its literal is referenced by this slot plus ≤2
    // functions that are not registered slots anywhere (each a real body);
    // the scope class is the table's exact RTTI class or the class of a
    // synthetic table this slot's rva also sits in.
    for s in &slots {
        if !slot_still_unnamed(map, s) {
            continue;
        }
        let slot_rva = map[&s.table_mod][&s.iface].methods[s.idx].rva;
        let Some((slot_start, _)) = pe.func_of(slot_rva) else {
            continue;
        };
        let mut meths: HashSet<&str> = HashSet::new();
        let mut cands: Vec<(u32, &str, &str)> = Vec::new();
        for (tgt, lit) in &s.strs {
            if bad_lit(lit) {
                continue;
            }
            let Some((c, meth)) = qual(lit) else {
                continue;
            };
            if JUNK.contains(&meth) || meth.bytes().all(|b| !b.is_ascii_lowercase()) {
                continue;
            }
            if !class_ok(&s.cls, c) {
                continue;
            }
            meths.insert(meth);
            cands.push((*tgt, c, meth));
        }
        if meths.len() != 1 {
            continue;
        }
        let mut accept: Option<String> = None;
        for (tgt, c, meth) in &cands {
            let funcs = ref_funcs(*tgt);
            if funcs.len() < 2 || !funcs.contains(&slot_start) {
                continue;
            }
            let others: Vec<u32> = funcs.iter().copied().filter(|&f| f != slot_start).collect();
            if others.len() > 2 {
                continue;
            }
            if others.iter().any(|&f| {
                any_reg.contains(&f)
                    || pe.func_of(f as u64)
                        .map(|(lo, hi)| hi - lo < 100)
                        .unwrap_or(true)
            }) {
                continue;
            }
            let exact = *c == s.cls;
            if !exact
                && !syn
                    .get(&(slot_rva as u32))
                    .map(|set| set.contains(*c))
                    .unwrap_or(false)
            {
                continue;
            }
            accept = Some(meth.to_string());
            break;
        }
        if let Some(name) = accept {
            map.get_mut(&s.table_mod)
                .expect("table module")
                .get_mut(&s.iface)
                .expect("table")
                .methods[s.idx]
                .name = Some(name);
            stats.consensus += 1;
            named += 1;
        }
    }
    named
}

/// `true` while `s`'s slot still has no real name (earlier phases may have
/// named it already).
fn slot_still_unnamed(map: &VTableMap, s: &Slot) -> bool {
    !map[&s.table_mod][&s.iface].methods[s.idx]
        .name
        .as_deref()
        .map(is_real)
        .unwrap_or(false)
}

/// Literal a rule must skip: path/assert payload rather than a scope name.
fn bad_lit(lit: &str) -> bool {
    lit.len() > MAX_STR
        || lit.starts_with("C:\\")
        || lit.starts_with('/')
        || lit.starts_with('%')
        || lit.starts_with("Assertion")
}

/// Name the registered interfaces' slots in `map` against the live process.
pub fn recover<P: Process + MemoryView>(process: &mut P, map: &mut VTableMap) -> Stats {
    let mut stats = Stats::default();

    // A — index every real name already present anywhere in the dump.
    let mut index: HashMap<(String, u64), String> = HashMap::new();
    for ifaces in map.values() {
        for info in ifaces.values() {
            for m in &info.methods {
                if let Some(n) = &m.name {
                    if is_real(n) {
                        index
                            .entry((m.module.clone(), m.rva))
                            .or_insert_with(|| n.clone());
                    }
                }
            }
        }
    }

    // Pass 1 — apply the cross-reference, collect what is left per module.
    let mut need: BTreeMap<String, usize> = BTreeMap::new();
    for ifaces in map.values_mut() {
        for info in ifaces.values_mut() {
            if info.synthetic {
                continue;
            }
            for m in info.methods.iter_mut() {
                if m.name.as_deref().map(is_real).unwrap_or(false) {
                    continue;
                }
                if let Some(n) = index.get(&(m.module.clone(), m.rva)) {
                    m.name = Some(n.clone());
                    stats.cross_ref += 1;
                } else {
                    *need.entry(m.module.clone()).or_default() += 1;
                }
            }
        }
    }

    // Pass 2 — per module, recover scope-string names from the live image.
    for (module, remaining) in need {
        let Ok(info) = process.module_by_name(&module) else {
            continue;
        };
        let image = match process.read_raw(info.base, info.size as usize) {
            Ok(img) => img,
            Err(e) => {
                warn!("{}: interface-name scan read failed: {}", module, e);
                continue;
            }
        };
        let n = scan_module(&image, &module, map, &mut stats);
        debug!(
            "{}: {} of {} unnamed registered slots recovered",
            module, n, remaining
        );
    }

    stats
}

/// Keep `VTableInfo`/`VTableMethod` in scope for the tests below.
#[allow(dead_code)]
fn _types(_: &VTableInfo, _: &VTableMethod) {}

#[cfg(test)]
mod tests {
    use super::*;

    const ROOTS: &[&str] = &[
        r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64",
        r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64",
    ];

    #[test]
    fn synthetic_slots_are_not_real() {
        assert!(!is_real("CSource2Client::vfunc_12"));
        assert!(is_real("CSource2Client::Shutdown"));
        assert!(is_real("Disconnect"));
        assert!(is_real("Foo::vfunc_x"));
    }

    #[test]
    fn class_kinship() {
        assert!(class_ok("CFileSystem_Stdio", "CBaseFileSystem"));
        assert!(class_ok("CSource2Client", "CSource2Client"));
        assert!(class_ok("CSchemaSystem", "CSchemaSystemTypeScope"));
        assert!(!class_ok("CBaseFileSystem", "CCvar"));
        assert!(!class_ok("CSoundSystem", "CScriptManager"));
    }

    #[test]
    fn qualified_name_extraction() {
        assert_eq!(qual("CBaseFileSystem::FileExists"), Some(("CBaseFileSystem", "FileExists")));
        assert_eq!(qual("CSteamAudio::BakeReverb: bad"), Some(("CSteamAudio", "BakeReverb")));
        assert_eq!(qual("no scope here"), None);
        assert_eq!(qual("C:\\buildworker\\x.cpp"), None);
    }

    #[test]
    fn tokenizer() {
        assert!(tokens("CBaseFileSystem").contains(&"File"));
        assert!(tokens("CBaseFileSystem").contains(&"System"));
        assert!(!tokens("CBaseFileSystem").contains(&"C"));
    }

    /// End-to-end against the locally installed DLLs: the pure scan must
    /// re-derive names whose evidence was verified independently.
    #[test]
    fn recovers_known_names_from_local_dlls() {
        let cases = [
            ("client.dll", "CSource2Client", 0xb67690u64, "Disconnect"),
            ("filesystem_stdio.dll", "CFileSystem_Stdio", 0x59550, "Write"),
            ("steamaudio.dll", "CSteamAudio", 0x68990, "BakeReverb"),
        ];
        let mut checked = 0;
        for (module, cls, rva, want) in cases {
            let Some(image) = ROOTS
                .iter()
                .map(|r| std::path::Path::new(r).join(module))
                .find_map(|p| std::fs::read(p).ok().and_then(|raw| file_to_mem_layout(&raw)))
            else {
                continue;
            };
            let mut map = VTableMap::new();
            map.entry(module.to_string()).or_default().insert(
                "TestIface".to_string(),
                VTableInfo {
                    vtable_rva: 0,
                    vtable_module: module.to_string(),
                    rtti_class: Some(cls.to_string()),
                    methods: vec![VTableMethod {
                        module: module.to_string(),
                        rva,
                        name: None,
                    }],
                    synthetic: false,
                },
            );
            let mut stats = Stats::default();
            scan_module(&image, module, &mut map, &mut stats);
            assert_eq!(
                map[module]["TestIface"].methods[0].name.as_deref(),
                Some(want),
                "{module} {rva:#x}"
            );
            checked += 1;
        }
        if checked == 0 {
            eprintln!("skipped: no local CS2 install");
        }
    }

    /// End-to-end for the two new rules against the local DLLs: the overload
    /// pair (filesystem `Size` at adjacent slots #17/#18) and multi-xref
    /// consensus (schemasystem `#43` via its synthetic
    /// `CSchemaSystemTypeScope` twin).
    #[test]
    fn recovers_pair_and_consensus_from_local_dlls() {
        let mut checked = 0;

        // Pair — filesystem_stdio.dll VFileSystem017 #17/#18 → Size.
        let Some(fs_img) = ROOTS
            .iter()
            .map(|r| std::path::Path::new(r).join("filesystem_stdio.dll"))
            .find_map(|p| std::fs::read(p).ok().and_then(|raw| file_to_mem_layout(&raw)))
        else {
            eprintln!("skipped: no local CS2 install");
            return;
        };
        {
            let mut methods: Vec<VTableMethod> = (0..19)
                .map(|_| VTableMethod {
                    module: "filesystem_stdio.dll".to_string(),
                    rva: 0,
                    name: None,
                })
                .collect();
            methods[17].rva = 363616; // Size #17
            methods[18].rva = 363424; // Size #18
            let mut map = VTableMap::new();
            map.entry("filesystem_stdio.dll".to_string()).or_default().insert(
                "PairIface".to_string(),
                VTableInfo {
                    vtable_rva: 0,
                    vtable_module: "filesystem_stdio.dll".to_string(),
                    rtti_class: Some("CFileSystem_Stdio".to_string()),
                    methods,
                    synthetic: false,
                },
            );
            let mut stats = Stats::default();
            scan_module(&fs_img, "filesystem_stdio.dll", &mut map, &mut stats);
            for idx in [17usize, 18] {
                assert_eq!(
                    map["filesystem_stdio.dll"]["PairIface"].methods[idx].name.as_deref(),
                    Some("Size"),
                    "pair slot #{idx}"
                );
            }
            assert_eq!(stats.pair, 2, "pair stat");
            checked += 1;
        }

        // Consensus — schemasystem.dll SchemaSystem_001 #43 →
        // InsertNewClassBinding (scope class CSchemaSystemTypeScope matches
        // via the synthetic twin table holding the same rva).
        let Some(ss_img) = ROOTS
            .iter()
            .map(|r| std::path::Path::new(r).join("schemasystem.dll"))
            .find_map(|p| std::fs::read(p).ok().and_then(|raw| file_to_mem_layout(&raw)))
        else {
            return;
        };
        {
            const RVA43: u64 = 64720;
            let registered = VTableInfo {
                vtable_rva: 0,
                vtable_module: "schemasystem.dll".to_string(),
                rtti_class: Some("CSchemaSystem".to_string()),
                methods: vec![VTableMethod {
                    module: "schemasystem.dll".to_string(),
                    rva: RVA43,
                    name: None,
                }],
                synthetic: false,
            };
            let twin = VTableInfo {
                rtti_class: Some("CSchemaSystemTypeScope".to_string()),
                synthetic: true,
                ..registered.clone()
            };
            let mut map = VTableMap::new();
            let ifaces = map.entry("schemasystem.dll".to_string()).or_default();
            ifaces.insert("ConsensusIface".to_string(), registered);
            ifaces.insert("TwinIface".to_string(), twin);
            let mut stats = Stats::default();
            scan_module(&ss_img, "schemasystem.dll", &mut map, &mut stats);
            assert_eq!(
                map["schemasystem.dll"]["ConsensusIface"].methods[0].name.as_deref(),
                Some("InsertNewClassBinding"),
                "consensus slot"
            );
            assert_eq!(stats.consensus, 1, "consensus stat");
            checked += 1;
        }

        if checked == 0 {
            eprintln!("skipped: no local CS2 install");
        }
    }
}
