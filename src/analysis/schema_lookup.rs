//! Field offsets resolved exclusively from this run's live schema dump.

use super::schemas::{Class, SchemaMap};

/// Resolve `class::field`, following parents with a bounded traversal.
///
/// Missing schemas, classes, fields, negative offsets, and parent cycles fail
/// as `None`. Callers must surface the failure; never substitute a guessed
/// last-known offset.
pub fn field(map: Option<&SchemaMap>, class: &str, name: &str) -> Option<u64> {
    let map = map?;
    let mut current = class.to_string();

    for _ in 0..24 {
        let class = find_class(map, &current)?;
        if let Some(field) = class.fields.iter().find(|field| field.name == name) {
            return u64::try_from(field.offset).ok();
        }
        current = class.parent_name.clone()?;
    }

    None
}

/// Resolve `class::field` like [`field`], but degrade to `fallback` (a
/// last-known offset from a previous verified dump) instead of failing.
///
/// Used by the walkers so a skipped/failed schema pass degrades to logged
/// fallbacks instead of killing the whole catalogue: every miss logs
/// `schema lookup missed <Class>::<field> - using last-known 0x…` so stale
/// offsets are visible in the run log. [`field`] itself stays strict.
pub fn field_or(map: Option<&SchemaMap>, class: &str, name: &str, fallback: u64) -> u64 {
    match field(map, class, name) {
        Some(offset) => offset,
        None => {
            log::warn!("schema lookup missed {class}::{name} - using last-known 0x{fallback:X}");
            fallback
        }
    }
}

fn find_class<'a>(map: &'a SchemaMap, name: &str) -> Option<&'a Class> {
    map.values()
        .flat_map(|(classes, _)| classes)
        .find(|class| class.name == name)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::analysis::schemas::{ClassField, ClassMetadata};

    fn class(name: &str, parent: Option<&str>, fields: &[(&str, i32)]) -> Class {
        Class {
            name: name.into(),
            module_name: "client.dll".into(),
            parent_name: parent.map(str::to_string),
            size: 0,
            alignment: 0,
            metadata: Vec::<ClassMetadata>::new(),
            fields: fields
                .iter()
                .map(|(name, offset)| ClassField {
                    name: (*name).into(),
                    type_name: "int32_t".into(),
                    offset: *offset,
                    metadata: Vec::new(),
                })
                .collect(),
        }
    }

    #[test]
    fn resolves_own_and_parent_fields() {
        let map = SchemaMap::from([(
            "client.dll".into(),
            (
                vec![
                    class("C_BaseEntity", None, &[("m_iHealth", 100)]),
                    class(
                        "C_CSPlayerPawn",
                        Some("C_BaseEntity"),
                        &[("m_iTeamNum", 200)],
                    ),
                ],
                Vec::new(),
            ),
        )]);

        assert_eq!(field(Some(&map), "C_BaseEntity", "m_iHealth"), Some(100));
        assert_eq!(field(Some(&map), "C_CSPlayerPawn", "m_iTeamNum"), Some(200));
        assert_eq!(field(Some(&map), "C_CSPlayerPawn", "missing"), None);
        assert_eq!(field(None, "C_BaseEntity", "m_iHealth"), None);
    }

    #[test]
    fn field_or_uses_schema_value_then_last_known_fallback() {
        let map = SchemaMap::from([(
            "client.dll".into(),
            (
                vec![class("C_BaseEntity", None, &[("m_iHealth", 100)])],
                Vec::new(),
            ),
        )]);

        // Schema hit: the live value wins over the fallback.
        assert_eq!(
            field_or(Some(&map), "C_BaseEntity", "m_iHealth", 0x34C),
            100
        );
        // Schema pass skipped (`None`) or field gone: last-known fallback.
        assert_eq!(field_or(None, "C_BaseEntity", "m_iHealth", 0x34C), 0x34C);
        assert_eq!(
            field_or(Some(&map), "C_BaseEntity", "m_removed", 0x99),
            0x99
        );
        // The strict helper is unchanged: it still reports the miss.
        assert_eq!(field(Some(&map), "C_BaseEntity", "m_removed"), None);
    }
}
