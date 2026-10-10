use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};

use anyhow::{Context, Result};
use serde::{Deserialize, Serialize};
use serde_json::Value;

pub const CATEGORIES: &[&str] = &[
    "patterns",
    "vtables",
    "protobufs",
    "offsets",
    "interfaces",
    "schemas",
    "convars",
    "gameevents",
    "weapons",
    "buttons",
];

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Record {
    pub name: String,
    pub normalized: String,
    pub value: String,
    pub module: String,
    pub context: String,
    pub source: String,
    pub line: usize,
    pub raw: String,
    /// Module-relative address. The single unit addresses are compared in:
    /// `va` is only kept for display, every cross-build comparison uses this.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub rva: Option<u64>,
    /// Absolute virtual address as the dumper saw it (module image base + rva).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub va: Option<u64>,
    /// Other names the same entry is published under (dump aliases, or the
    /// function name an MFUNC binding resolves a signature to).
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub aliases: Vec<String>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Candidate {
    pub name: String,
    pub value: String,
    pub module: String,
    pub context: String,
    pub confidence: u8,
    pub source: String,
    pub line: usize,
    /// Module-relative address of the candidate (the comparison unit).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub rva: Option<u64>,
    /// Absolute VA as dumped — display only, never compared.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub va: Option<u64>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct ComparisonRow {
    pub csgo: Record,
    pub status: String,
    pub candidates: Vec<Candidate>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct CategoryReport {
    pub csgo_count: usize,
    pub cs2_count: usize,
    pub exact: usize,
    pub similar: usize,
    pub missing: usize,
    pub rows: Vec<ComparisonRow>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct FeatureInfo {
    pub group: String,
    pub name: String,
    pub category: String,
    pub summary: String,
    pub signatures: Vec<String>,
    pub interfaces: Vec<String>,
    pub hooks: Vec<String>,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub code_snippet: String,
}

/// A fatality (CSGO) feature paired with its velocity (CS2) counterpart.
/// `relation` is one of: matched, fatality_only, velocity_only.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct FeaturePair {
    pub relation: String,
    pub confidence: u8,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub fatality: Option<FeatureInfo>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub velocity: Option<FeatureInfo>,
    /// near-miss counterparts that scored just below the match threshold,
    /// surfaced so a human can review almost-equivalent features.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub alternatives: Vec<FeatureAlternative>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct FeatureAlternative {
    pub side: String,
    pub name: String,
    pub score: u8,
}

/// Semantic similarity between a fatality feature and a velocity feature.
/// Combines name similarity, referenced-symbol overlap (signatures, interfaces,
/// hooks) and summary keyword overlap. A shared name alone is NOT enough —
/// generic names like "misc" exist in both projects meaning different things,
/// so symbol evidence is required to reach high confidence.
fn feature_pair_score(f: &FeatureInfo, v: &FeatureInfo) -> f64 {
    let fn_ = normalize(&f.name);
    let vn = normalize(&v.name);

    // name token jaccard
    let ftoks: BTreeSet<&str> = fn_.split(' ').filter(|t| !t.is_empty()).collect();
    let vtoks: BTreeSet<&str> = vn.split(' ').filter(|t| !t.is_empty()).collect();
    let name_score = if ftoks.is_empty() || vtoks.is_empty() {
        0.0
    } else {
        let inter = ftoks.intersection(&vtoks).count();
        let union = ftoks.union(&vtoks).count();
        inter as f64 / union.max(1) as f64
    };
    // exact/containment boosts the name component but caps below "proven"
    let name_boost = if fn_ == vn {
        0.35
    } else if !fn_.is_empty() && (vn.contains(&fn_) || fn_.contains(&vn)) {
        0.20
    } else {
        0.0
    };

    // overlap of referenced symbols (signatures + interfaces + hooks)
    let fsym: BTreeSet<String> = f
        .signatures
        .iter()
        .chain(f.interfaces.iter())
        .chain(f.hooks.iter())
        .map(|s| normalize(s))
        .collect();
    let vsym: BTreeSet<String> = v
        .signatures
        .iter()
        .chain(v.interfaces.iter())
        .chain(v.hooks.iter())
        .map(|s| normalize(s))
        .collect();
    let (sym_jaccard, sym_inter) = if fsym.is_empty() || vsym.is_empty() {
        (0.0, 0usize)
    } else {
        let inter = fsym.intersection(&vsym).count();
        let union = fsym.union(&vsym).count();
        (inter as f64 / union.max(1) as f64, inter)
    };
    // any real shared symbol is strong evidence on its own
    let sym_evidence = if sym_inter >= 3 {
        0.45
    } else if sym_inter >= 1 {
        0.25
    } else {
        0.0
    };

    // summary keyword overlap (summaries are PT-BR free text; weak signal)
    let fw: BTreeSet<String> = f
        .summary
        .split_whitespace()
        .map(normalize)
        .filter(|w| w.len() > 4)
        .collect();
    let vw: BTreeSet<String> = v
        .summary
        .split_whitespace()
        .map(normalize)
        .filter(|w| w.len() > 4)
        .collect();
    let sum_score = if fw.is_empty() || vw.is_empty() {
        0.0
    } else {
        let inter = fw.intersection(&vw).count();
        let union = fw.union(&vw).count();
        inter as f64 / union.max(1) as f64
    };

    // fatality hooks/ files pair naturally with velocity hooks category
    let group_bonus = if f.group == "hooks" && v.category == "hooks" {
        0.10
    } else {
        0.0
    };

    let combined = name_score * 0.30
        + name_boost
        + sym_jaccard * 0.15
        + sym_evidence
        + sum_score * 0.15
        + group_bonus;
    combined.min(1.0)
}

fn build_feature_pairs(csgo_feats: &[FeatureInfo], vel_feats: &[FeatureInfo]) -> Vec<FeaturePair> {
    // score every candidate pair, then assign globally best-first so a weak
    // greedy match can never steal a counterpart from its true feature.
    let mut scored: Vec<(usize, usize, f64)> = Vec::new();
    for (i, f) in csgo_feats.iter().enumerate() {
        for (j, v) in vel_feats.iter().enumerate() {
            let s = feature_pair_score(f, v);
            if s >= 0.50 {
                scored.push((i, j, s));
            }
        }
    }
    scored.sort_by(|a, b| b.2.partial_cmp(&a.2).unwrap_or(std::cmp::Ordering::Equal));

    let mut used_f = vec![false; csgo_feats.len()];
    let mut used_v = vec![false; vel_feats.len()];
    let mut matched: Vec<(usize, usize, u8)> = Vec::new();
    for &(i, j, s) in &scored {
        if used_f[i] || used_v[j] {
            continue;
        }
        used_f[i] = true;
        used_v[j] = true;
        matched.push((i, j, (s * 100.0).round() as u8));
    }

    // near-miss alternatives: best-scoring counterpart that ended up unused
    let alt_for = |fi: usize, is_velocity_side: bool| -> Vec<FeatureAlternative> {
        let mut alts: Vec<(usize, f64)> = Vec::new();
        for &(i, j, s) in &scored {
            let relevant = if is_velocity_side { i == fi } else { j == fi };
            if !relevant {
                continue;
            }
            let (other_used, other) = if is_velocity_side {
                (used_v[j], j)
            } else {
                (used_f[i], i)
            };
            if !other_used && s >= 0.35 {
                alts.push((other, s));
            }
        }
        alts.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
        alts.dedup_by(|a, b| a.0 == b.0);
        alts.into_iter()
            .take(3)
            .map(|(idx, s)| FeatureAlternative {
                side: if is_velocity_side {
                    "velocity"
                } else {
                    "fatality"
                }
                .into(),
                name: if is_velocity_side {
                    vel_feats[idx].name.clone()
                } else {
                    csgo_feats[idx].name.clone()
                },
                score: (s * 100.0).round() as u8,
            })
            .collect()
    };

    let mut pairs: Vec<FeaturePair> = Vec::new();
    for (i, j, conf) in matched {
        pairs.push(FeaturePair {
            relation: "matched".into(),
            confidence: conf.max(50),
            fatality: Some(csgo_feats[i].clone()),
            velocity: Some(vel_feats[j].clone()),
            alternatives: Vec::new(),
        });
    }
    for (i, f) in csgo_feats.iter().enumerate() {
        if used_f[i] {
            continue;
        }
        pairs.push(FeaturePair {
            relation: "fatality_only".into(),
            confidence: 0,
            fatality: Some(f.clone()),
            velocity: None,
            alternatives: alt_for(i, true),
        });
    }
    for (j, v) in vel_feats.iter().enumerate() {
        if used_v[j] {
            continue;
        }
        pairs.push(FeaturePair {
            relation: "velocity_only".into(),
            confidence: 0,
            fatality: None,
            velocity: Some(v.clone()),
            alternatives: alt_for(j, false),
        });
    }
    pairs.sort_by(|a, b| {
        b.confidence
            .cmp(&a.confidence)
            .then_with(|| a.relation.cmp(&b.relation))
            .then_with(|| {
                let an = a.fatality.as_ref().or(a.velocity.as_ref()).map(|x| &x.name);
                let bn = b.fatality.as_ref().or(b.velocity.as_ref()).map(|x| &x.name);
                an.cmp(&bn)
            })
    });
    pairs
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Report {
    pub generated_at: u64,
    pub csgo_root: String,
    pub cs2_root: String,
    pub errors: Vec<String>,
    pub categories: BTreeMap<String, CategoryReport>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub features: Vec<FeatureInfo>,
    #[serde(default)]
    pub feature_pairs: Vec<FeaturePair>,
}

type Snapshot = BTreeMap<String, Vec<Record>>;

pub fn refresh(project_root: &Path, cs2_root: &Path) -> Result<PathBuf> {
    let rage_root = project_root
        .parent()
        .context("cs2 project has no RAGE parent")?;
    let csgo_root = rage_root.join("sources/CSGO/fatality-source-fixed");
    let comparison_root = project_root.join("src").join("comparison");
    let csgo_output = comparison_root.join("csgo");
    fs::create_dir_all(&csgo_output)?;

    let mut errors = Vec::new();
    let csgo = match extract_csgo(&csgo_root) {
        Ok(snapshot) => snapshot,
        Err(error) => {
            errors.push(format!("CSGO extraction: {error:#}"));
            empty_snapshot()
        }
    };
    let cs2 = extract_cs2(cs2_root, &mut errors);
    write_snapshot(&csgo_output, &csgo)?;
    // CS2 side is not snapshotted: the comparison consumes the release dump
    // (target/release/include) directly, which is what gets published.

    let mut categories = BTreeMap::new();
    for category in CATEGORIES {
        let left = csgo.get(*category).map(Vec::as_slice).unwrap_or_default();
        let right = cs2.get(*category).map(Vec::as_slice).unwrap_or_default();
        categories.insert((*category).to_string(), compare(category, left, right));
    }
    let mut features = extract_features(&csgo_root);
    let vel_root = rage_root.join("sources/CS2/velocity-fixed-main");
    let vel = extract_velocity_features(&vel_root);
    let feature_pairs = build_feature_pairs(&features, &vel);
    features.extend(vel);
    let report = Report {
        generated_at: std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap_or_default()
            .as_secs(),
        csgo_root: csgo_root.display().to_string(),
        cs2_root: cs2_root.display().to_string(),
        errors,
        categories,
        features,
        feature_pairs,
    };
    let report_path = comparison_root.join("comparison.json");
    fs::write(&report_path, serde_json::to_vec_pretty(&report)?)?;
    Ok(report_path)
}

/// Scan the fatality feature/hook sources for the signatures, interfaces and
/// hooked functions each one references, and pair them with a short summary.
/// The result powers the viewer's "Fatality Features" tab (group = features|hooks).
fn extract_features(root: &Path) -> Vec<FeatureInfo> {
    let mut out = Vec::new();
    for group in ["features", "hooks"] {
        let dir = root.join(group);
        let Ok(entries) = fs::read_dir(&dir) else {
            continue;
        };
        let mut files: Vec<_> = entries
            .flatten()
            .map(|e| e.path())
            .filter(|p| p.extension().and_then(|x| x.to_str()) == Some("cpp"))
            .collect();
        files.sort();
        for path in files {
            let name = path
                .file_stem()
                .and_then(|n| n.to_str())
                .unwrap_or("")
                .to_string();
            let Ok(text) = fs::read_to_string(&path) else {
                continue;
            };
            let get = |pat: &str, cap: usize| -> Vec<String> {
                let mut v: Vec<String> = text
                    .split_whitespace()
                    .filter_map(|t| {
                        if t.contains(pat) {
                            let s =
                                t.trim_matches(|c: char| !c.is_ascii_alphanumeric() && c != '_');
                            Some(s.to_string())
                        } else {
                            None
                        }
                    })
                    .collect();
                v.sort();
                v.dedup();
                v.truncate(cap);
                v
            };
            let sigs = get("sig_", 24)
                .into_iter()
                .filter(|s| !s.is_empty() && s != "sig_rel")
                .collect::<Vec<_>>();
            let ifaces: Vec<String> = {
                let mut set = BTreeSet::new();
                let mut rest = text.as_str();
                while let Some(idx) = rest.find("interfaces::") {
                    rest = &rest[idx + "interfaces::".len()..];
                    let name: String = rest
                        .chars()
                        .take_while(|c| c.is_ascii_alphanumeric() || *c == '_')
                        .collect();
                    if !name.is_empty() {
                        set.insert(name);
                    }
                }
                set.into_iter().take(24).collect()
            };
            let hooks = get("hook::", 12)
                .into_iter()
                .map(|h| h.trim_start_matches("hook::").to_string())
                .collect::<Vec<_>>();
            let summary = feature_summary(group, &name);
            let category = path
                .parent()
                .and_then(|p| p.file_name())
                .and_then(|n| n.to_str())
                .unwrap_or("uncategorized")
                .to_string();
            let code_snippet = extract_code_snippet(&text);
            out.push(FeatureInfo {
                group: group.to_string(),
                name,
                category,
                summary: summary.to_string(),
                signatures: sigs,
                interfaces: ifaces,
                hooks,
                code_snippet,
            });
        }
    }
    out
}

/// Extract the first ~20 lines of meaningful code from a source file,
/// skipping preprocessor includes, blank lines, and comment-only lines.
fn extract_code_snippet(text: &str) -> String {
    let mut lines = Vec::new();
    let mut skipped = 0usize;
    for line in text.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty()
            || trimmed.starts_with("#include")
            || trimmed.starts_with("#pragma")
            || trimmed.starts_with("//")
            || trimmed.starts_with("/*")
        {
            skipped += 1;
            if skipped > 50 {
                break;
            }
            continue;
        }
        lines.push(line.trim_end());
        if lines.len() >= 20 {
            break;
        }
    }
    lines.join("\n")
}

/// Scan velocity-CS2 feature/hook sources (core/features/*/impl/*.cpp,
/// core/hooks/impl/*.cpp) for PATTERN(), g_memory->get_method, and
/// vtable references, pair them with a short summary, and produce a
/// FeatureInfo list analogous to the fatality one.
fn extract_velocity_features(root: &Path) -> Vec<FeatureInfo> {
    let mut out = Vec::new();
    let core = root.join("cs2/velocity-cs2/project/core");
    if !core.is_dir() {
        return out;
    }

    // Walk features/*/*.cpp, hooks/impl/*.cpp and systems/impl/*.cpp
    let mut cpps: Vec<PathBuf> = Vec::new();
    if let Ok(entries) = fs::read_dir(core.join("features")) {
        for entry in entries.flatten() {
            let impl_dir = entry.path().join("impl");
            if impl_dir.is_dir() {
                collect_source_files(&impl_dir, &mut cpps).ok();
            }
        }
    }
    let hooks_dir = core.join("hooks/impl");
    if hooks_dir.is_dir() {
        collect_source_files(&hooks_dir, &mut cpps).ok();
    }
    // systems are shared building blocks (input, prediction, tracing...) —
    // include them so their pattern/vtable usage shows up in the comparison too.
    let systems_dir = core.join("systems/impl");
    if systems_dir.is_dir() {
        collect_source_files(&systems_dir, &mut cpps).ok();
    }
    cpps.sort();

    for path in &cpps {
        let Ok(text) = fs::read_to_string(path) else {
            continue;
        };
        let relative = path
            .strip_prefix(&core)
            .unwrap_or(path)
            .display()
            .to_string()
            .replace('\\', "/");

        // Derive group and category from path:
        //   features/combat/impl/legit.cpp -> category=combat
        //   hooks/impl/cheat.cpp           -> category=hooks
        //   systems/impl/input.cpp         -> category=systems
        let (category, is_hooks) = if relative.starts_with("features/") {
            let rest = &relative["features/".len()..];
            (
                rest.split('/')
                    .next()
                    .unwrap_or("uncategorized")
                    .to_string(),
                false,
            )
        } else if relative.starts_with("hooks/") {
            ("hooks".to_string(), true)
        } else if relative.starts_with("systems/") {
            ("systems".to_string(), false)
        } else {
            ("uncategorized".to_string(), false)
        };

        let name = path
            .file_stem()
            .and_then(|n| n.to_str())
            .unwrap_or("")
            .to_string();

        // Extract PATTERN (patterns::xxx) / PATTERN(patterns::xxx) names.
        // Tolerant to arbitrary whitespace between the macro, paren and argument.
        let patterns: Vec<String> = {
            let mut v: Vec<String> = Vec::new();
            let mut rest: &str = &text;
            while let Some(idx) = rest.find("PATTERN") {
                rest = rest[idx + "PATTERN".len()..].trim_start();
                if !rest.starts_with('(') {
                    continue;
                }
                rest = &rest[1..];
                let end = match rest.find(')') {
                    Some(e) => e,
                    None => break,
                };
                let inner = rest[..end].trim();
                let pname = inner
                    .split("::")
                    .last()
                    .unwrap_or(inner)
                    .trim_matches(|c: char| c.is_whitespace() || c == '"');
                if pname.len() > 2 && pname != "name" {
                    v.push(pname.to_string());
                }
                rest = &rest[end + 1..];
            }
            v.sort();
            v.dedup();
            v
        };

        // Hook registrations look like: xs ("hook_name"), PATTERN (patterns::x)
        let hook_names: Vec<String> = {
            let mut v = Vec::new();
            let mut rest: &str = &text;
            while let Some(idx) = rest.find("xs") {
                rest = rest[idx + "xs".len()..].trim_start();
                if !rest.starts_with('(') {
                    continue;
                }
                rest = &rest[1..];
                let end = match rest.find(')') {
                    Some(e) => e,
                    None => break,
                };
                let hname = rest[..end]
                    .trim()
                    .trim_matches(|c: char| c == '"' || c.is_whitespace());
                if !hname.is_empty() && hname.len() > 2 {
                    v.push(hname.to_string());
                }
                rest = &rest[end + 1..];
            }
            v.sort();
            v.dedup();
            v.truncate(16);
            v
        };

        // g_memory->get_method calls (direct vtable slot usage), if any
        let vtable_methods: Vec<String> = {
            let mut v = Vec::new();
            for line in text.lines() {
                if line.contains("get_method") {
                    if let Some(idx) = line.find("get_method") {
                        let after = &line[idx..];
                        if let Some(idx2) = after.find('(') {
                            let args = &after[idx2 + 1..];
                            if let Some(idx3) = args.find(')') {
                                let args_str = &args[..idx3];
                                let parts: Vec<&str> = args_str.split(',').collect();
                                if parts.len() >= 2 {
                                    v.push(format!("vtable[{}]", parts[1].trim()));
                                }
                            }
                        }
                    }
                }
            }
            v.sort();
            v.dedup();
            v
        };

        let summary = if is_hooks {
            format!(
                "Hook do velocity: intercepta funções do jogo via assinaturas de memória ({} hook{} registrado{}, {} pattern{} usada{}).",
                hook_names.len(),
                plural(hook_names.len()),
                plural(hook_names.len()),
                patterns.len(),
                plural(patterns.len()),
                plural(patterns.len())
            )
        } else {
            match velocity_feature_summary(&name) {
                Some(s) => s.to_string(),
                None => format!(
                    "Feature do velocity ({}): usa {} pattern{} do engine via PATTERN(). Clique nos chips abaixo pra ver o nome e abrir no SDK.",
                    name,
                    patterns.len(),
                    plural(patterns.len())
                ),
            }
        };
        let code_snippet = extract_code_snippet(&text);

        out.push(FeatureInfo {
            group: "velocity".to_string(),
            name: if is_hooks {
                format!("hook_{name}")
            } else {
                name
            },
            category,
            summary: summary.to_string(),
            signatures: patterns,
            interfaces: vtable_methods,
            hooks: hook_names,
            code_snippet,
        });
    }
    out
}

fn plural(n: usize) -> &'static str {
    if n == 1 { "" } else { "s" }
}

/// Known one-liners for velocity features; None falls back to an
/// auto-generated description based on the extracted patterns.
fn velocity_feature_summary(name: &str) -> Option<&'static str> {
    Some(match name {
        "agents" => "Agent changer: altera o model do player local para skins de agent.",
        "econ_item_system" => "Sistema EconItem: inicializa cache de itens econ para skins.",
        "gloves" => "Glove changer: substitui o modelo de luvas do player.",
        "guns" => "Gun changer: altera skins de armas durante a sessão.",
        "knives" => "Knife changer: substitui o modelo de faca.",
        "model_changer" => "Model changer: altera modelo de player completo.",
        "extrapolation" => "Lag compensation: prediz movimento futuro com base em latência.",
        "legit" => "Legit aimbot: assistência sutil de mira.",
        "misc" => "Misc combat: anti-aim, jitter, freestanding.",
        "rage" => "Ragebot: mira agressiva com priorização por chance de hit.",
        "shared" => "Shared combat: penetração, extrapolation e utils compartilhados.",
        "item.chams" => "Item chams: material custom em armas/world模型s.",
        "item.glow" => "Item glow: glow em itens no chão.",
        "item.overlay" => "Item overlay: ESP de itens/world模型s.",
        "other.overlay" => "Other overlay: ESP de entidades diversas.",
        "player.chams" => "Player chams: material custom em players.",
        "player.glow" => "Player glow: glow em players.",
        "player.overlay" => "Player overlay: ESP box/health/name em players.",
        "projectile.overlay" => "Projectile overlay: ESP de granadas projetadas.",
        "projectile.tracers" => "Projectile tracers: linhas de predição de granadas.",
        "camera" => "Camera: third-person e FOV custom.",
        "dlight" => "Dynamic light: lanterna custom seguindo arma.",
        "hud" => "HUD: elementos custom de HUD/informações.",
        "impacts" => "Impacts: marcadores de impacto em superfícies.",
        "other" => "Miscellaneous: features diversas de world/movement.",
        "projectile.trajectory" => "Projectile trajectory: predição de trajetória de granadas.",
        "removals" => "Removals: remove elementos visuais indesejados.",
        "scoreboard_weapons" => "Scoreboard weapons: mostra armas no scoreboard.",
        "airstrafe" => "Autostrafer: redireciona mouse para bunnyhop no ar.",
        "bunnyhop" => "Bunnyhop: pula automaticamente ao tocar no chão.",
        "edgebug" => "Edgebug: timing de duck para anular dano de queda.",
        "edgejump" => "Edgejump: pulo no último frame de uma borda.",
        "edgestop" => "Edgestop: trava na borda em vez de cair.",
        "fastladder" => "Fast ladder: subida rápida em escadas/ladders.",
        "jumpbug" => "Jumpbug: timing de duck+salt para evitar dano.",
        "slowwalk" => "Slow walk: velocidade reduzida controlada.",
        "test_strafer" => "Test strafer: testes de movement helpers.",
        "motion_blur" => "Motion blur: efeito de blur em movimento.",
        "scene" => "Scene: renderização de cena/world.",
        "smoke" => "Smoke: manipulação de smoke grenades.",
        "weather" => "Weather: controle de clima/visibilidade.",
        "cheat" => "Cheat hooks: hooks principais do cheat (init, frame, etc).",
        "utility" => "Utility: helpers de memória, crypto, anti-debug.",
        _ => return None,
    })
}

fn feature_summary(group: &str, name: &str) -> &'static str {
    // Fatality feature/hook one-liners. Everything not listed falls back
    // to a generic note so the catalog always renders something useful.
    let key = if group == "hooks" {
        format!("hook::{name}")
    } else {
        format!("feat::{name}")
    };
    match key.as_str() {
        "feat::aimbot" => {
            "Ragebot: seleciona alvos, resolve hitboxes e decide quando disparar com base na constatação dos alvos, a arma da vez e a janela de lag/legit."
        }
        "feat::aimbot_helpers" => {
            "Ajudantes compartilhados do ragebot: scans de alvos, autostop e heurística de priorização."
        }
        "feat::animations" => {
            "Animações locais corrigidas/forçadas (visual do player que os outros veem), incluindo snapping, layers e model bones."
        }
        "feat::antiaim" => {
            "Anti-aim: controla yaw/pitch e passes de animação para dificultar o hit dos inimigos."
        }
        "feat::autostrafer" => {
            "Autostrafer no ar: redireciona o mouse para maximizar velocidade em bunnyhop."
        }
        "feat::beams" => "Beams/efeitos simulados (traçadores custom de balas, explosões, etc.).",
        "feat::bone_setup" => {
            "Cálculo de bones/poses do player para criação fiel do alvo (espelhado de matrizes)."
        }
        "feat::chams" => {
            "Chams: cor sólida/fresnel/normal nos materiais dos players, com suporte a material custom."
        }
        "feat::console_log" => "Log no console do jogo: mensagens informativas do cheat.",
        "feat::entity_rendering" => {
            "Renderização de entidades adicionais (radar custom, mundo) via material system."
        }
        "feat::flashlight" => {
            "Lanterna custom (flashlight) seguindo a câmera/arma, com luz direcional."
        }
        "feat::freestanding" => {
            "Freestanding: vira o antiaim para o lado detectado como assistível pelos inimigos."
        }
        "feat::glow" => "Glow em players/entidades (caixa brilhante) via glow object manager.",
        "feat::grenade_pred" => {
            "Predição de granadas: desenha trajetória/impacto de HE, flash, smoke e molotov."
        }
        "feat::hitmarker" => "Hitmarker na tela quando acerta o inimigo (com som opcional).",
        "feat::hitscan" => {
            "Hitscan (HvH): dispara em múltiplos alvos numa mesma execução de shoot."
        }
        "feat::inventorychanger" => {
            "Inventory changer: skin/agente/nametag/vagas via econ na conta local."
        }
        "feat::knifebot" => "Knifebot: tenta facar inimigos quando em alcance ideal (backstab).",
        "feat::lag_compensation" => {
            "Lag compensation: armazena snapshots e resolve o melhor momento de tiro num alvo."
        }
        "feat::legit" => {
            "Legit assist: aim assist sutil, triggers e anti-recoil para uso em servidores comuns."
        }
        "feat::misc" => {
            "Misc: reveal ranks, set clantag, killfeed control, deathnotice limit, smoke clearing e checksum."
        }
        "feat::mt" => "Multi-threading: infraestrutura de threadpool usada pelo scan de alvos.",
        "feat::player_log" => {
            "Log de players vistos (nome, hp, keystrokes) para uso interno no menu."
        }
        "feat::playerperf" => "Perf de players: coleta de métricas de latência/frames por jogador.",
        "feat::prediction" => {
            "Prediction engine: simula o movimento local (tickbase, latency, commands) para decidir tiros."
        }
        "feat::resolver" => "Resolver: estima o side/do antiaim inimigo e ajusta o tiro (resolve).",
        "feat::shared_data" => "Dados compartilhados entre features (voicedata/constructor).",
        "feat::skinchanger" => {
            "Skin changer: modelos, skins, agents, gloves e statrak customizados."
        }
        "feat::sound_esp" => "Sound ESP: indica visualmente sons de passos/tiros/armas inimigas.",
        "feat::thirdperson" => "Third-person: câmera atrás do player (with camera-offset).",
        "feat::tickbase" => "Tickbase manipulation: reorder/shift dos comandos para o ragebot.",
        "feat::visuals" => {
            "Visuals: ESP box/health/name/ammo, chams de parede, glow & mais no mundo."
        }
        "feat::wall_penetration" => {
            "Autowall: trail da bala, dano através de paredes e cálculo de penetração."
        }
        "hook::con_vars" => {
            "Hook de cvar: intercepta leitura/escrita de cvars para esconder o cheat."
        }
        "hook::create_move" => {
            "CreateMove/CL_Move: cria e despacha usercmds (entrada, subtick, escala de mouse)."
        }
        "hook::do_post_screen_space_effects" => {
            "Pós-processamento de tela: onde o glow/grain custom é aplicado."
        }
        "hook::draw_model_execute" => "DrawModelExecute: chams e hides de modelo por material.",
        "hook::emit_sound" => {
            "EmitSound: omite/permite sons (som de steps, passos) para sound ESP."
        }
        "hook::estimate_abs_velocity" => {
            "EstimateAbsVelocity: vel absoluta precisa para predição/autostrafer."
        }
        "hook::find_material" => "FindMaterial: intercepta material lookups (usado pelos chams).",
        "hook::frame_stage_notify" => {
            "FrameStageNotify: hooks por estágio de frame (update, render)."
        }
        "hook::is_box_visible" => "IsBoxVisible: otimiza visibilidade de caixas (freestanding).",
        "hook::is_connected" => "IsConnected: controla estado de conexão/inventário.",
        "hook::level_init_post_entity" => {
            "LevelInit post-entity: reinicializa caches ao trocar de mapa."
        }
        "hook::level_shutdown" => "LevelShutdown: limpa estado quando sai do mapa.",
        "hook::lua" => "Lua engine hook: registra a VM Lua do cheat e executa scripts.",
        "hook::misc" => "Hooks miscelâneos: NTQueryVirtualMemory, handles e particle draw.",
        "hook::net_props" => {
            "NetProps: escrita otimizada de propriedades de rede (layers de animação)."
        }
        "hook::override_view" => "OverrideView: aplica fov/view model offsets e trace de olhar.",
        "hook::packet_start" => "PacketStart: intercepta inicio de pacote/snapshot de rede.",
        "hook::paint_traverse" => {
            "PaintTraverse: onde o menu e o HUD custom são desenhados (via panel)."
        }
        "hook::physics_simulate" => {
            "PhysicsSimulate: simulação física por command (predição de gravidade)."
        }
        "hook::player" => {
            "Hooks de player: animstate/abs angles, calc view, eye pos e fire events."
        }
        "hook::present" => "Present (DX): renderiza o quadro final (overlay/menu).",
        "hook::process_input" => {
            "ProcessInput: processa input do mouse/réticulo/hud (scope, reticle)."
        }
        "hook::render_view" => "RenderView: aplica pós-processamento e tweaks de câmera.",
        "hook::reset" => "Reset (DX): re-cria buffers quando a resolução muda.",
        "hook::run_command" => {
            "RunCommand: executa comandos de input/prediction no client do player."
        }
        "hook::scene_end" => "SceneEnd: última passada de render 3D (chams/esp do mundo).",
        "hook::sequence" => "Sequence (CStudioHdr): controla efeitos e modelos de animação.",
        "hook::setup_bones_calls" => {
            "SetupBones: força/controla a montagem de bones para o alvo visual."
        }
        "hook::wnd_proc" => {
            "WndProc: captura teclado/mouse para o menu (sem perder input no jogo)."
        }
        _ => "Feature/hook do fatality (sem resumo específico ainda).",
    }
}

fn empty_snapshot() -> Snapshot {
    CATEGORIES
        .iter()
        .map(|category| ((*category).to_string(), Vec::new()))
        .collect()
}

fn write_snapshot(root: &Path, snapshot: &Snapshot) -> Result<()> {
    for category in CATEGORIES {
        let records = snapshot
            .get(*category)
            .map(Vec::as_slice)
            .unwrap_or_default();
        fs::write(
            root.join(format!("{category}.json")),
            serde_json::to_vec_pretty(records)?,
        )?;
    }
    Ok(())
}

fn extract_csgo(root: &Path) -> Result<Snapshot> {
    if !root.is_dir() {
        anyhow::bail!("source directory not found: {}", root.display());
    }
    let mut snapshot = empty_snapshot();
    let mut files = Vec::new();
    collect_source_files(root, &mut files)?;
    files.sort();

    for path in files {
        let Ok(text) = fs::read_to_string(&path) else {
            continue;
        };
        let relative = path
            .strip_prefix(root)
            .unwrap_or(&path)
            .display()
            .to_string();
        let mut class_ctx: Option<String> = None;
        let mut vtable_slot = 0usize;
        for (index, line) in text.lines().enumerate() {
            let trimmed = line.trim();
            let line_number = index + 1;
            if let Some((name, value)) = parse_constexpr(trimmed) {
                let category = if name.starts_with("sig_") {
                    Some("patterns")
                } else if name.starts_with("interface_") {
                    Some("interfaces")
                } else if name.to_ascii_lowercase().contains("offset") {
                    Some("offsets")
                } else {
                    None
                };
                if let Some(category) = category {
                    push_record(
                        &mut snapshot,
                        category,
                        name,
                        value,
                        "",
                        "",
                        &relative,
                        line_number,
                        trimmed,
                    );
                }
            }
            if !trimmed.starts_with("#define")
                && let Some((value, name)) = parse_macro_call(trimmed, "VFUNC")
            {
                push_record(
                    &mut snapshot,
                    "vtables",
                    &name,
                    &value,
                    "",
                    // Enclosing class: VFUNC macros live inside interface
                    // bodies, and update_class_ctx runs after this line.
                    class_ctx.as_deref().unwrap_or(""),
                    &relative,
                    line_number,
                    trimmed,
                );
            }
            update_class_ctx(trimmed, &mut class_ctx, &mut vtable_slot);
            if let Some(vmethod) = parse_virtual_method(trimmed, &class_ctx) {
                vtable_slot += 1;
                push_record(
                    &mut snapshot,
                    "vtables",
                    &vmethod.name,
                    &vtable_slot.to_string(),
                    "",
                    &vmethod.class,
                    &relative,
                    line_number,
                    trimmed,
                );
            }
            if !trimmed.starts_with("#define")
                && let Some((name, value)) = parse_mfunc(trimmed)
            {
                push_record(
                    &mut snapshot,
                    "patterns",
                    &name,
                    &value,
                    "",
                    "MFUNC",
                    &relative,
                    line_number,
                    trimmed,
                );
            }
            for macro_name in ["OFFSET", "POFFSET", "AOFFSET", "APOFFSET"] {
                if let Some((name, value)) = parse_macro_call(trimmed, macro_name) {
                    push_record(
                        &mut snapshot,
                        "schemas",
                        &name,
                        &value,
                        "",
                        "",
                        &relative,
                        line_number,
                        trimmed,
                    );
                }
            }
            if let Some(name) = single_macro_arg(trimmed, "var") {
                push_record(
                    &mut snapshot,
                    "convars",
                    &name,
                    "",
                    "",
                    "",
                    &relative,
                    line_number,
                    trimmed,
                );
            }
            for token in identifier_tokens(trimmed) {
                if (token.ends_with("PB") || token.contains("Msg_")) && token.len() > 2 {
                    push_record(
                        &mut snapshot,
                        "protobufs",
                        token,
                        "",
                        "",
                        "",
                        &relative,
                        line_number,
                        trimmed,
                    );
                }
            }
            if let Some((name, value)) = parse_button_define(trimmed) {
                push_record(
                    &mut snapshot,
                    "buttons",
                    &name,
                    &value,
                    "",
                    "",
                    &relative,
                    line_number,
                    trimmed,
                );
            }
            for literal in string_literals(trimmed) {
                if literal.starts_with("weapon_") {
                    push_record(
                        &mut snapshot,
                        "weapons",
                        &literal,
                        "",
                        "",
                        "",
                        &relative,
                        line_number,
                        trimmed,
                    );
                }
                if looks_like_event(trimmed, &literal) {
                    push_record(
                        &mut snapshot,
                        "gameevents",
                        &literal,
                        "",
                        "",
                        "",
                        &relative,
                        line_number,
                        trimmed,
                    );
                }
            }
        }
    }
    dedupe_snapshot(&mut snapshot);
    merge_duplicate_records(&mut snapshot);
    Ok(snapshot)
}

fn extract_cs2(root: &Path, errors: &mut Vec<String>) -> Snapshot {
    let mut snapshot = empty_snapshot();
    let mut read = |path: &str| -> Value {
        let full = root.join(path);
        match fs::read(&full)
            .with_context(|| format!("read {}", full.display()))
            .and_then(|bytes| {
                serde_json::from_slice(&bytes).with_context(|| format!("parse {}", full.display()))
            }) {
            Ok(value) => value,
            Err(error) => {
                errors.push(format!("CS2 {path}: {error:#}"));
                Value::Null
            }
        }
    };

    let patterns = read("patterns/patterns.json");
    // One image base per module. The dumper reports an absolute VA per row, so
    // recover each module's base from its own rows and use it to normalise any
    // row that only published a VA.
    let mut image_bases: BTreeMap<String, u64> = BTreeMap::new();
    for item in patterns["patterns"].as_array().into_iter().flatten() {
        let module = item["module"].as_str().unwrap_or("");
        if let (Some(rva), Some(va)) = (
            item["rva"].as_u64(),
            item["va"].as_u64().or_else(|| parse_addr(&display_json(&item["va"]))),
        ) {
            if va > rva && !module.is_empty() {
                image_bases.insert(module.to_string(), va - rva);
            }
        }
    }
    for item in patterns["patterns"].as_array().into_iter().flatten() {
        let name = item["name"].as_str().unwrap_or("");
        let module = item["module"].as_str().unwrap_or("");
        let rva = item["rva"]
            .as_u64()
            .or_else(|| parse_addr(&display_json(&item["rva"])));
        let va = item["va"]
            .as_u64()
            .or_else(|| parse_addr(&display_json(&item["va"])));
        let (rva, va) = address_pair(rva, va, image_bases.get(module).copied());
        let aliases = item["aliases"]
            .as_array()
            .into_iter()
            .flatten()
            .filter_map(|alias| alias.as_str())
            .filter(|alias| !alias.is_empty() && *alias != name)
            .map(str::to_string)
            .collect::<Vec<_>>();
        // The value is the RVA, never the VA: a VA is build-specific and can
        // never match across builds.
        push_addr_record(
            &mut snapshot,
            "patterns",
            name,
            &rva.map(|rva| rva.to_string()).unwrap_or_else(|| display_json(&item["rva"])),
            module,
            item["prototype"].as_str().unwrap_or(""),
            "patterns/patterns.json",
            0,
            item["pattern"].as_str().unwrap_or(""),
            rva,
            va,
            aliases,
        );
    }

    let offsets = read("offsets/offsets.json");
    for (module, values) in object_entries(&offsets) {
        for (name, value) in object_entries(values) {
            // `offsets.json` publishes module-relative addresses, so these are
            // directly comparable RVAs (schemas field offsets below are not).
            let rva = parse_addr(&display_json(value));
            push_addr_record(
                &mut snapshot,
                "offsets",
                name,
                &display_json(value),
                module,
                "",
                "offsets/offsets.json",
                0,
                "",
                rva,
                None,
                Vec::new(),
            );
            // Source1 exposed several subsystems as interfaces. Source2 moved
            // them to module globals; publish those globals in the interface
            // comparison so the architectural replacement is visible.
            if matches!(
                name,
                "dwEntityList"
                    | "dwGameRules"
                    | "dwGlobalVars"
                    | "dwGlowManager"
                    | "dwPrediction"
                    | "dwCSGOInput"
                    | "dwViewRender"
            ) {
                push_addr_record(
                    &mut snapshot,
                    "interfaces",
                    name,
                    &display_json(value),
                    module,
                    "Source2 global (replaces Source1 interface)",
                    "offsets/offsets.json",
                    0,
                    "",
                    rva,
                    None,
                    Vec::new(),
                );
            }
        }
    }

    // Pattern-resolved globals that replaced Source1 singleton interfaces.
    for item in patterns["patterns"].as_array().into_iter().flatten() {
        let name = item["name"].as_str().unwrap_or("");
        if name == "pHudPanel" {
            let module = item["module"].as_str().unwrap_or("client.dll");
            let (rva, va) = address_pair(
                item["rva"].as_u64(),
                item["va"].as_u64(),
                image_bases.get(module).copied(),
            );
            push_addr_record(
                &mut snapshot,
                "interfaces",
                name,
                &rva.map(|rva| rva.to_string()).unwrap_or_else(|| display_json(&item["rva"])),
                module,
                "Source2 global (replaces Source1 HUD interface)",
                "patterns/patterns.json",
                0,
                "",
                rva,
                va,
                Vec::new(),
            );
        }
    }

    let buttons = read("buttons.json");
    for (module, values) in object_entries(&buttons) {
        for (name, value) in object_entries(values) {
            push_addr_record(
                &mut snapshot,
                "buttons",
                name,
                &display_json(value),
                module,
                "",
                "buttons.json",
                0,
                "",
                parse_addr(&display_json(value)),
                None,
                Vec::new(),
            );
        }
    }

    let protobufs = read("protobufs/protobufs.json");
    for (module, messages) in object_entries(&protobufs) {
        for (name, info) in object_entries(messages) {
            json_record(
                &mut snapshot,
                "protobufs",
                name,
                display_json(&info["size"]),
                module,
                "message",
                "protobufs/protobufs.json",
            );
        }
    }

    let vtables = read("interfaces/vtables.json");
    for (module, interfaces) in object_entries(&vtables["modules"]) {
        for (interface, info) in object_entries(interfaces) {
            let method_count = info["methods"].as_array().map(Vec::len).unwrap_or(0);
            json_record(
                &mut snapshot,
                "interfaces",
                interface,
                method_count.to_string(),
                module,
                info["rtti_class"].as_str().unwrap_or(""),
                "interfaces/vtables.json",
            );
            let rtti = info["rtti_class"].as_str().unwrap_or("").to_string();
            for method in info["methods"].as_array().into_iter().flatten() {
                let name = method["name"]
                    .as_str()
                    .filter(|name| !name.is_empty())
                    .map(str::to_string)
                    .unwrap_or_else(|| {
                        format!("{interface}::method_{}", display_json(&method["index"]))
                    });
                // The slot index identifies the method; the RVA says where the
                // implementation landed in this build. Both matter, so keep the
                // slot as the value and the RVA as the comparable address.
                push_addr_record(
                    &mut snapshot,
                    "vtables",
                    &name,
                    &display_json(&method["index"]),
                    module,
                    interface,
                    "interfaces/vtables.json",
                    0,
                    "",
                    method["rva"].as_u64(),
                    None,
                    // Carry the RTTI class so the matcher can compare CSGO
                    // class names against CS2 classes, not only interfaces.
                    if rtti.is_empty() {
                        Vec::new()
                    } else {
                        vec![rtti.clone()]
                    },
                );
            }
        }
    }

    let schemas = read("schemas/schemas.json");
    for (module, data) in object_entries(&schemas) {
        for class in data["classes"].as_array().into_iter().flatten() {
            let class_name = class["name"].as_str().unwrap_or("");
            for field in class["fields"].as_array().into_iter().flatten() {
                let field_name = field["name"].as_str().unwrap_or("");
                let field_offset = display_json(&field["offset"]);
                json_record(
                    &mut snapshot,
                    "schemas",
                    field_name,
                    field_offset.clone(),
                    module,
                    class_name,
                    "schemas/schemas.json",
                );
                // Source1 netvars were consumed as offsets. Feed Source2 schema
                // fields into that category as well so normal Offset comparison
                // can find class-field replacements instead of only globals.
                json_record(
                    &mut snapshot,
                    "offsets",
                    field_name,
                    field_offset,
                    module,
                    class_name,
                    "schemas/schemas.json",
                );
            }
        }
    }

    let convars = read("convars/convars.json");
    for key in ["convars", "commands"] {
        for item in convars[key].as_array().into_iter().flatten() {
            json_record(
                &mut snapshot,
                "convars",
                item["name"].as_str().unwrap_or(""),
                display_json(&item["value"]),
                "",
                key,
                "convars/convars.json",
            );
        }
    }

    let events = read("gameevents/gameevents.json");
    for item in events["events"].as_array().into_iter().flatten() {
        json_record(
            &mut snapshot,
            "gameevents",
            item["name"].as_str().unwrap_or(""),
            display_json(&item["id"]),
            "",
            "",
            "gameevents/gameevents.json",
        );
    }

    let weapons = read("weapons/weapons.json");
    for item in weapons["weapons"].as_array().into_iter().flatten() {
        json_record(
            &mut snapshot,
            "weapons",
            item["name"].as_str().unwrap_or(""),
            display_json(&item["damage"]),
            "client.dll",
            "damage",
            "weapons/weapons.json",
        );
    }
    dedupe_snapshot(&mut snapshot);
    merge_duplicate_records(&mut snapshot);
    snapshot
}

fn collect_source_files(root: &Path, output: &mut Vec<PathBuf>) -> Result<()> {
    for entry in fs::read_dir(root)? {
        let entry = entry?;
        let path = entry.path();
        if path.is_dir() {
            collect_source_files(&path, output)?;
        } else if matches!(
            path.extension()
                .and_then(|x| x.to_str())
                .map(str::to_ascii_lowercase)
                .as_deref(),
            Some("h" | "hpp" | "cpp" | "cc" | "cxx" | "proto")
        ) {
            output.push(path);
        }
    }
    Ok(())
}

fn parse_constexpr(line: &str) -> Option<(&str, &str)> {
    if !line.contains("constexpr") || !line.contains('=') {
        return None;
    }
    let (left, right) = line.split_once('=')?;
    let name = left
        .split_whitespace()
        .last()?
        .trim_matches(|c: char| c == '*' || c == '&');
    if name.is_empty() || !name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_') {
        return None;
    }
    Some((name, right.split(';').next()?.trim()))
}

#[derive(Clone)]
struct VirtualMethod {
    name: String,
    class: String,
}

/// Update the current enclosing class name when a class/struct declaration
/// is seen, and reset the sequential vtable slot counter for a new class.
fn update_class_ctx(trimmed: &str, class_ctx: &mut Option<String>, vtable_slot: &mut usize) {
    if trimmed.starts_with('{') || trimmed.starts_with("};") || trimmed == "" {
        // closing brace ends the previous class body
        if trimmed.starts_with("};") {
            *class_ctx = None;
        }
        return;
    }
    if let Some(rest) = trimmed
        .strip_prefix("class ")
        .or_else(|| trimmed.strip_prefix("struct "))
    {
        let name = rest
            .split(|c: char| c.is_whitespace() || c == ':' || c == '{')
            .next();
        if let Some(name) = name
            && !name.is_empty()
            && name != "__declspec"
            && !trimmed.contains(";")
            && !trimmed.contains("(")
        {
            *class_ctx = Some(name.to_string());
            *vtable_slot = 0;
        }
    }
}

/// Extract a `virtual ... name(args...)` method declaration from an interface
/// header line, tagged with the enclosing class name.
fn parse_virtual_method(trimmed: &str, class_ctx: &Option<String>) -> Option<VirtualMethod> {
    if !trimmed.starts_with("virtual ") || trimmed.contains("= delete") {
        return None;
    }
    // Strip the leading `virtual` keyword and any specifiers, then read the method
    // name that immediately precedes the first `(`.
    let after = &trimmed["virtual".len()..];
    let paren = after.find('(')?.min(after.len());
    let head = &after[..paren];
    let name = head
        .split_whitespace()
        .fold(None, |acc: Option<&str>, tok| {
            let t = tok.trim_matches(|c: char| c == '*' || c == '&' || c == '~');
            if t.is_empty() || t.contains(':') || t.contains('<') || t.contains('=') {
                acc
            } else {
                Some(t)
            }
        })?;
    if name.is_empty() {
        return None;
    }
    Some(VirtualMethod {
        name: name.to_string(),
        class: class_ctx.clone().unwrap_or_default(),
    })
}

fn parse_macro_call(line: &str, macro_name: &str) -> Option<(String, String)> {
    let start = line.find(&format!("{macro_name}("))? + macro_name.len() + 1;
    let args = split_args(&line[start..]);
    if args.len() < 2 {
        return None;
    }
    if macro_name == "VFUNC" {
        Some((args[0].trim().to_string(), function_name(&args[1])?))
    } else {
        Some((function_name(&args[0])?, args.last()?.trim().to_string()))
    }
}

fn split_args(input: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut current = String::new();
    let mut depth = 0i32;
    for ch in input.chars() {
        match ch {
            '(' | '<' | '[' => {
                depth += 1;
                current.push(ch);
            }
            ')' if depth == 0 => {
                if !current.trim().is_empty() {
                    out.push(current.trim().to_string());
                }
                break;
            }
            ')' | '>' | ']' => {
                depth -= 1;
                current.push(ch);
            }
            ',' if depth == 0 => {
                out.push(current.trim().to_string());
                current.clear();
            }
            _ => current.push(ch),
        }
    }
    out
}

fn function_name(value: &str) -> Option<String> {
    let name = value
        .split('(')
        .next()?
        .split_whitespace()
        .last()?
        .trim_matches(|c: char| c == '*' || c == '&');
    (!name.is_empty()).then(|| name.to_string())
}

fn single_macro_arg(line: &str, macro_name: &str) -> Option<String> {
    let start = line.find(&format!("{macro_name}("))? + macro_name.len() + 1;
    let end = line[start..].find(')')? + start;
    let value = line[start..end].trim();
    (!value.is_empty() && value.chars().all(|c| c.is_ascii_alphanumeric() || c == '_'))
        .then(|| value.to_string())
}

fn parse_mfunc(line: &str) -> Option<(String, String)> {
    let start = line.find("MFUNC(")? + 6;
    let args = split_args(&line[start..]);
    let function = function_name(args.first()?)?;
    let signature = args
        .get(2)?
        .split(|c: char| !c.is_ascii_alphanumeric() && c != '_')
        .find(|token| token.starts_with("sig_"))?;
    Some((signature.to_string(), function))
}

fn parse_button_define(line: &str) -> Option<(String, String)> {
    let rest = line.strip_prefix("#define")?.trim();
    let mut parts = rest.split_whitespace();
    let name = parts.next()?.strip_prefix("IN_")?.to_ascii_lowercase();
    Some((name, parts.collect::<Vec<_>>().join(" ")))
}

fn identifier_tokens(line: &str) -> Vec<&str> {
    line.split(|c: char| !c.is_ascii_alphanumeric() && c != '_')
        .filter(|s| !s.is_empty())
        .collect()
}

fn string_literals(line: &str) -> Vec<String> {
    let mut result = Vec::new();
    let mut rest = line;
    while let Some(start) = rest.find('"') {
        rest = &rest[start + 1..];
        let Some(end) = rest.find('"') else { break };
        result.push(rest[..end].to_string());
        rest = &rest[end + 1..];
    }
    result
}

fn looks_like_event(line: &str, literal: &str) -> bool {
    literal.contains('_')
        && !literal.contains('/')
        && (line.to_ascii_lowercase().contains("event") || line.contains("FireEvent"))
}

fn push_record(
    snapshot: &mut Snapshot,
    category: &str,
    name: &str,
    value: &str,
    module: &str,
    context: &str,
    source: &str,
    line: usize,
    raw: &str,
) {
    if name.is_empty() {
        return;
    }
    snapshot
        .entry(category.to_string())
        .or_default()
        .push(Record {
            name: name.to_string(),
            normalized: normalize(name),
            value: value.to_string(),
            module: module.to_string(),
            context: context.to_string(),
            source: source.to_string(),
            line,
            raw: raw.to_string(),
            rva: None,
            va: None,
            aliases: Vec::new(),
        });
}

/// Parse a dump address: `0x…` hex or plain decimal. Anything else (a hash,
/// a prototype, a bit flag) yields `None` so it never enters address matching.
fn parse_addr(value: &str) -> Option<u64> {
    let value = value.trim();
    let (digits, radix) = match value
        .strip_prefix("0x")
        .or_else(|| value.strip_prefix("0X"))
    {
        Some(rest) => (rest, 16),
        None => (value, 10),
    };
    if digits.is_empty() || !digits.chars().all(|ch| ch.is_digit(radix)) {
        return None;
    }
    u64::from_str_radix(digits, radix).ok()
}

/// The comparison unit is the RVA: a VA is meaningless across builds because
/// every module is mapped at a different base (`client.dll` and `engine2.dll`
/// share no base), so a raw VA comparison only ever produces false negatives.
/// The dump carries both; prefer `rva`, and fall back to `va - image base`
/// where only the VA is published.
fn address_pair(rva: Option<u64>, va: Option<u64>, image_base: Option<u64>) -> (Option<u64>, Option<u64>) {
    let base = image_base.filter(|base| *base != 0);
    match (rva, va, base) {
        (Some(rva), va, base) => {
            let va = va.or_else(|| base.map(|base| base + rva));
            (Some(rva), va)
        }
        (None, Some(va), Some(base)) if va > base => (Some(va - base), Some(va)),
        (None, Some(va), _) => (None, Some(va)),
        (None, None, _) => (None, None),
    }
}

/// `push_record` plus the address/alias fields, for the categories whose dump
/// output carries a module-relative address.
#[allow(clippy::too_many_arguments)]
fn push_addr_record(
    snapshot: &mut Snapshot,
    category: &str,
    name: &str,
    value: &str,
    module: &str,
    context: &str,
    source: &str,
    line: usize,
    raw: &str,
    rva: Option<u64>,
    va: Option<u64>,
    aliases: Vec<String>,
) {
    push_record(snapshot, category, name, value, module, context, source, line, raw);
    if let Some(record) = snapshot.get_mut(category).and_then(|records| records.last_mut()) {
        record.rva = rva;
        record.va = va;
        record.aliases = aliases;
    }
}

fn json_record(
    snapshot: &mut Snapshot,
    category: &str,
    name: &str,
    value: String,
    module: &str,
    context: &str,
    source: &str,
) {
    push_record(
        snapshot, category, name, &value, module, context, source, 0, "",
    );
}

fn object_entries(value: &Value) -> impl Iterator<Item = (&str, &Value)> {
    value
        .as_object()
        .into_iter()
        .flat_map(|object| object.iter().map(|(key, value)| (key.as_str(), value)))
}

fn display_json(value: &Value) -> String {
    match value {
        Value::Null => String::new(),
        Value::String(value) => value.clone(),
        other => other.to_string(),
    }
}

/// Dedupe key for one record, or `None` when the row is already unique.
///
/// Only two Source1 categories publish the *same* logical entry under several
/// rows, and each would otherwise match the same Source2 target once per row:
/// a signature appears once as the obfuscated `constexpr` and again as its
/// `MFUNC` binding, and one netvar is emitted once per access site
/// (`CBasePlayer_m_vecViewOffset_0_`, `_1_`, `_2_`). Everything else is left
/// alone on purpose — the same method name in two classes, or at two vtable
/// slots, is genuinely two different entries.
fn dedupe_key(category: &str, record: &Record) -> Option<String> {
    match category {
        "patterns" => Some(record.normalized.clone()),
        "offsets" => Some(normalize_offset_name(&record.normalized)),
        _ => None,
    }
}

/// Fold the duplicate rows a dump emits for one logical entry into a single
/// record. The survivor keeps the richer binding (an `MFUNC` row carries the
/// resolved function name) and every folded name lands in `aliases`, so nothing
/// is lost and one Source2 entry is no longer claimed by N Source1 rows.
fn merge_duplicate_records(snapshot: &mut Snapshot) {
    for (category, records) in snapshot.iter_mut() {
        let mut order: Vec<String> = Vec::new();
        let mut groups: BTreeMap<String, Vec<Record>> = BTreeMap::new();
        let mut singles: Vec<Record> = Vec::new();
        for record in records.drain(..) {
            let Some(key) = dedupe_key(category, &record) else {
                singles.push(record);
                continue;
            };
            if !groups.contains_key(&key) {
                order.push(key.clone());
            }
            groups.entry(key).or_default().push(record);
        }
        if groups.is_empty() {
            *records = singles;
            continue;
        }
        let mut merged = singles;
        for key in order {
            let mut group = groups.remove(&key).unwrap_or_default();
            if group.len() == 1 {
                merged.extend(group);
                continue;
            }
            // Prefer a bound row (context set) over a bare hash/constexpr row.
            group.sort_by_key(|record| (record.context.is_empty(), record.name.clone()));
            let mut survivor = group.remove(0);
            for other in group {
                if survivor.rva.is_none() {
                    survivor.rva = other.rva;
                }
                if survivor.va.is_none() {
                    survivor.va = other.va;
                }
                for alias in std::iter::once(other.name.clone())
                    .chain(other.aliases.iter().cloned())
                    .chain(std::iter::once(other.value.clone()))
                {
                    // Obfuscated `0x…` hashes carry no name and no address, so
                    // they are dropped rather than kept as aliases.
                    let usable = !alias.is_empty()
                        && alias != survivor.name
                        && !alias.starts_with("0x")
                        && !survivor.aliases.contains(&alias);
                    if usable {
                        survivor.aliases.push(alias);
                    }
                }
            }
            merged.push(survivor);
        }
        *records = merged;
    }
}

fn dedupe_snapshot(snapshot: &mut Snapshot) {
    for records in snapshot.values_mut() {
        records.sort_by(|a, b| {
            (&a.normalized, &a.context, &a.value, &a.source, a.line).cmp(&(
                &b.normalized,
                &b.context,
                &b.value,
                &b.source,
                b.line,
            ))
        });
        records.dedup_by(|a, b| {
            a.normalized == b.normalized && a.context == b.context && a.value == b.value
        });
    }
}

pub fn normalize(name: &str) -> String {
    let mut expanded = String::new();
    let mut previous_lower = false;
    for ch in name.chars() {
        if ch.is_ascii_uppercase() && previous_lower {
            expanded.push(' ');
        }
        if ch.is_ascii_alphanumeric() {
            expanded.push(ch.to_ascii_lowercase());
        } else {
            expanded.push(' ');
        }
        previous_lower = ch.is_ascii_lowercase();
    }
    let mut tokens: Vec<_> = expanded.split_whitespace().collect();
    if tokens
        .first()
        .is_some_and(|token| ["sig", "dw", "interface", "hook"].contains(token))
    {
        tokens.remove(0);
    }
    tokens.join(" ")
}

fn compare(category: &str, csgo: &[Record], cs2: &[Record]) -> CategoryReport {
    let mut rows = Vec::with_capacity(csgo.len());
    let mut exact = 0;
    let mut similar = 0;
    let mut missing = 0;
    for source in csgo {
        let mut ranked: Vec<(u8, &Record)> = cs2
            .iter()
            .map(|target| (similarity(category, source, target), target))
            .filter(|(score, _)| *score >= 35)
            .collect();
        ranked.sort_by(|a, b| b.0.cmp(&a.0).then_with(|| a.1.name.cmp(&b.1.name)));
        ranked.truncate(3);
        let status = if ranked
            .first()
            .is_some_and(|(score, target)| *score == 100 && source.normalized == target.normalized)
        {
            exact += 1;
            "exact"
        } else if ranked.is_empty() {
            missing += 1;
            "missing"
        } else {
            similar += 1;
            "similar"
        };
        rows.push(ComparisonRow {
            csgo: source.clone(),
            status: status.to_string(),
            candidates: ranked
                .into_iter()
                .map(|(confidence, target)| Candidate {
                    name: target.name.clone(),
                    value: target.value.clone(),
                    module: target.module.clone(),
                    context: target.context.clone(),
                    confidence,
                    source: target.source.clone(),
                    line: target.line,
                    rva: target.rva,
                    va: target.va,
                })
                .collect(),
        });
    }
    rows.sort_by(|a, b| {
        a.csgo
            .name
            .cmp(&b.csgo.name)
            .then_with(|| a.csgo.context.cmp(&b.csgo.context))
    });
    CategoryReport {
        csgo_count: csgo.len(),
        cs2_count: cs2.len(),
        exact,
        similar,
        missing,
        rows,
    }
}

/// Address equivalence, in RVA terms. Two entries are the same symbol when
/// they live at the same RVA of the same module; the same RVA in *another*
/// module is a different symbol entirely, which is the whole reason the
/// comparison cannot use absolute VAs.
fn address_match(left: &Record, right: &Record) -> Option<u8> {
    let (left_rva, right_rva) = (left.rva?, right.rva?);
    if !left.module.is_empty() && !right.module.is_empty() && left.module != right.module {
        return Some(0);
    }
    (left_rva == right_rva).then_some(99)
}

fn similarity(category: &str, left: &Record, right: &Record) -> u8 {
    if let Some(score) = known_equivalent(category, &left.normalized, &right.normalized) {
        return score;
    }
    // Same name in a different module is not the same symbol.
    if !left.module.is_empty() && !right.module.is_empty() && left.module != right.module {
        return 0;
    }
    if let Some(score) = address_match(left, right) {
        return score;
    }
    if category == "patterns"
        && left.context == "MFUNC"
        && let Some((_, method)) = parse_mfunc(&left.raw)
    {
        let method = normalize(&method);
        let generic = ["get", "set", "find", "update", "init", "shutdown"];
        if method == right.normalized && method.len() >= 8 && !generic.contains(&method.as_str()) {
            return 94;
        }
        let score = normalized_similarity(&method, &right.normalized) * 90.0;
        if method.len() >= 8 && score >= 80.0 {
            return score.round() as u8;
        }
    }
    if category == "patterns" && requires_verified_pattern_mapping(&left.normalized) {
        return 0;
    }
    if category == "offsets" {
        let left_name = normalize_offset_name(&left.name);
        let right_name = normalize_offset_name(&right.name);
        if !left_name.is_empty() && left_name == right_name {
            return 94;
        }
        return 0;
    }
    if category == "vtables" {
        let known = known_vtable_equivalent(
            &left.context,
            &left.normalized,
            &right.context,
            &right.normalized,
        )
        .unwrap_or(0);
        return known.max(generic_vtable_score(left, right));
    }
    if left.normalized == right.normalized && !left.normalized.is_empty() {
        return 100;
    }
    let chars = normalized_similarity(&left.normalized, &right.normalized);
    let tokens = token_similarity(&left.normalized, &right.normalized);
    let context =
        if !left.context.is_empty() && normalize(&left.context) == normalize(&right.context) {
            1.0
        } else {
            0.0
        };
    ((chars * 0.65 + tokens * 0.25 + context * 0.10) * 99.0)
        .round()
        .clamp(0.0, 99.0) as u8
}

/// Method names CS2's RTTI dump emits when it could not recover the symbol:
/// `<iface>::method_<n>`, `...::vfunc_<n>`, or an empty base. They carry no
/// identity, so they can never be evidence for or against equivalence.
fn vtable_name_placeholder(name: &str) -> bool {
    let base = name.rsplit("::").next().unwrap_or(name);
    if base.is_empty() {
        return true;
    }
    match base.rsplit_once('_') {
        Some((prefix, digits)) => {
            (prefix.ends_with("vfunc") || prefix.ends_with("method"))
                && !digits.is_empty()
                && digits.chars().all(|digit| digit.is_ascii_digit())
        }
        None => false,
    }
}

/// Interface/class name -> token stems: strips one leading `I`/`C`/`V`,
/// splits camelCase and letter/digit boundaries, drops digit-only tokens and
/// version noise. `IEngineClient`, `CEngineClient`, `EngineClient001` all
/// reduce to `{engine, client}`.
fn interface_stems(name: &str) -> BTreeSet<String> {
    let mut source = name.to_string();
    let mut chars = source.chars();
    if let (Some(first), Some(second)) = (chars.next(), chars.next()) {
        if matches!(first, 'I' | 'C' | 'V') && second.is_uppercase() {
            source = source[first.len_utf8()..].to_string();
        }
    }
    let mut stems = BTreeSet::new();
    let mut word = String::new();
    let mut previous: Option<char> = None;
    for current in source.chars() {
        let boundary = match previous {
            Some(prev) if !prev.is_alphanumeric() => true,
            Some(prev) if prev.is_ascii_lowercase() && current.is_ascii_uppercase() => true,
            Some(prev) if prev.is_ascii_alphabetic() && current.is_ascii_digit() => true,
            Some(prev) if prev.is_ascii_digit() && current.is_ascii_alphabetic() => true,
            _ => false,
        };
        if boundary && !word.is_empty() {
            stems.insert(std::mem::take(&mut word));
        }
        if current.is_alphanumeric() {
            word.push(current.to_ascii_lowercase());
        } else if !word.is_empty() {
            stems.insert(std::mem::take(&mut word));
        }
        previous = Some(current);
    }
    if !word.is_empty() {
        stems.insert(word);
    }
    stems.retain(|token| {
        !token.chars().all(|digit| digit.is_ascii_digit()) && token != "version" && token != "v"
    });
    stems
}

/// 0 = unrelated classes, 1 = one name is a subset of the other, 2 = same
/// class/interface token set. Compared against both the CS2 interface key and
/// its RTTI class (recorded as an alias).
fn vtable_class_level(left_stems: &BTreeSet<String>, right: &Record) -> u8 {
    if left_stems.is_empty() {
        return 0;
    }
    let mut level = 0u8;
    for candidate in std::iter::once(right.context.as_str())
        .chain(right.aliases.iter().map(String::as_str))
    {
        if level == 2 || candidate.is_empty() {
            continue;
        }
        let stems = interface_stems(candidate);
        if stems.is_empty() {
            continue;
        }
        if stems == *left_stems {
            level = 2;
        } else if left_stems.is_subset(&stems) || stems.is_subset(left_stems) {
            level = level.max(1);
        }
    }
    level
}

/// Method names that say nothing about which interface they belong to; an
/// equal generic name across unrelated classes is not a match.
const GENERIC_VTABLE_METHODS: &[&str] = &[
    "init",
    "shutdown",
    "connect",
    "disconnect",
    "flush",
    "read",
    "write",
    "open",
    "seek",
    "tell",
    "size",
    "execute",
    "update",
    "create",
    "destroy",
    "release",
    "frame",
    "render",
    "draw",
    "think",
    "reset",
    "level init",
    "level shutdown",
];

/// Generic (no hand-written rules) vtable matching: equal method name scored
/// by how well the CSGO class matches the CS2 interface/RTTI class, plus a
/// fuzzy pass limited to class-equivalent interfaces.
fn generic_vtable_score(left: &Record, right: &Record) -> u8 {
    if vtable_name_placeholder(&right.name) || left.normalized.is_empty() {
        return 0;
    }
    let right_name = normalize(right.name.rsplit("::").next().unwrap_or(&right.name));
    if right_name.is_empty() {
        return 0;
    }
    let left_stems = interface_stems(&left.context);
    let level = vtable_class_level(&left_stems, right);
    let distinct = left.normalized.len() >= 8
        && !GENERIC_VTABLE_METHODS.contains(&left.normalized.as_str());
    if left.normalized == right_name {
        return match level {
            2 => 100,
            1 => {
                if distinct {
                    92
                } else {
                    80
                }
            }
            _ => {
                if distinct {
                    78
                } else {
                    0
                }
            }
        };
    }
    if level == 2
        && right_name.len() >= 8
        && normalized_similarity(&left.normalized, &right_name) >= 0.85
    {
        return 75;
    }
    0
}

fn known_vtable_equivalent(
    source1_interface: &str,
    source1_method: &str,
    source2_interface: &str,
    source2_method: &str,
) -> Option<u8> {
    let left_if = normalize(source1_interface);
    let right_if = normalize(source2_interface);
    let rules: &[(&str, &str, &str, &str, u8)] = &[
        // IEngineClient (blegacyatt slots: MaxClients=34, IsInGame=35, IsConnected=36,
        //   LocalPlayer=49, LevelName=56, LevelNameShort=57, ProductVersionString=84)
        (
            "IEngineClient",
            "GetMaxClients",
            "Source2EngineToClient001",
            "method_34",
            90,
        ),
        (
            "IEngineClient",
            "IsInGame",
            "Source2EngineToClient001",
            "IsInGame",
            98,
        ),
        (
            "IEngineClient",
            "IsConnected",
            "Source2EngineToClient001",
            "Engine_IsConnected",
            96,
        ),
        (
            "IEngineClient",
            "GetLocalPlayer",
            "Source2EngineToClient001",
            "method_49",
            86,
        ),
        (
            "IEngineClient",
            "GetLevelName",
            "Source2EngineToClient001",
            "GetLevelName",
            98,
        ),
        (
            "IEngineClient",
            "GetLevelNameShort",
            "Source2EngineToClient001",
            "GetLevelNameShort",
            98,
        ),
        (
            "IEngineClient",
            "GetScreenAspectRatio",
            "Source2EngineToClient001",
            "GetScreenAspectRatio",
            98,
        ),
        (
            "IEngineClient",
            "GetProductVersionString",
            "Source2EngineToClient001",
            "method_84",
            82,
        ),
        (
            "IEngineClient",
            "ClientCmd",
            "Source2EngineToClient001",
            "engine_client_cmd",
            92,
        ),
        (
            "IEngineClient",
            "ClientCmd_Unrestricted",
            "Source2EngineToClient001",
            "engine_client_cmd",
            88,
        ),
        (
            "IEngineClient",
            "ExecuteClientCmd",
            "Source2EngineToClient001",
            "engine_client_cmd",
            88,
        ),
        // ISchemaSystem (blegacyatt slots: find_declared_class=2, find_type_scope_for_module=13)
        (
            "ISchemaSystem",
            "FindDeclaredClass",
            "SchemaSystem_001",
            "method_2",
            84,
        ),
        (
            "ISchemaSystem",
            "FindTypeScopeForModule",
            "SchemaSystem_001",
            "RegisterModuleAndBuiltins",
            82,
        ),
        // INetworkClientService (blegacyatt: GetNetworkGameClient=23, FullUpdate=28, IsConnected=12)
        (
            "INetworkClientService",
            "GetNetworkGameClient",
            "NetworkClientService_001",
            "method_23",
            90,
        ),
        // CNetworkGameClient (blegacyatt: IsConnected=12, FullUpdate=28)
        (
            "CNetworkGameClient",
            "IsConnected",
            "NetworkClientService_001",
            "method_12",
            86,
        ),
        // IMaterialSystem (blegacyatt slots: FindOrCreateFromResource=14, CreateMaterial=29, SetCreateDataByMaterial=37)
        (
            "IMaterialSystem",
            "CreateMaterial",
            "VMaterialSystem2_001",
            "material_create",
            96,
        ),
        (
            "IMaterialSystem",
            "FindOrCreateFromResource",
            "VMaterialSystem2_001",
            "method_14",
            84,
        ),
        (
            "IMaterialSystem",
            "SetCreateDataByMaterial",
            "VMaterialSystem2_001",
            "method_37",
            84,
        ),
        (
            "IMaterialSystem",
            "FrameUpdate",
            "VMaterialSystem2_001",
            "FrameUpdate",
            96,
        ),
        // IResourceSystem (blegacyatt slot: QueryInterface=2)
        (
            "IResourceSystem",
            "QueryInterface",
            "ResourceSystem013",
            "method_2",
            84,
        ),
        // ILocalize (blegacyatt slot: find_safe=18)
        ("ILocalize", "FindSafe", "Localize_001", "method_18", 84),
        // IPrediction
        (
            "IPrediction",
            "Update",
            "Source2ClientPrediction001",
            "Update",
            96,
        ),
        // IInputSystem
        (
            "IInputSystem",
            "AttachToWindow",
            "InputSystemVersion001",
            "AttachToWindow",
            98,
        ),
        // INetworkStringTableContainer
        (
            "INetworkStringTableContainer",
            "CreateStringTable",
            "Source2EngineToClientStringTable001",
            "CreateStringTable",
            98,
        ),
        // ISource2Client (blegacyatt slot: GetDebugOverlay=163)
        (
            "ISource2Client",
            "GetDebugOverlay",
            "Source2Client002",
            "method_163",
            82,
        ),
    ];
    rules
        .iter()
        .find(|(li, lm, ri, rm, _)| {
            left_if == normalize(li)
                && source1_method == normalize(lm)
                && right_if == normalize(ri)
                && source2_method == normalize(rm)
        })
        .map(|(_, _, _, _, score)| *score)
}

fn normalize_offset_name(name: &str) -> String {
    let mut raw = name.to_string();
    if let Some(index) = raw.find("_m_") {
        raw = raw[index + 1..].to_string();
    }
    while raw.ends_with(|c: char| c == '_' || c.is_ascii_digit()) {
        raw.pop();
    }
    normalize(&raw)
}

/// Explicit Source1 → Source2 subsystem contracts backed by symbols in the
/// current dump. Scores remain below 100 so they render as advisory mappings.
fn known_equivalent(category: &str, left: &str, right: &str) -> Option<u8> {
    let aliases: &[(&str, &str, u8)] = match category {
        "interfaces" => &[
            ("client", "source2client002", 95),
            ("engine", "source2engine to client001", 95),
            ("prediction", "source2client prediction001", 95),
            ("cvar", "vengine cvar007", 95),
            ("model info", "game model info001", 92),
            ("material system", "vmaterial system2 001", 92),
            (
                "string tables",
                "source2engine to client string table001",
                92,
            ),
            ("input", "input system version001", 82),
            ("surface props", "vphysics2 interface 001", 80),
            ("view render", "render service 001", 80),
            ("model render", "world renderer mgr001", 78),
            ("studio render", "rendering pipelines 001", 78),
            ("panel", "panorama uiclient001", 78),
            ("globals", "global vars", 98),
            ("entity list", "entity list", 98),
            ("game rules proxy", "game rules", 96),
            ("glow object manager", "glow manager", 96),
            ("client state", "network client service 001", 90),
            ("render view", "view render", 92),
            ("client leaf system", "scene system 002", 78),
            ("effects", "particle system mgr003", 84),
            ("hardware config", "render device mgr001", 82),
            ("hud", "p hud panel", 96),
            ("mdl cache", "resource system013", 82),
            ("player resource", "game resource service client v001", 90),
        ],
        "patterns" => &[
            ("set abs origin", "set abs origin pawn", 95),
            ("physics run think", "physics run think pawn", 92),
            ("find element", "find hud element", 92),
            (
                "invalidate physics recursive",
                "perform batched invalidate physics recursive",
                92,
            ),
            ("get econ item view", "c econ item view get static data", 82),
            ("set merged mdl", "set player model", 78),
            (
                "allocate and merge bones",
                "calculate world space bones",
                78,
            ),
            ("ui engine compile", "cpanorama uiengine run script", 76),
            (
                "ui engine run compiled script",
                "cpanorama uiengine run script",
                82,
            ),
            ("lookup sequence", "should update sequences", 65),
            ("clear hud weapon icon", "clear hudweapon icon", 98),
            ("disable post processing", "update post processing", 95),
            ("post process params", "post process query", 86),
            (
                "ret to post network data received",
                "post network data received",
                98,
            ),
            ("ret to trace ray", "trace ray", 96),
            ("ret to draw crosshair", "draw crosshair", 94),
            ("ret to scope arc", "draw scope overlay", 90),
            ("ret to scope lens", "draw scope overlay", 90),
            ("econ item system", "get econ item system", 96),
            ("ret to enable inventory", "unlock inventory", 88),
            ("clear deathnotices", "hud death notice clear", 94),
            ("deathnotice check", "hud death notice clear", 82),
            (
                "get player viewmodel arm config for player model",
                "get player model",
                82,
            ),
            (
                "trace to studio csgo hitgroups priority",
                "trace handle bullet pen",
                84,
            ),
            (
                "ret hitbox to world transforms",
                "get transforms for hitbox list",
                90,
            ),
            ("get sequence flags", "should update sequences", 72),
            ("equip glove", "glove apply per tick", 86),
            ("ret to add viewmodel stattrak", "add stattrak entity", 84),
            ("load named sky", "update skybox", 92),
            (
                "ret hitbox to world transforms",
                "get transforms for hitbox list",
                96,
            ),
            (
                "get player viewmodel arm config for player model",
                "get player model",
                88,
            ),
            ("ret to add viewmodel stattrak", "add stattrak entity", 90),
            (
                "trace to studio csgo hitgroups priority",
                "trace handle bullet pen",
                92,
            ),
            ("ret to setup velocity", "get player interp", 72),
            ("client side addons mask", "set player model", 68),
        ],
        _ => &[],
    };
    aliases
        .iter()
        .find(|(from, to, _)| left == *from && right == *to)
        .map(|(_, _, score)| *score)
}

/// Source1-only hooks/globals for which a fuzzy spelling match is actively
/// misleading. They stay missing until a behavioral Source2 equivalent is
/// verified in Hex-Rays.
fn requires_verified_pattern_mapping(normalized: &str) -> bool {
    matches!(
        normalized,
        "smoke count"
            | "tls slots"
            | "free thread id"
            | "allocate thread id"
            | "set clantag"
            | "reveal ranks"
            | "modifier table"
            | "modifier table find"
            | "modifier table add string"
            | "interp clamp"
            | "animstate update setabsagles"
            | "ret to console print"
            | "ret to draw notify"
            | "ret to add notify"
            | "ret is box visible"
            | "ret to cam think"
            | "msg voicedata constructor"
            | "get checksum"
            | "cs player pred map"
            | "update layer order preset"
            | "is ready"
    )
}

fn normalized_similarity(left: &str, right: &str) -> f64 {
    let max_len = left.chars().count().max(right.chars().count());
    if max_len == 0 {
        return 0.0;
    }
    1.0 - levenshtein(left, right) as f64 / max_len as f64
}

fn token_similarity(left: &str, right: &str) -> f64 {
    let left: BTreeSet<_> = left.split_whitespace().collect();
    let right: BTreeSet<_> = right.split_whitespace().collect();
    let union = left.union(&right).count();
    if union == 0 {
        0.0
    } else {
        left.intersection(&right).count() as f64 / union as f64
    }
}

fn levenshtein(left: &str, right: &str) -> usize {
    let right: Vec<char> = right.chars().collect();
    let mut previous: Vec<usize> = (0..=right.len()).collect();
    for (i, lc) in left.chars().enumerate() {
        let mut current = vec![i + 1];
        for (j, rc) in right.iter().enumerate() {
            current.push(
                (previous[j + 1] + 1)
                    .min(current[j] + 1)
                    .min(previous[j] + usize::from(lc != *rc)),
            );
        }
        previous = current;
    }
    previous[right.len()]
}

#[cfg(test)]
mod tests {
    use super::*;

    fn record(name: &str) -> Record {
        Record {
            name: name.into(),
            normalized: normalize(name),
            value: String::new(),
            module: String::new(),
            context: String::new(),
            source: String::new(),
            line: 0,
            raw: String::new(),
            rva: None,
            va: None,
            aliases: Vec::new(),
        }
    }

    /// Test-side helper: same fields as push_addr_record, as a Record.
    fn addr_record(name: &str, module: &str, rva: Option<u64>, va: Option<u64>) -> Record {
        Record {
            name: name.into(),
            normalized: normalize(name),
            value: rva.map(|rva| rva.to_string()).unwrap_or_default(),
            module: module.into(),
            context: String::new(),
            source: String::new(),
            line: 0,
            raw: String::new(),
            rva,
            va,
            aliases: Vec::new(),
        }
    }

    #[test]
    fn normalizes_engine_naming_styles() {
        assert_eq!(normalize("sig_view_matrix"), "view matrix");
        assert_eq!(normalize("dwViewMatrix"), "view matrix");
    }

    #[test]
    fn rva_is_the_comparison_unit_not_va() {
        // Same module, equal RVA but different absolute VAs: the VA gap is a
        // relocation artefact, not a mismatch.
        let left = addr_record("CreateMove", "client.dll", Some(0xB64CA0), Some(0x7FFC_8A0D_0000 + 0xB64CA0));
        let right = addr_record("CreateMove", "client.dll", Some(0xB64CA0), Some(0x7FFD_7DDC_0000 + 0xB64CA0));
        assert_eq!(similarity("patterns", &left, &right), 99);
        // Same name + same RVA in a *different* module is a different symbol.
        let other = addr_record("CreateMove", "engine2.dll", Some(0xB64CA0), None);
        assert_eq!(similarity("patterns", &left, &other), 0);
    }

    #[test]
    fn duplicate_csgo_rows_merge_before_matching() {
        let mut snapshot = empty_snapshot();
        push_record(
            &mut snapshot,
            "patterns",
            "sig_allocate_and_merge_bones",
            "0xb21b578e0aaea1fb",
            "",
            "",
            "misc\\offsets.h",
            1,
            "constexpr uint64_t sig_allocate_and_merge_bones = 0xb21b578e0aaea1fb;",
        );
        push_record(
            &mut snapshot,
            "patterns",
            "sig_allocate_and_merge_bones",
            "allocate_and_merge_bones",
            "",
            "MFUNC",
            "sdk\\entity_classes.h",
            2,
            "MFUNC( allocate_and_merge_bones(), void(*)(), make_offset( \"client.dll\", sig_allocate_and_merge_bones ) )",
        );
        push_record(
            &mut snapshot,
            "offsets",
            "CBasePlayer_m_vecViewOffset_0_",
            "0x1",
            "",
            "",
            "misc\\offsets.h",
            3,
            "constexpr uint64_t CBasePlayer_m_vecViewOffset_0_ = 0x1;",
        );
        push_record(
            &mut snapshot,
            "offsets",
            "CBasePlayer_m_vecViewOffset_2_",
            "0x1",
            "",
            "",
            "misc\\offsets.h",
            4,
            "constexpr uint64_t CBasePlayer_m_vecViewOffset_2_ = 0x1;",
        );
        merge_duplicate_records(&mut snapshot);
        assert_eq!(snapshot["patterns"].len(), 1);
        // The bound row wins: it names the function the signature resolves to,
        // which is the only part of an obfuscated Source1 signature that means
        // anything. The opaque hash is dropped rather than kept as an alias.
        assert_eq!(snapshot["patterns"][0].context, "MFUNC");
        assert_eq!(snapshot["patterns"][0].value, "allocate_and_merge_bones");
        assert!(snapshot["patterns"][0].aliases.is_empty());
        assert_eq!(snapshot["offsets"].len(), 1);
    }

    #[test]
    fn exact_and_similar_matches_are_distinct() {
        let report = compare(
            "patterns",
            &[record("sig_view_matrix"), record("animstate_reset")],
            &[record("dwViewMatrix"), record("AnimGraphReset")],
        );
        assert_eq!(report.exact, 1);
        assert_eq!(report.similar, 1);
        assert_eq!(report.rows[0].candidates.len(), 1);
    }

    #[test]
    fn macro_parser_reads_vfunc_name_and_index() {
        assert_eq!(
            parse_macro_call("VFUNC( 483, get_inaccuracy(), float(*)() )", "VFUNC"),
            Some(("483".into(), "get_inaccuracy".into()))
        );
    }

    #[test]
    fn parses_mfunc_signature_and_button_definitions() {
        assert_eq!(
            parse_mfunc(
                "MFUNC( reset(), void(*)(), make_offset( \"client.dll\", sig_animstate_reset ) )"
            ),
            Some(("sig_animstate_reset".into(), "reset".into()))
        );
        assert_eq!(
            parse_button_define("#define IN_ATTACK (1 << 0)"),
            Some(("attack".into(), "(1 << 0)".into()))
        );
    }

    #[test]
    fn missing_cs2_files_are_isolated() {
        let root = std::env::temp_dir().join(format!("cs2-comparison-{}", std::process::id()));
        let _ = fs::remove_dir_all(&root);
        fs::create_dir_all(root.join("offsets")).unwrap();
        fs::write(
            root.join("offsets/offsets.json"),
            r#"{"client.dll":{"dwViewMatrix":"0x10"}}"#,
        )
        .unwrap();
        let mut errors = Vec::new();
        let snapshot = extract_cs2(&root, &mut errors);
        assert_eq!(snapshot["offsets"].len(), 1);
        assert!(!errors.is_empty());
        fs::remove_dir_all(root).unwrap();
    }

    // Full-refresh integration test: runs the real pipeline (CSGO crawl +
    // release dump read + RVA/VA invariant check). Too slow for the default
    // suite — run explicitly with:
    //   cargo test --release -- --ignored refresh_regenerates_comparison
    #[test]
    #[ignore]
    fn refresh_regenerates_comparison() {
        let project_root =
            Path::new(r"D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets");
        // The release dump, never a stale `include/` beside the crate root:
        // comparing against an old dump is what made the RVAs wrong.
        let include = project_root.join("target/release/include");
        if !include.join("manifest.json").is_file() {
            eprintln!("skipping: target/release/include/manifest.json missing");
            return;
        }
        let path = refresh(project_root, &include).expect("refresh");
        eprintln!("comparison written: {}", path.display());
        let raw = fs::read_to_string(&path).unwrap();
        let report: Report = serde_json::from_str(&raw).unwrap();
        eprintln!(
            "vtables={} patterns={} features={} errors={:?}",
            report.categories["vtables"].csgo_count,
            report.categories["patterns"].csgo_count,
            report.features.len(),
            report.errors
        );
        assert!(report.categories["vtables"].csgo_count > 1000);

        // Every compared address must be an RVA, never the dumped VA: a VA is
        // build-specific and can never match anything.
        let dump = fs::read_to_string(include.join("patterns/patterns.json")).unwrap();
        let dump: Value = serde_json::from_str(&dump).unwrap();
        let mut bases: BTreeMap<String, u64> = BTreeMap::new();
        for item in dump["patterns"].as_array().into_iter().flatten() {
            let (module, rva, va) = (
                item["module"].as_str().unwrap_or(""),
                item["rva"].as_u64().unwrap_or(0),
                item["va"].as_u64().unwrap_or(0),
            );
            if module.is_empty() || rva == 0 || va <= rva {
                continue;
            }
            let base = va - rva;
            if let Some(previous) = bases.insert(module.to_string(), base) {
                assert_eq!(previous, base, "{module} has two image bases");
            }
        }
        assert!(!bases.is_empty(), "no image bases recovered from the dump");
        for candidate in report.categories["patterns"]
            .rows
            .iter()
            .flat_map(|row| row.candidates.iter())
        {
            let rva = candidate.rva.expect("pattern candidate without an RVA");
            assert!(
                rva < 0x1_0000_0000,
                "{} carries a VA where an RVA is required: {rva:#x}",
                candidate.name
            );
            let base = bases
                .get(&candidate.module)
                .copied()
                .unwrap_or_else(|| panic!("no image base for {}", candidate.module));
            assert_eq!(candidate.va, Some(base + rva), "{} va/rva disagree", candidate.name);
        }
    }

    #[test]
    fn extracts_fatality_features() {
        let root = Path::new(
            r"D:\projetos\abandonados\cheats\CHEATS\RAGE\sources\CSGO\fatality-source-fixed",
        );
        if !root.is_dir() {
            eprintln!("skipping: fatality tree not present");
            return;
        }
        let features = extract_features(root);
        assert!(!features.is_empty(), "no features extracted");
        let aimbot = features
            .iter()
            .find(|f| f.name == "aimbot")
            .expect("aimbot feature");
        assert!(aimbot.group == "features");
        assert!(features.iter().any(|f| f.group == "hooks"));
        let named = features
            .iter()
            .filter(|f| f.signatures.len() > 0 || f.interfaces.len() > 0)
            .count();
        eprintln!(
            "fatality: {} features total; {} with sigs/interfaces; aimbot ifaces={:?}",
            features.len(),
            named,
            aimbot.interfaces
        );

        let snapshot = extract_csgo(root).expect("csgo extract");
        let vtabs = snapshot.get("vtables").map(Vec::len).unwrap_or(0);
        let mut engine_ctxs = 0usize;
        for r in snapshot.get("vtables").into_iter().flatten() {
            if r.context == "IEngineClient" {
                engine_ctxs += 1;
            }
        }
        eprintln!("fatality vtables total: {vtabs}; IEngineClient virtuals: {engine_ctxs}");
        assert!(vtabs > 117, "vtables not expanded (only {vtabs})");
        assert!(
            engine_ctxs > 100,
            "IEngineClient virtuals not captured ({engine_ctxs})"
        );
    }
}
