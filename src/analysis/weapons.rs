use std::collections::BTreeMap;

use anyhow::{Result, bail};
use log::warn;
use memflow::prelude::v1::*;
use serde::Serialize;

use crate::analysis::{SchemaMap, schema_lookup};

const CHUNK_ARRAY_BASE: u64 = 0x10;
const CHUNK_PTR_STRIDE: u64 = 0x8;
const CHUNK_ENTRY_STRIDE: u64 = 0x70;
const SLOT_INDEX_MASK: u32 = 0x1FF;
const HANDLE_INDEX_MASK: u32 = 0x7FFF;
const IDENTITY_DESIGNER_NAME: u64 = 0x20;
const MAX_ENTITY_INDEX: u32 = 8192;

/// Last-known candidates for the `CCSWeaponBaseVData*` pointer on the weapon
/// entity — **fallback list only**. The primary location is schema-derived
/// (`C_BaseEntity::m_nSubclassID + 8`, tried first by [`vdata_ptr_offsets`]);
/// these hardcoded offsets are consulted only when the schema-derived pointer
/// fails the deref sanity gate, so layout drift picks whichever offset reads
/// sane — never garbage.
const VDATA_PTR_CANDIDATES: &[u64] = &[0x340, 0x348, 0x388, 0x390, 0x338, 0x350, 0x358];

const VDATA_CLASS: &str = "CCSWeaponBaseVData";
const BASE_VDATA_CLASS: &str = "CBasePlayerWeaponVData";
const VDATA_SCHEMA_MODULE: &str = "client.dll";
/// `(field, last-known offset)` — LAST-KNOWN (build 14184) defaults handed to
/// `schema_lookup::field_or`, so a skipped/failed schema pass degrades to
/// logged fallbacks instead of failing the whole walk.
const VDATA_FIELDS: &[(&str, u64)] = &[
    ("m_szName", 0x720),
    ("m_WeaponType", 0x520),
    ("m_nPrice", 0x70C),
    ("m_nNumBullets", 0x730),
    ("m_flCycleTime", 0x738),
    ("m_flMaxSpeed", 0x748),
    ("m_flSpread", 0x750),
    ("m_flInaccuracyCrouch", 0x758),
    ("m_flInaccuracyStand", 0x760),
    ("m_flInaccuracyLand", 0x770),
    ("m_flInaccuracyMove", 0x788),
    ("m_flRecoilMagnitude", 0x7A0),
    ("m_nDamage", 0x820),
    ("m_flHeadshotMultiplier", 0x824),
    ("m_flArmorRatio", 0x828),
    ("m_flPenetration", 0x82C),
    ("m_flRange", 0x830),
    ("m_flRangeModifier", 0x834),
];
/// LAST-KNOWN (14184) base-weapon fields, same `field_or` contract.
const BASE_VDATA_FIELDS: &[(&str, u64)] = &[
    ("m_iWeight", 0x4C8),
    ("m_iMaxClip1", 0x4D0),
    ("m_iMaxClip2", 0x4D4),
    ("m_iDefaultClip1", 0x4D8),
    ("m_iDefaultClip2", 0x4DC),
];
/// LAST-KNOWN (14184) `C_BaseEntity::m_nSubclassID` — the schema-derived
/// `CCSWeaponBaseVData*` lives at this offset + 8 (see [`vdata_ptr_offsets`]).
const SUBCLASS_ID_FALLBACK: u64 = 0x380;

#[derive(Debug, Serialize)]
pub struct Weapon {
    pub name: String,
    pub weapon_type: i32,
    pub damage: i32,
    pub headshot_multiplier: f32,
    pub armor_ratio: f32,
    pub penetration: f32,
    pub range: f32,
    pub range_modifier: f32,
    pub cycle_time: f32,
    pub price: i32,
    pub num_bullets: i32,
    pub max_speed: f32,
    pub spread: f32,
    pub weight: i32,
    pub max_clip1: i32,
    pub max_clip2: i32,
    pub default_clip1: i32,
    pub default_clip2: i32,
    pub inaccuracy_crouch: f32,
    pub inaccuracy_stand: f32,
    pub inaccuracy_land: f32,
    pub inaccuracy_move: f32,
    pub recoil_magnitude: f32,
    pub address: u64,
    pub vdata_ptr_offset: u64,
}

#[derive(Clone, Copy)]
enum VDataNameStorage {
    Pointer,
    Symbol,
}

struct FieldOffsets {
    values: BTreeMap<&'static str, u64>,
    /// Ordered pointer locations probed on each weapon entity: schema-derived
    /// `C_BaseEntity::m_nSubclassID + 8` first, then the last-known candidates.
    vdata_ptr_offsets: Vec<u64>,
    name_storage: VDataNameStorage,
}

pub fn walk<P: Process + MemoryView>(
    process: &mut P,
    entity_system_global_va: u64,
    update_subclass_va: Option<u64>,
    schemas: &SchemaMap,
) -> Result<Vec<Weapon>> {
    let field_off = build_field_offsets(schemas)?;

    let mut by_name: BTreeMap<String, Weapon> = BTreeMap::new();

    // Primary: the subclass registry — CEntitySubclassGameSystem parses EVERY
    // weapon KV3 at DLL init into one global map, so all weapon scripts exist
    // here whether or not a weapon entity is spawned in this session. This is
    // what full coverage (all weapons, not just 4-12 in-world) rides on.
    if let Some(va) = update_subclass_va {
        for weapon in walk_registry(process, va, &field_off) {
            by_name.entry(weapon.name.clone()).or_insert(weapon);
        }
    }

    let list = rd_u64(process, entity_system_global_va);
    if list == 0 {
        if by_name.is_empty() {
            bail!("entity system global is null");
        }
        return Ok(by_name.into_values().collect());
    }

    let mut rejected = 0usize;
    for idx in 0..MAX_ENTITY_INDEX {
        let i = idx & HANDLE_INDEX_MASK;
        let chunk = rd_u64(
            process,
            list + CHUNK_ARRAY_BASE + CHUNK_PTR_STRIDE * (i >> 9) as u64,
        );
        if chunk == 0 {
            continue;
        }
        let ident = chunk + CHUNK_ENTRY_STRIDE * (i & SLOT_INDEX_MASK) as u64;
        let inst = rd_u64(process, ident);
        if inst == 0 {
            continue;
        }
        let name_ptr = rd_u64(process, ident + IDENTITY_DESIGNER_NAME);
        let designer_name = rd_cstr(process, name_ptr);

        match read_weapon(process, &designer_name, inst, &field_off) {
            Some(weapon) => {
                by_name.entry(weapon.name.clone()).or_insert(weapon);
            }
            None if designer_name.starts_with("weapon_") => rejected += 1,
            None => {}
        }
    }

    if rejected > 0 {
        warn!("weapons: omitted {rejected} weapon entities without a live-schema-validated VData");
    }
    Ok(by_name.into_values().collect())
}

fn build_field_offsets(schemas: &SchemaMap) -> Result<FieldOffsets> {
    // Schema first: every offset resolved through `schema_lookup::field_or`,
    // which logs "schema lookup missed <Class>::<field> - using last-known
    // 0x…" and returns the LAST-KNOWN (14184) constant when the schema pass
    // was skipped/failed — the walk degrades instead of dying.
    let mut offsets = BTreeMap::new();
    for (class_name, fields) in [
        (VDATA_CLASS, VDATA_FIELDS),
        (BASE_VDATA_CLASS, BASE_VDATA_FIELDS),
    ] {
        for (name, fallback) in fields {
            offsets.insert(
                *name,
                schema_lookup::field_or(Some(schemas), class_name, name, *fallback),
            );
        }
    }

    // Primary `CCSWeaponBaseVData*` location: schema-derived
    // `C_BaseEntity::m_nSubclassID + 8` from this run's schema; the
    // last-known constant applies only when that schema field is gone.
    let subclass_vdata = schema_lookup::field(Some(schemas), "C_BaseEntity", "m_nSubclassID")
        .or_else(|| {
            warn!(
                "schema lookup missed C_BaseEntity::m_nSubclassID - using last-known 0x{SUBCLASS_ID_FALLBACK:X}"
            );
            Some(SUBCLASS_ID_FALLBACK)
        })
        .map(|off| off + 8);
    let vdata_ptr_offsets = vdata_ptr_offsets(subclass_vdata);

    // m_szName storage class: live type read from this run's schema. Schema
    // pass skipped ⇒ assume the LAST-KNOWN (14184) type CGlobalSymbol; an
    // unsupported *live* type is a real anomaly and still fails loudly.
    let name_type = schemas
        .get(VDATA_SCHEMA_MODULE)
        .and_then(|(classes, _)| classes.iter().find(|class| class.name == VDATA_CLASS))
        .and_then(|class| class.fields.iter().find(|field| field.name == "m_szName"))
        .map(|field| field.type_name.clone());
    let name_storage = match name_type.as_deref() {
        None => {
            warn!(
                "schema lookup missed {VDATA_CLASS}::m_szName - assuming last-known type CGlobalSymbol"
            );
            VDataNameStorage::Symbol
        }
        Some("CGlobalSymbol") => VDataNameStorage::Symbol,
        Some("CUtlString") => VDataNameStorage::Pointer,
        Some(t) => bail!("weapon VData m_szName has unsupported live type {t}"),
    };

    Ok(FieldOffsets {
        values: offsets,
        vdata_ptr_offsets,
        name_storage,
    })
}

/// Ordered `CCSWeaponBaseVData*` pointer locations to probe on one weapon
/// entity: the **schema-derived** `C_BaseEntity::m_nSubclassID + 8` first
/// (still validated by the same deref sanity gate), then the last-known
/// candidate list as fallback, deduplicated so a schema value equal to a
/// candidate isn't probed twice.
fn vdata_ptr_offsets(schema_first: Option<u64>) -> Vec<u64> {
    let mut offsets = Vec::with_capacity(VDATA_PTR_CANDIDATES.len() + 1);
    if let Some(off) = schema_first {
        offsets.push(off);
    }
    for &candidate in VDATA_PTR_CANDIDATES {
        if !offsets.contains(&candidate) {
            offsets.push(candidate);
        }
    }
    offsets
}

fn read_weapon<P: MemoryView>(
    process: &mut P,
    designer_name: &str,
    entity: u64,
    field_off: &FieldOffsets,
) -> Option<Weapon> {
    // Schema-derived m_nSubclassID + 8 first, then last-known candidates —
    // each validated by the deref sanity gate before use (never garbage).
    for &vdata_ptr_offset in &field_off.vdata_ptr_offsets {
        let vdata = rd_u64(process, entity + vdata_ptr_offset);
        if vdata < 0x1_0000 {
            continue;
        }
        if let Some(weapon) = read_vdata(process, vdata, vdata_ptr_offset, designer_name, field_off)
        {
            return Some(weapon);
        }
    }
    None
}

/// Subclass registry — the singleton `CEntitySubclassGameSystem` map filled at
/// DLL init by `ParseSubclass` (every weapon KV3, spawned or not). This is
/// how full coverage is reached: spawned entities only ever hold 4-12 weapons.
///
/// Anchor: `C_BaseEntity_UpdateSubclass` prologue, first `48 8B 0D disp32`
/// (`mov rcx, [rip+disp32]`) → global container pointer. Map header at
/// container+0x68: count dword @+0x6C (& 0x7FFF_FFFF), elements @+0x70,
/// entry stride 0x18, VData ptr @ entry+0x10, subclass name char* @
/// VData+0x10 / +0x18 (both assigned in ParseSubclass).
fn walk_registry<P: MemoryView>(
    process: &mut P,
    update_subclass_va: u64,
    field_off: &FieldOffsets,
) -> Vec<Weapon> {
    const PROLOGUE_SCAN: u64 = 0x60;
    const CONTAINER_MAP: u64 = 0x68;
    const ENTRY_STRIDE: u64 = 0x18;
    const MAX_SUBCLASSES: u32 = 4096; // expect ~50-300 entity subclasses

    let mut out = Vec::new();

    let prologue = match process.read_raw(Address::from(update_subclass_va), PROLOGUE_SCAN as _) {
        Ok(bytes) => bytes,
        Err(error) => {
            warn!("weapons: registry prologue read failed: {}", error);
            return out;
        }
    };
    let global_va = prologue
        .windows(7)
        .position(|window| window[0] == 0x48 && window[1] == 0x8B && window[2] == 0x0D)
        .map(|index| {
            let disp = i32::from_le_bytes(prologue[index + 3..index + 7].try_into().unwrap());
            update_subclass_va + index as u64 + 7 + disp as i64 as u64
        });
    let Some(global_va) = global_va else {
        warn!("weapons: no rip-rel load in UpdateSubclass prologue");
        return out;
    };

    let container = rd_u64(process, global_va);
    if container < 0x1_0000 {
        warn!("weapons: subclass registry container is null (va=0x{:X})", global_va);
        return out;
    }
    let count = rd_u32(process, container + CONTAINER_MAP + 4) & 0x7FFF_FFFF;
    let elems = rd_u64(process, container + CONTAINER_MAP + 8);
    if count == 0 || count > MAX_SUBCLASSES || elems < 0x1_0000 {
        warn!(
            "weapons: subclass registry invalid (count={}, elems=0x{:X})",
            count, elems
        );
        return out;
    }

    let mut skipped = 0usize;
    for index in 0..count as u64 {
        let entry = elems + ENTRY_STRIDE * index;
        let vdata = rd_u64(process, entry + 0x10);
        if vdata < 0x1_0000 {
            continue;
        }
        // Subclass name: VData+0x10 primary, +0x18 fallback (both assigned
        // in ParseSubclass @0x37CACC / @0x37CAC2).
        let name_ptr = rd_u64(process, vdata + 0x10);
        let mut name = rd_cstr(process, name_ptr);
        if name.is_empty() {
            let fallback_ptr = rd_u64(process, vdata + 0x18);
            name = rd_cstr(process, fallback_ptr);
        }
        // Registry holds every entity subclass (props, etc.) — keep weapons.
        if !is_valid_weapon_name(&name) {
            skipped += 1;
            continue;
        }
        match read_vdata(process, vdata, entry + 0x10, &name, field_off) {
            Some(weapon) => out.push(weapon),
            None => skipped += 1,
        }
    }
    if out.is_empty() {
        warn!("weapons: registry walk yielded 0 weapons ({} skipped)", skipped);
    }
    out
}

/// Read one `CCSWeaponBaseVData` at `vdata` and build a [`Weapon`].
/// Shared by the entity walk and the subclass-registry walk.
/// `vdata_ptr_offset` records where the pointer lived (entity field or map entry).
fn read_vdata<P: MemoryView>(
    process: &mut P,
    vdata: u64,
    vdata_ptr_offset: u64,
    designer_name: &str,
    field_off: &FieldOffsets,
) -> Option<Weapon> {
    let off = |name| {
        *field_off
            .values
            .get(name)
            .expect("weapon schema fields validated")
    };

    let name_address = vdata + off("m_szName");
    let vdata_name = match field_off.name_storage {
        VDataNameStorage::Pointer => {
            let name_ptr = rd_u64(process, name_address);
            let value = rd_cstr(process, name_ptr);
            if !is_valid_weapon_name(&value) {
                return None;
            }
            value
        }
        VDataNameStorage::Symbol => {
            // The live schema exposes a 32-bit symbol ID, not a pointer.
            // It cannot be decoded portably here; designer name remains the
            // observed fallback after structural validation.
            if rd_u32(process, name_address) == 0 {
                return None;
            }
            String::new()
        }
    };

        let weapon_type = rd_i32(process, vdata + off("m_WeaponType"));
        let damage = rd_i32(process, vdata + off("m_nDamage"));
        let price = rd_i32(process, vdata + off("m_nPrice"));
        let num_bullets = rd_i32(process, vdata + off("m_nNumBullets"));
        let headshot_multiplier = rd_f32(process, vdata + off("m_flHeadshotMultiplier"));
        let armor_ratio = rd_f32(process, vdata + off("m_flArmorRatio"));
        let penetration = rd_f32(process, vdata + off("m_flPenetration"));
        let range = rd_f32(process, vdata + off("m_flRange"));
        let range_modifier = rd_f32(process, vdata + off("m_flRangeModifier"));
        let cycle_time = rd_f32(process, vdata + off("m_flCycleTime"));
        let max_speed = rd_f32(process, vdata + off("m_flMaxSpeed"));
        let spread = rd_f32(process, vdata + off("m_flSpread"));
        let inaccuracy_crouch = rd_f32(process, vdata + off("m_flInaccuracyCrouch"));
        let inaccuracy_stand = rd_f32(process, vdata + off("m_flInaccuracyStand"));
        let inaccuracy_land = rd_f32(process, vdata + off("m_flInaccuracyLand"));
        let inaccuracy_move = rd_f32(process, vdata + off("m_flInaccuracyMove"));
        let recoil_magnitude = rd_f32(process, vdata + off("m_flRecoilMagnitude"));
        let floats = [
            headshot_multiplier,
            armor_ratio,
            penetration,
            range,
            range_modifier,
            cycle_time,
            max_speed,
            spread,
            inaccuracy_crouch,
            inaccuracy_stand,
            inaccuracy_land,
            inaccuracy_move,
            recoil_magnitude,
        ];
        if !(1..=1000).contains(&damage)
            || !(0..=20_000).contains(&price)
            || !(0..=1000).contains(&num_bullets)
            || !floats.iter().all(|value| value.is_finite())
            || !(0.0..=10.0).contains(&penetration)
            || !(0.0..=10.0).contains(&cycle_time)
            || !(1.0..=100_000.0).contains(&range)
        {
            return None;
        }

        let Some(name) = weapon_identity(&vdata_name, designer_name) else {
            return None;
        };

        Some(Weapon {
            name,
            weapon_type,
            damage,
            headshot_multiplier,
            armor_ratio,
            penetration,
            range,
            range_modifier,
            cycle_time,
            price,
            num_bullets,
            max_speed,
            spread,
            weight: rd_i32(process, vdata + off("m_iWeight")),
            max_clip1: rd_i32(process, vdata + off("m_iMaxClip1")),
            max_clip2: rd_i32(process, vdata + off("m_iMaxClip2")),
            default_clip1: rd_i32(process, vdata + off("m_iDefaultClip1")),
            default_clip2: rd_i32(process, vdata + off("m_iDefaultClip2")),
            inaccuracy_crouch,
            inaccuracy_stand,
            inaccuracy_land,
            inaccuracy_move,
            recoil_magnitude,
            address: vdata,
            vdata_ptr_offset,
        })
}

fn weapon_identity(vdata_name: &str, designer_name: &str) -> Option<String> {
    [vdata_name, designer_name]
        .into_iter()
        .find(|name| is_valid_weapon_name(name))
        .map(str::to_owned)
}

fn is_valid_weapon_name(name: &str) -> bool {
    name.len() > "weapon_".len()
        && name.starts_with("weapon_")
        && name.len() <= 64
        && name.bytes().all(|byte| byte.is_ascii_graphic())
}

fn rd_u64<P: MemoryView>(process: &mut P, va: u64) -> u64 {
    process
        .read::<u64>(Address::from(va))
        .data_part()
        .unwrap_or(0)
}
fn rd_u32<P: MemoryView>(process: &mut P, va: u64) -> u32 {
    process
        .read::<u32>(Address::from(va))
        .data_part()
        .unwrap_or(0)
}
fn rd_i32<P: MemoryView>(process: &mut P, va: u64) -> i32 {
    process
        .read::<i32>(Address::from(va))
        .data_part()
        .unwrap_or(0)
}
fn rd_f32<P: MemoryView>(process: &mut P, va: u64) -> f32 {
    process
        .read::<f32>(Address::from(va))
        .data_part()
        .unwrap_or(0.0)
}
fn rd_cstr<P: MemoryView>(process: &mut P, ptr: u64) -> String {
    if ptr == 0 {
        return String::new();
    }
    process
        .read_utf8_lossy(Address::from(ptr), 64)
        .data_part()
        .unwrap_or_default()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::analysis::schemas::{Class, ClassField, ClassMetadata};

    fn class(name: &str, fields: &[(&str, &str, i32)]) -> Class {
        Class {
            name: name.into(),
            module_name: "client.dll".into(),
            parent_name: None,
            size: 0,
            alignment: 0,
            metadata: Vec::<ClassMetadata>::new(),
            fields: fields
                .iter()
                .map(|(name, ty, offset)| ClassField {
                    name: (*name).into(),
                    type_name: (*ty).into(),
                    offset: *offset,
                    metadata: Vec::new(),
                })
                .collect(),
        }
    }

    #[test]
    fn vdata_ptr_offsets_try_schema_first_then_fallback_candidates() {
        // Schema-derived location leads; equal candidate deduped, order kept.
        assert_eq!(
            vdata_ptr_offsets(Some(0x388)),
            vec![0x388, 0x340, 0x348, 0x390, 0x338, 0x350, 0x358]
        );
        // A novel schema location is still probed before the candidates.
        assert_eq!(vdata_ptr_offsets(Some(0x400))[0], 0x400);
        // Schema pass skipped: plain last-known candidate list, order intact.
        assert_eq!(vdata_ptr_offsets(None), VDATA_PTR_CANDIDATES.to_vec());
    }

    #[test]
    fn build_field_offsets_degrades_with_last_known_fallbacks() {
        let empty = SchemaMap::new();
        let offsets = build_field_offsets(&empty).expect("empty schema must not fail the walk");
        // LAST-KNOWN (14184) defaults for both VData classes.
        assert_eq!(offsets.values["m_nPrice"], 0x70C);
        assert_eq!(offsets.values["m_iMaxClip1"], 0x4D0);
        // Last-known m_nSubclassID (0x380) + 8, probed first.
        assert_eq!(offsets.vdata_ptr_offsets.first(), Some(&0x388));
        // Last-known m_szName storage: CGlobalSymbol.
        assert!(matches!(offsets.name_storage, VDataNameStorage::Symbol));
    }

    #[test]
    fn build_field_offsets_prefers_live_schema_over_fallbacks() {
        let map = SchemaMap::from([(
            "client.dll".into(),
            (
                vec![
                    class(
                        VDATA_CLASS,
                        &[
                            ("m_szName", "CGlobalSymbol", 0x640),
                            ("m_nPrice", "int32", 0x555),
                        ],
                    ),
                    class(BASE_VDATA_CLASS, &[("m_iMaxClip1", "int32", 0x4E0)]),
                    class(
                        "C_BaseEntity",
                        &[("m_nSubclassID", "CUtlStringToken", 0x400)],
                    ),
                ],
                Vec::new(),
            ),
        )]);
        let offsets = build_field_offsets(&map).expect("live schema resolves");
        // Live schema wins over the last-known constants.
        assert_eq!(offsets.values["m_nPrice"], 0x555);
        assert_eq!(offsets.values["m_iMaxClip1"], 0x4E0);
        assert_eq!(offsets.vdata_ptr_offsets.first(), Some(&0x408));
        assert!(matches!(offsets.name_storage, VDataNameStorage::Symbol));
        // Fields the live schema doesn't carry still fall back per-field.
        assert_eq!(offsets.values["m_flRange"], 0x830);
    }
}
