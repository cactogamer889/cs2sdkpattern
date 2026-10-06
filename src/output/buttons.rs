use std::collections::BTreeMap;

use serde_json::{Value, json};

use super::ButtonMap;

use crate::patterns::PatternHit;
use crate::patterns::database::CS2_PATTERNS;

/// State accessor for every KeyButton with a live state field: the linked-list
/// walker that reads node->state (+0x30) while chasing node->next (+0x88).
const STATE_ACCESSOR: &str = "button_list_walker";

/// Accessor for stateless input-event names: the V_stricmp_fast validation
/// loop's reference to the 24-qword name-pointer table. A stateless name has
/// no +0x88 chain and no state field, so it is addressed as (table, index).
const NAME_TABLE_ACCESSOR: &str = "input_event_name_table";

fn accessor(name: &str, hits: &[PatternHit]) -> Option<(String, &'static str, Option<u64>)> {
    let pat = CS2_PATTERNS.iter().find(|p| p.name == name)?;
    let hit = hits.iter().find(|h| h.name == name && h.found)?;
    Some((pat.needle.to_string(), hit.resolve, hit.va))
}

pub fn render_hpp(buttons: &ButtonMap, bind_names: &[String]) -> String {
    let mut s = String::from(
        "#pragma once\n\n#include <cstddef>\n#include <cstdint>\n\nnamespace button {\n",
    );
    for (name, value) in buttons {
        s.push_str(&format!(
            "    constexpr std::ptrdiff_t {} = {:#X};\n",
            name, value
        ));
    }
    // Stateless input-event names live only in the name table — no state
    // dword, so there is no offset to define. Listed for completeness.
    for name in bind_names {
        if !buttons.contains_key(name) {
            s.push_str(&format!("    // {} — stateless input event\n", name));
        }
    }
    s.push_str("}\n");
    s
}

/// ONE canonical button list: the union of the input-event name table and the
/// KeyButton linked list, every name exactly once. `client.dll` maps each name
/// to its record: `rva` (state dword offset, null when stateless), the
/// accessor's IDA byte pattern + resolve kind + resolved VA (`target_va`), and
/// the name-table `index` (null for a KeyButton with no input-event entry,
/// e.g. lookatweapon/showscores).
pub fn render_json(buttons: &ButtonMap, bind_names: &[String], hits: &[PatternHit]) -> String {
    let state = accessor(STATE_ACCESSOR, hits);
    let table = accessor(NAME_TABLE_ACCESSOR, hits);

    let mut rows: BTreeMap<String, Value> = BTreeMap::new();
    let mut order: Vec<&String> = bind_names.iter().collect();
    for name in buttons.keys() {
        if !order.contains(&name) {
            order.push(name);
        }
    }

    for name in order {
        let (sig, rva, index) = match buttons.get(name) {
            Some(rva) => (&state, Some(*rva), bind_names.iter().position(|n| n == name)),
            None => (&table, None, bind_names.iter().position(|n| n == name)),
        };
        let mut row = json!({
            "rva": rva,
            "accessor": if rva.is_some() { STATE_ACCESSOR } else { NAME_TABLE_ACCESSOR },
            "index": index,
        });
        if let Some((needle, resolve, target)) = sig {
            row["pattern"] = json!(needle);
            row["resolve"] = json!(resolve);
            row["target_va"] = json!(target);
        }
        rows.insert(name.clone(), row);
    }

    // BTreeMap keeps the row order deterministic (name-sorted) regardless of
    // the insertion order the walker produced.
    let content = serde_json::Map::from_iter([(
        "client.dll".to_string(),
        Value::Object(rows.into_iter().collect()),
    )]);
    serde_json::to_string_pretty(&content).unwrap_or_else(|_| "{}".into())
}
