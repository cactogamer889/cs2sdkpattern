//! Static MSVC RTTI vtable scan over every game module's live image.
//!
//! The live instance walk in [`super::vtables`] only discovers the primary
//! vftable of each *registered interface* (~110 tables).  This pass does the
//! IDA-style full sweep instead: for every `.?AV…`/`.?AU…` TypeDescriptor
//! name it walks `name-0x10` -> TypeDescriptor -> COL -> `vtable[-8]` and
//! counts the executable pointers that follow, recovering **every**
//! polymorphic class vftable in the binary (~6.8k for CS2) — including
//! secondary/dynamic tables no interface exposes.
//!
//! Layouts match [`super::rtti`] (x64 MSVC):
//!
//! ```text
//! struct RTTICompleteObjectLocator {      // 24 bytes
//!     u32 signature;                    // 1 on x64
//!     u32 offset; cd_offset;
//!     u32 type_descriptor_rva;            // +12
//!     u32 class_descriptor_rva;
//!     u32 self_rva;                       // +20 (image-base recovery check)
//! }
//! TypeDescriptor { pVFTable: u64, spare: u64, mangled_name[] }   // name @+0x10
//! *(vtable - 8) = COL* (absolute VA)
//! ```
//!
//! Source2 keeps RTTI strings/COLs/vtable pointers in `.data` + `.rdata`,
//! so only those two sections are scanned; `.text` content is never needed
//! (slot validation uses the section table's executable RVA ranges).
//! The pass runs AFTER the Pattern stage (like `analysis::protobufs`) so
//! the large section reads don't perturb memflow reads patterns depend on.

use std::collections::HashSet;

use anyhow::{Result, anyhow};
use log::{debug, warn};
use memflow::prelude::v1::*;

use super::rtti::demangle;
use super::vtables::{VTableInfo, VTableMap, VTableMethod};

/// Game modules worth scanning; missing ones are skipped silently
/// (CS2 doesn't ship every DLL in every state).
const GAME_MODULES: &[&str] = &[
    "client.dll",
    "server.dll",
    "engine2.dll",
    "scenesystem.dll",
    "materialsystem2.dll",
    "soundsystem.dll",
    "particles.dll",
    "networksystem.dll",
    "rendersystemdx11.dll",
    "rendersystemvulkan.dll",
    "rendersystemempty.dll",
    "tier0.dll",
    "filesystem_stdio.dll",
    "resourcesystem.dll",
    "animationsystem.dll",
    "inputsystem.dll",
    "schemasystem.dll",
    "panorama.dll",
    "panoramauiclient.dll",
    "worldrenderer.dll",
    "vphysics2.dll",
    "matchmaking.dll",
    "meshsystem.dll",
    "navsystem.dll",
    "pulse_system.dll",
    "host.dll",
    "vscript.dll",
    "physicsbuilder.dll",
    "visbuilder.dll",
    "scenefilecache.dll",
    "localize.dll",
    "phonon.dll",
    "steamaudio.dll",
];

const MAX_SLOTS: usize = 512;
const MAX_NAME: usize = 512;

struct Section {
    va: u64,
    size: u64,
    exec: bool,
    rtti_bearing: bool,
}

fn parse_sections(image: &[u8]) -> Result<Vec<Section>> {
    if image.len() < 0x40 {
        return Err(anyhow!("header too short"));
    }
    let e_lfanew = u32::from_le_bytes(image[0x3C..0x40].try_into()?) as usize;
    if e_lfanew + 24 > image.len() {
        return Err(anyhow!("bad e_lfanew"));
    }
    let nsec = u16::from_le_bytes(image[e_lfanew + 6..e_lfanew + 8].try_into()?) as usize;
    let size_opt = u16::from_le_bytes(image[e_lfanew + 20..e_lfanew + 22].try_into()?) as usize;
    let sec_off = e_lfanew + 24 + size_opt;
    if sec_off + nsec * 40 > image.len() {
        return Err(anyhow!("section table past image"));
    }
    let mut out = Vec::with_capacity(nsec);
    for i in 0..nsec {
        let o = sec_off + i * 40;
        let name = &image[o..o + 8];
        let vsz = u32::from_le_bytes(image[o + 8..o + 12].try_into()?) as u64;
        let va = u32::from_le_bytes(image[o + 12..o + 16].try_into()?) as u64;
        let chars = u32::from_le_bytes(image[o + 36..o + 40].try_into()?);
        let is_data = name.starts_with(b".data") || name.starts_with(b".rdata");
        out.push(Section {
            va,
            size: vsz,
            exec: chars & 0x2000_0000 != 0,
            rtti_bearing: is_data,
        });
    }
    Ok(out)
}

struct Blob<'a> {
    rva: u64,
    bytes: &'a [u8],
}

fn find_u32(blobs: &[Blob], needle: u32) -> Option<(usize, usize)> {
    let pat = needle.to_le_bytes();
    for (si, b) in blobs.iter().enumerate() {
        let mut i = 0;
        while i + 4 <= b.bytes.len() {
            if b.bytes[i..i + 4] == pat {
                return Some((si, i));
            }
            i += 4;
        }
    }
    None
}

fn find_u64(blobs: &[Blob], needle: u64) -> Option<(usize, usize)> {
    let pat = needle.to_le_bytes();
    for (si, b) in blobs.iter().enumerate() {
        let mut i = 0;
        while i + 8 <= b.bytes.len() {
            if b.bytes[i..i + 8] == pat {
                return Some((si, i));
            }
            i += 8;
        }
    }
    None
}

fn scan_image(
    module_name: &str,
    base: u64,
    size: u64,
    image: &[u8],
    map: &mut VTableMap,
) -> Result<usize> {
    let secs = parse_sections(image)?;

    let blobs: Vec<Blob> = secs
        .iter()
        .filter(|s| s.rtti_bearing)
        .filter_map(|s| {
            let start = s.va as usize;
            let end = (s.va + s.size) as usize;
            if start < image.len() {
                let end = end.min(image.len());
                Some(Blob {
                    rva: s.va,
                    bytes: &image[start..end],
                })
            } else {
                None
            }
        })
        .collect();
    if blobs.is_empty() {
        return Err(anyhow!("no RTTI-bearing sections"));
    }

    // 1) every RTTI mangled name in .data/.rdata
    let mut names: Vec<(u64, String)> = Vec::new();
    for b in &blobs {
        let mut i = 0;
        while i + 4 < b.bytes.len() {
            let tag = &b.bytes[i..i + 4];
            if tag == b".?AV" || tag == b".?AU" || tag == b".?AW" {
                let tail = &b.bytes[i..];
                let end = tail
                    .iter()
                    .position(|&c| c == 0)
                    .unwrap_or_else(|| tail.len().min(MAX_NAME));
                if end > 4 && end < MAX_NAME {
                    if let Ok(mangled) = std::str::from_utf8(&tail[..end]) {
                        if mangled.ends_with("@@") {
                            let class = demangle(mangled);
                            if !class.is_empty() {
                                names.push((b.rva + i as u64, class));
                            }
                        }
                    }
                }
                i += end.max(1);
            } else {
                i += 1;
            }
        }
    }

    // Never duplicate a live-walked interface's table.
    let mut seen_vts: HashSet<u64> = map
        .get(module_name)
        .map(|m| m.values().map(|i| i.vtable_rva).collect())
        .unwrap_or_default();
    let mut seen_keys: HashSet<String> = map
        .get(module_name)
        .map(|m| m.keys().cloned().collect())
        .unwrap_or_default();

    let mut found = 0usize;
    for (name_rva, class) in names {
        // 2) TypeDescriptor -> COL: td_rva must sit at COL+12, sig==1, self matches.
        let Some(td_rva) = name_rva.checked_sub(0x10) else {
            continue;
        };
        let Some((csi, coff)) = find_u32(&blobs, td_rva as u32) else {
            continue;
        };
        if coff < 12 {
            continue;
        }
        let col_bytes = &blobs[csi].bytes[coff - 12..];
        if col_bytes.len() < 24 {
            continue;
        }
        let sig = u32::from_le_bytes(col_bytes[0..4].try_into().unwrap());
        let self_rva = u32::from_le_bytes(col_bytes[20..24].try_into().unwrap());
        let col_rva = blobs[csi].rva + coff as u64 - 12;
        if sig != 1 || self_rva != col_rva as u32 {
            continue;
        }

        // 3) vtable[-1] holds the COL's absolute VA.
        let col_va = base + col_rva;
        let Some((vt_si, vt_off)) = find_u64(&blobs, col_va) else {
            continue;
        };
        if vt_off < 8 {
            continue;
        }
        let vt_rva = blobs[vt_si].rva + vt_off as u64 - 8;
        if seen_vts.contains(&vt_rva) {
            continue;
        }

        // 4) slots = consecutive qwords inside executable sections
        let slot_bytes = &blobs[vt_si].bytes[vt_off..];
        let mut slots: Vec<u64> = Vec::new();
        let mut off = 8usize;
        while off + 8 <= slot_bytes.len() && slots.len() < MAX_SLOTS {
            let ptr = u64::from_le_bytes(slot_bytes[off..off + 8].try_into().unwrap());
            let rva = ptr.wrapping_sub(base);
            let in_exec = rva < size
                && secs
                    .iter()
                    .any(|s| s.exec && rva >= s.va && rva < s.va + s.size);
            if !in_exec {
                break;
            }
            slots.push(rva);
            off += 8;
        }
        if slots.len() < 2 {
            continue;
        }

        // 5) unique key (one class may own several tables: primary + bases)
        let mut key = class.clone();
        let mut n = 2;
        while seen_keys.contains(&key) {
            key = format!("{}#{n}", class);
            n += 1;
        }
        seen_keys.insert(key.clone());
        seen_vts.insert(vt_rva);

        let methods = slots
            .into_iter()
            .enumerate()
            .map(|(i, rva)| VTableMethod {
                module: module_name.to_string(),
                rva,
                name: Some(format!("{}::vfunc_{i}", class)),
            })
            .collect();

        map.entry(module_name.to_string()).or_default().insert(
            key,
            VTableInfo {
                vtable_rva: vt_rva,
                vtable_module: module_name.to_string(),
                rtti_class: Some(class),
                methods,
                synthetic: true,
            },
        );
        found += 1;
    }
    Ok(found)
}

/// Sweep every known game module and merge discovered vftables into `map`.
/// Returns the number of newly added tables. Per-module failures are
/// logged and skipped — a partial sweep still beats none.
pub fn augment<P: Process + MemoryView>(process: &mut P, map: &mut VTableMap) -> usize {
    let mut total = 0usize;
    for &m in GAME_MODULES {
        let Ok(info) = process.module_by_name(m) else {
            continue;
        };
        let image = match process.read_raw(info.base, info.size as usize) {
            Ok(img) => img,
            Err(e) => {
                warn!("{}: rtti scan read failed: {}", m, e);
                continue;
            }
        };
        match scan_image(m, info.base.to_umem() as u64, info.size as u64, &image, map) {
            Ok(n) if n > 0 => {
                debug!("{}: {} rtti vtables", m, n);
                total += n;
            }
            Ok(_) => {}
            Err(e) => debug!("{}: rtti scan skipped: {}", m, e),
        }
    }
    total
}
