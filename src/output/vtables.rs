//! `vtables.json` emitter.
//!
//! Straight `serde_json` dump of [`crate::analysis::VTableMap`] after the
//! Pattern name-recovery pass — `module -> interface -> { vtable_rva,
//! vtable_module, rtti_class, methods: [{ index, module, rva, name }] }`.
//! This is the machine-readable counterpart to `interfaces.hpp`; the web
//! site's Vtables tab reads this file directly.

use anyhow::Result;
use serde_json::json;

use crate::analysis::VTableMap;

pub fn render_json(map: &VTableMap) -> Result<String> {
    let modules: serde_json::Map<String, serde_json::Value> = map
        .iter()
        .map(|(module, ifaces)| {
            let ifaces_json: serde_json::Map<String, serde_json::Value> = ifaces
                .iter()
                .map(|(iface_name, info)| {
                    let methods: Vec<serde_json::Value> = info
                        .methods
                        .iter()
                        .enumerate()
                        .map(|(index, m)| {
                            let mut name = m.name.clone();
                            // Registered slot with no evidence-derived name:
                            // fall back to the table's own RTTI class plus the
                            // slot index — the same structural label rtti_scan
                            // writes for swept tables, never a method name.
                            // Anything but a plain identifier class stays null.
                            if name.is_none() && !info.synthetic {
                                if let Some(cls) = info.rtti_class.as_deref() {
                                    if clean_class(cls) {
                                        name = Some(format!("{}::vfunc_{}", cls, index));
                                    }
                                }
                            }
                            // Slots whose schema name misleads users (input
                            // stack: CreateMovePre / ConstructInput) — emit
                            // plain vfunc_N instead of the custom name.
                            if let Some(n) = &name {
                                let bare = n.rsplit("::").next().unwrap_or(n);
                                if bare == "CreateMovePre" || bare == "ConstructInput" {
                                    name = Some(format!(
                                        "{}::vfunc_{}",
                                        info.rtti_class.as_deref().unwrap_or(iface_name),
                                        index
                                    ));
                                }
                            }
                            // `module` is omitted when it equals the map key —
                            // with the RTTI sweep (~400k slots) repeating the
                            // parent key per method adds ~9MB of pure noise.
                            if m.module == *module {
                                json!({
                                    "index": index,
                                    "rva": m.rva,
                                    "name": name,
                                })
                            } else {
                                json!({
                                    "index": index,
                                    "module": m.module,
                                    "rva": m.rva,
                                    "name": name,
                                })
                            }
                        })
                        .collect();
                    (
                        iface_name.clone(),
                        json!({
                            "vtable_rva": info.vtable_rva,
                            "vtable_module": info.vtable_module,
                            "rtti_class": info.rtti_class,
                            // true = RTTI-swept class table (not a registered
                            // interface); the site splits Interfaces vs VTables on it.
                            "synthetic": info.synthetic,
                            "methods": methods,
                        }),
                    )
                })
                .collect();
            (module.clone(), serde_json::Value::Object(ifaces_json))
        })
        .collect();

    let root = json!({
        "note": "Primary vtable only (*(void**)instance). Classes reached via secondary vtables (multiple inheritance) are not walked and may be incomplete.",
        "modules": serde_json::Value::Object(modules),
    });

    // Compact (not pretty): the RTTI sweep emits ~13k tables / ~400k
    // methods and pretty-printing quadruples an already-large payload.
    Ok(serde_json::to_string(&root)?)
}

/// Structural `Class::vfunc_N` labels are only emitted for a plain
/// identifier RTTI class (optionally `ns::`-qualified, ≤80 chars).
/// Template/mangled classes keep `null` — nothing is guessed.
fn clean_class(cls: &str) -> bool {
    let b = cls.as_bytes();
    if b.is_empty() || b.len() > 80 {
        return false;
    }
    if !(b[0].is_ascii_alphabetic() || b[0] == b'_') {
        return false;
    }
    b[1..]
        .iter()
        .all(|&c| c.is_ascii_alphanumeric() || c == b'_' || c == b':')
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::analysis::{VTableInfo, VTableMap, VTableMethod};

    fn table(rtti: Option<&str>, synth: bool, names: Vec<Option<&str>>) -> VTableInfo {
        VTableInfo {
            vtable_rva: 0x1000,
            vtable_module: "client.dll".into(),
            rtti_class: rtti.map(str::to_string),
            methods: names
                .into_iter()
                .enumerate()
                .map(|(i, n)| VTableMethod {
                    module: "client.dll".into(),
                    rva: 0x2000 + i as u64 * 0x10,
                    name: n.map(str::to_string),
                })
                .collect(),
            synthetic: synth,
        }
    }

    #[test]
    fn null_registered_slot_falls_back_to_rtti_class_prefix() {
        let mut map = VTableMap::new();
        map.entry("client.dll".into()).or_default().insert(
            "Source2Client002".into(),
            table(Some("CSource2Client"), false, vec![None, Some("Shutdown")]),
        );
        let v: serde_json::Value = serde_json::from_str(&render_json(&map).unwrap()).unwrap();
        let ms = &v["modules"]["client.dll"]["Source2Client002"]["methods"];
        assert_eq!(ms[0]["name"], "CSource2Client::vfunc_0");
        assert_eq!(ms[1]["name"], "Shutdown"); // never touched
    }

    #[test]
    fn null_stays_null_without_a_clean_class() {
        let mut map = VTableMap::new();
        map.entry("client.dll".into())
            .or_default()
            .insert("NoClass".into(), table(None, false, vec![None]));
        map.entry("client.dll".into()).or_default().insert(
            "TmplClass".into(),
            table(Some(".?AU?$Foo@VBar@@"), false, vec![None]),
        );
        map.entry("client.dll".into())
            .or_default()
            .insert("Synth".into(), table(Some("CSwept"), true, vec![None]));
        let v: serde_json::Value = serde_json::from_str(&render_json(&map).unwrap()).unwrap();
        assert!(v["modules"]["client.dll"]["NoClass"]["methods"][0]["name"].is_null());
        assert!(v["modules"]["client.dll"]["TmplClass"]["methods"][0]["name"].is_null());
        assert!(v["modules"]["client.dll"]["Synth"]["methods"][0]["name"].is_null());
    }
}
