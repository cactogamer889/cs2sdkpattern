//! Read-only "live entity snapshot" — walks the CGameEntitySystem entity list
//! and decodes each entity's index, classname, and a few universal
//! `C_BaseEntity` fields (health, team, world origin) at their schema offsets.
//!
//! Reuses the chunked entity-list geometry from the weapons walk. Coverage is
//! whatever exists in the world at dump time (a genuine live snapshot). All
//! reads are best-effort + sanity-gated so non-spatial/logic entities don't
//! emit pointer garbage.

use anyhow::{Result, bail};
use memflow::prelude::v1::*;
use serde::Serialize;

use super::schema_lookup;
use super::schemas::SchemaMap;

// --- entity-list geometry (verified 14169) ---------------------------------
const CHUNK_ARRAY_BASE: u64 = 0x10;
const CHUNK_PTR_STRIDE: u64 = 0x8;
const CHUNK_ENTRY_STRIDE: u64 = 0x70;
const SLOT_INDEX_MASK: u32 = 0x1FF;
const HANDLE_INDEX_MASK: u32 = 0x7FFF;
const IDENTITY_DESIGNER_NAME: u64 = 0x20;
const MAX_ENTITY_INDEX: u32 = 16384;

// Schema first; LAST-KNOWN (build 14184) fallbacks handed to
// `schema_lookup::field_or`, which logs a warning per miss — a skipped or
// failed schema pass degrades to stale-but-visible offsets instead of
// killing the whole snapshot (previous behaviour: hard `anyhow!` bail).
const DEFAULT_GAME_SCENE_NODE: u64 = 0x330; // C_BaseEntity::m_pGameSceneNode
const DEFAULT_MAX_HEALTH: u64 = 0x348; // C_BaseEntity::m_iMaxHealth
const DEFAULT_HEALTH: u64 = 0x34C; // C_BaseEntity::m_iHealth
const DEFAULT_TEAM: u64 = 0x3E7; // C_BaseEntity::m_iTeamNum
const DEFAULT_ABS_ORIGIN: u64 = 0xC8; // CGameSceneNode::m_vecAbsOrigin

#[derive(Debug, Serialize)]
pub struct EntitySnapshotEntry {
    pub index: u32,
    pub classname: String,
    /// Additive coarse kind (`player` / `controller` / `weapon` /
    /// `projectile` / `physics` / `world` / `generic`) derived from the
    /// designer name — see [`entity_kind`] for the rule table.
    pub kind: &'static str,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub health: Option<i32>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub max_health: Option<i32>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub team: Option<u8>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub origin: Option<[f32; 3]>,
}

pub fn walk<P: Process + MemoryView>(
    process: &mut P,
    entity_system_global_va: u64,
    schemas: Option<&SchemaMap>,
) -> Result<Vec<EntitySnapshotEntry>> {
    let off_scene_node = schema_lookup::field_or(
        schemas,
        "C_BaseEntity",
        "m_pGameSceneNode",
        DEFAULT_GAME_SCENE_NODE,
    );
    let off_max_health =
        schema_lookup::field_or(schemas, "C_BaseEntity", "m_iMaxHealth", DEFAULT_MAX_HEALTH);
    let off_health = schema_lookup::field_or(schemas, "C_BaseEntity", "m_iHealth", DEFAULT_HEALTH);
    let off_team = schema_lookup::field_or(schemas, "C_BaseEntity", "m_iTeamNum", DEFAULT_TEAM);
    let scene_abs_origin = schema_lookup::field_or(
        schemas,
        "CGameSceneNode",
        "m_vecAbsOrigin",
        DEFAULT_ABS_ORIGIN,
    );

    let list = rd_u64(process, entity_system_global_va);
    if list == 0 {
        bail!("entity system global is null");
    }

    let mut out = Vec::new();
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
        let classname = rd_cstr(process, name_ptr);
        if classname.is_empty() {
            continue;
        }

        // Universal C_BaseEntity fields — sanity-gated so logic/non-spatial
        // entities that don't actually have these don't emit garbage.
        let health_raw = rd_i32(process, inst + off_health);
        let health = (-16384..=1_000_000)
            .contains(&health_raw)
            .then_some(health_raw);
        let max_raw = rd_i32(process, inst + off_max_health);
        let max_health = (0..=1_000_000).contains(&max_raw).then_some(max_raw);
        let team_raw = rd_u8(process, inst + off_team);
        let team = (team_raw <= 4).then_some(team_raw);

        let scene = rd_u64(process, inst + off_scene_node);
        let origin = if scene > 0x10000 {
            let o = [
                rd_f32(process, scene + scene_abs_origin),
                rd_f32(process, scene + scene_abs_origin + 4),
                rd_f32(process, scene + scene_abs_origin + 8),
            ];
            let ok = o.iter().all(|c| c.is_finite() && c.abs() < 1_048_576.0);
            ok.then_some(o)
        } else {
            None
        };

        out.push(EntitySnapshotEntry {
            index: idx,
            kind: entity_kind(&classname),
            classname,
            health,
            max_health,
            team,
            origin,
        });
    }

    Ok(out)
}

fn rd_u64<P: MemoryView>(process: &mut P, va: u64) -> u64 {
    process
        .read::<u64>(Address::from(va))
        .data_part()
        .unwrap_or(0)
}
fn rd_i32<P: MemoryView>(process: &mut P, va: u64) -> i32 {
    process
        .read::<i32>(Address::from(va))
        .data_part()
        .unwrap_or(i32::MIN)
}
fn rd_u8<P: MemoryView>(process: &mut P, va: u64) -> u8 {
    process
        .read::<u8>(Address::from(va))
        .data_part()
        .unwrap_or(0xFF)
}
fn rd_f32<P: MemoryView>(process: &mut P, va: u64) -> f32 {
    process
        .read::<f32>(Address::from(va))
        .data_part()
        .unwrap_or(f32::NAN)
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

/// Coarse entity-kind classifier behind the additive `kind` key in
/// entities.json. First match wins; representative CS2 designer names from
/// real snapshots (`site/public/data/entities/entities.json`) and known CS2
/// classnames:
///
/// * `weapon`     — `weapon_ak47`, `weapon_c4`, `weapon_knife`
/// * `player`     — `cs_player_pawn`, `player` (pawns only; controllers below)
/// * `controller` — `cs_player_controller`, `vote_controller` (both observed)
/// * `projectile` — `smokegrenade_projectile`, `hegrenade_projectile`,
///                  `tagrenade_projectile`
/// * `physics`    — `prop_physics`, `physics_prop`, `cs_ragdoll`
/// * `world`      — `worldent` (observed), `worldspawn`, `func_brush`,
///                  `trigger_*`, `info_*`, `env_*`, `light_*` (map geometry)
/// * `generic`    — everything else: `cs_gamerules`, `cs_player_manager`,
///                  `c_cs_player_for_precache`, `c_cs_observer_for_precache`
///                  (all observed in real snapshots)
///
/// Purely an additive grouping key: `by_class` keeps counting per classname.
fn entity_kind(classname: &str) -> &'static str {
    let c = classname.to_ascii_lowercase();
    let c = c.as_str();
    if c.starts_with("weapon_") || c.ends_with("_weapon") {
        "weapon"
    } else if c == "player" || c.contains("player_pawn") {
        "player"
    } else if c.contains("controller") {
        "controller"
    } else if c.contains("projectile") {
        "projectile"
    } else if c.contains("physics") || c.contains("ragdoll") {
        "physics"
    } else if c.starts_with("world")
        || c.starts_with("func_")
        || c.starts_with("trigger_")
        || c.starts_with("info_")
        || c.starts_with("env_")
        || c.starts_with("light_")
    {
        "world"
    } else {
        "generic"
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn entity_kind_classifies_representative_classnames() {
        // players / controllers (observed: cs_player_controller)
        assert_eq!(entity_kind("cs_player_pawn"), "player");
        assert_eq!(entity_kind("player"), "player");
        assert_eq!(entity_kind("cs_player_controller"), "controller");
        assert_eq!(entity_kind("vote_controller"), "controller");
        // weapons
        assert_eq!(entity_kind("weapon_ak47"), "weapon");
        assert_eq!(entity_kind("weapon_c4"), "weapon");
        // projectiles / physics
        assert_eq!(entity_kind("smokegrenade_projectile"), "projectile");
        assert_eq!(entity_kind("prop_physics"), "physics");
        assert_eq!(entity_kind("cs_ragdoll"), "physics");
        // world / map geometry (observed: worldent)
        assert_eq!(entity_kind("worldent"), "world");
        assert_eq!(entity_kind("func_brush"), "world");
        assert_eq!(entity_kind("trigger_multiple"), "world");
        // fallthrough: observed logic entities stay generic
        assert_eq!(entity_kind("cs_gamerules"), "generic");
        assert_eq!(entity_kind("cs_player_manager"), "generic");
        assert_eq!(entity_kind("c_cs_player_for_precache"), "generic");
    }
}
