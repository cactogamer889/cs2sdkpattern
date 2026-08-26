use std::collections::BTreeMap;

use anyhow::{Result, bail};
use memflow::prelude::v1::*;
use serde::Serialize;

use crate::analysis::SchemaMap;

const CHUNK_ARRAY_BASE: u64 = 0x10;
const CHUNK_PTR_STRIDE: u64 = 0x8;
const CHUNK_ENTRY_STRIDE: u64 = 0x70;
const SLOT_INDEX_MASK: u32 = 0x1FF;
const HANDLE_INDEX_MASK: u32 = 0x7FFF;
const IDENTITY_DESIGNER_NAME: u64 = 0x20;
const MAX_ENTITY_INDEX: u32 = 8192;

const VDATA_PTR_CANDIDATES: &[u64] = &[0x340, 0x348, 0x388, 0x338, 0x350, 0x358];

const VDATA_CLASS: &str = "CCSWeaponBaseVData";
const BASE_VDATA_CLASS: &str = "CBasePlayerWeaponVData";

struct Fallbacks {
    weapon_type: u64,
    price: u64,
    num_bullets: u64,
    cycle_time: u64,
    max_speed: u64,
    spread: u64,
    inaccuracy_crouch: u64,
    inaccuracy_stand: u64,
    inaccuracy_land: u64,
    inaccuracy_move: u64,
    recoil_magnitude: u64,
    damage: u64,
    headshot_mult: u64,
    armor_ratio: u64,
    penetration: u64,
    range: u64,
    range_modifier: u64,
    weight: u64,
    max_clip1: u64,
    max_clip2: u64,
    default_clip1: u64,
    default_clip2: u64,
}

const FALLBACKS: Fallbacks = Fallbacks {
    weapon_type: 0x520,
    price: 0x70C,
    num_bullets: 0x738,
    cycle_time: 0x740,
    max_speed: 0x750,
    spread: 0x758,
    inaccuracy_crouch: 0x760,
    inaccuracy_stand: 0x768,
    inaccuracy_land: 0x778,
    inaccuracy_move: 0x790,
    recoil_magnitude: 0x7A8,
    damage: 0x828,
    headshot_mult: 0x82C,
    armor_ratio: 0x830,
    penetration: 0x834,
    range: 0x838,
    range_modifier: 0x83C,
    weight: 0x4C8,
    max_clip1: 0x4D0,
    max_clip2: 0x4D4,
    default_clip1: 0x4D8,
    default_clip2: 0x4DC,
};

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

pub fn walk<P: Process + MemoryView>(
    process: &mut P,
    entity_system_global_va: u64,
    schemas: &SchemaMap,
) -> Result<Vec<Weapon>> {
    let list = rd_u64(process, entity_system_global_va);
    if list == 0 {
        bail!("entity system global is null");
    }

    let field_off = build_field_offsets(schemas);
    let mut by_name: BTreeMap<String, Weapon> = BTreeMap::new();
    for idx in 0..MAX_ENTITY_INDEX {
        let i = idx & HANDLE_INDEX_MASK;
        let chunk = rd_u64(process, list + CHUNK_ARRAY_BASE + CHUNK_PTR_STRIDE * (i >> 9) as u64);
        if chunk == 0 {
            continue;
        }
        let ident = chunk + CHUNK_ENTRY_STRIDE * (i & SLOT_INDEX_MASK) as u64;
        let inst = rd_u64(process, ident);
        if inst == 0 {
            continue;
        }
        let name_ptr = rd_u64(process, ident + IDENTITY_DESIGNER_NAME);
        let name = rd_cstr(process, name_ptr);
        if !name.starts_with("weapon_") || by_name.contains_key(&name) {
            continue;
        }
        if let Some(w) = read_weapon(process, &name, inst, &field_off) {
            by_name.insert(name, w);
        }
    }

    Ok(by_name.into_values().collect())
}

fn build_field_offsets(schemas: &SchemaMap) -> BTreeMap<String, u64> {
    let mut map = BTreeMap::new();
    for (_module, (classes, _)) in schemas {
        for class in classes {
            if class.name == VDATA_CLASS || class.name == BASE_VDATA_CLASS {
                for field in &class.fields {
                    map.entry(field.name.clone())
                        .or_insert(field.offset as u64);
                }
            }
        }
    }
    map
}

fn read_weapon<P: MemoryView>(
    process: &mut P,
    name: &str,
    entity: u64,
    field_off: &BTreeMap<String, u64>,
) -> Option<Weapon> {
    macro_rules! off {
        ($tag:expr, $fallback:expr) => {
            *field_off.get($tag).unwrap_or(&$fallback)
        };
    }

    for &off in VDATA_PTR_CANDIDATES {
        let vd = rd_u64(process, entity + off);
        if vd < 0x10000 {
            continue;
        }
        let damage = rd_i32(process, vd + off!("m_nDamage", FALLBACKS.damage));
        let penetration = rd_f32(process, vd + off!("m_flPenetration", FALLBACKS.penetration));
        let price = rd_i32(process, vd + off!("m_nPrice", FALLBACKS.price));
        if (1..=1000).contains(&damage)
            && (0.0..=10.0).contains(&penetration)
            && (0..=20000).contains(&price)
        {
            return Some(Weapon {
                name: name.to_string(),
                weapon_type: rd_i32(process, vd + off!("m_nWeaponType", FALLBACKS.weapon_type)),
                damage,
                headshot_multiplier: rd_f32(process, vd + off!("m_flHeadshotMultiplier", FALLBACKS.headshot_mult)),
                armor_ratio: rd_f32(process, vd + off!("m_flArmorRatio", FALLBACKS.armor_ratio)),
                penetration,
                range: rd_f32(process, vd + off!("m_flRange", FALLBACKS.range)),
                range_modifier: rd_f32(process, vd + off!("m_flRangeModifier", FALLBACKS.range_modifier)),
                cycle_time: rd_f32(process, vd + off!("m_flCycleTime", FALLBACKS.cycle_time)),
                price,
                num_bullets: rd_i32(process, vd + off!("m_nNumBullets", FALLBACKS.num_bullets)),
                max_speed: rd_f32(process, vd + off!("m_flMaxSpeed", FALLBACKS.max_speed)),
                spread: rd_f32(process, vd + off!("m_flSpread", FALLBACKS.spread)),
                weight: rd_i32(process, vd + off!("m_iWeight", FALLBACKS.weight)),
                max_clip1: rd_i32(process, vd + off!("m_iMaxClip1", FALLBACKS.max_clip1)),
                max_clip2: rd_i32(process, vd + off!("m_iMaxClip2", FALLBACKS.max_clip2)),
                default_clip1: rd_i32(process, vd + off!("m_iDefaultClip1", FALLBACKS.default_clip1)),
                default_clip2: rd_i32(process, vd + off!("m_iDefaultClip2", FALLBACKS.default_clip2)),
                inaccuracy_crouch: rd_f32(process, vd + off!("m_flInaccuracyCrouch", FALLBACKS.inaccuracy_crouch)),
                inaccuracy_stand: rd_f32(process, vd + off!("m_flInaccuracyStand", FALLBACKS.inaccuracy_stand)),
                inaccuracy_land: rd_f32(process, vd + off!("m_flInaccuracyLand", FALLBACKS.inaccuracy_land)),
                inaccuracy_move: rd_f32(process, vd + off!("m_flInaccuracyMove", FALLBACKS.inaccuracy_move)),
                recoil_magnitude: rd_f32(process, vd + off!("m_flRecoilMagnitude", FALLBACKS.recoil_magnitude)),
                address: vd,
                vdata_ptr_offset: off,
            });
        }
    }
    None
}

fn rd_u64<P: MemoryView>(process: &mut P, va: u64) -> u64 {
    process.read::<u64>(Address::from(va)).data_part().unwrap_or(0)
}
fn rd_i32<P: MemoryView>(process: &mut P, va: u64) -> i32 {
    process.read::<i32>(Address::from(va)).data_part().unwrap_or(0)
}
fn rd_f32<P: MemoryView>(process: &mut P, va: u64) -> f32 {
    process.read::<f32>(Address::from(va)).data_part().unwrap_or(0.0)
}
fn rd_cstr<P: MemoryView>(process: &mut P, ptr: u64) -> String {
    if ptr == 0 {
        return String::new();
    }
    process.read_utf8_lossy(Address::from(ptr), 64).data_part().unwrap_or_default()
}
