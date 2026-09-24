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
                            // Slots whose schema name misleads users (input
                            // stack: CreateMovePre / ConstructInput) — emit
                            // plain vfunc_N instead of the custom name.
                            let mut name = m.name.clone();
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
