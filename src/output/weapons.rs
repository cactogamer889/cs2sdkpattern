//! Emitter for the weapon gameplay-values table (weapons.json).

use std::result::Result as StdResult;

use serde::{Serialize, Serializer};

use crate::analysis::weapons::Weapon;

#[derive(Clone, Copy)]
struct CanonicalF32(f32);

impl Serialize for CanonicalF32 {
    fn serialize<S>(&self, serializer: S) -> StdResult<S::Ok, S::Error>
    where
        S: Serializer,
    {
        if self.0.is_finite() {
            serializer.serialize_f32(self.0)
        } else {
            serializer.serialize_none()
        }
    }
}

#[derive(Serialize)]
struct WeaponRow<'a> {
    name: &'a str,
    weapon_type: i32,
    damage: i32,
    headshot_multiplier: CanonicalF32,
    armor_ratio: CanonicalF32,
    penetration: CanonicalF32,
    range: CanonicalF32,
    range_modifier: CanonicalF32,
    cycle_time: CanonicalF32,
    price: i32,
    num_bullets: i32,
    max_speed: CanonicalF32,
    spread: CanonicalF32,
    weight: i32,
    max_clip1: i32,
    max_clip2: i32,
    default_clip1: i32,
    default_clip2: i32,
    inaccuracy_crouch: CanonicalF32,
    inaccuracy_stand: CanonicalF32,
    inaccuracy_land: CanonicalF32,
    inaccuracy_move: CanonicalF32,
    recoil_magnitude: CanonicalF32,
    address: String,
    vdata_ptr_offset: u64,
}

impl<'a> From<&'a Weapon> for WeaponRow<'a> {
    fn from(weapon: &'a Weapon) -> Self {
        Self {
            name: &weapon.name,
            weapon_type: weapon.weapon_type,
            damage: weapon.damage,
            headshot_multiplier: CanonicalF32(weapon.headshot_multiplier),
            armor_ratio: CanonicalF32(weapon.armor_ratio),
            penetration: CanonicalF32(weapon.penetration),
            range: CanonicalF32(weapon.range),
            range_modifier: CanonicalF32(weapon.range_modifier),
            cycle_time: CanonicalF32(weapon.cycle_time),
            price: weapon.price,
            num_bullets: weapon.num_bullets,
            max_speed: CanonicalF32(weapon.max_speed),
            spread: CanonicalF32(weapon.spread),
            weight: weapon.weight,
            max_clip1: weapon.max_clip1,
            max_clip2: weapon.max_clip2,
            default_clip1: weapon.default_clip1,
            default_clip2: weapon.default_clip2,
            inaccuracy_crouch: CanonicalF32(weapon.inaccuracy_crouch),
            inaccuracy_stand: CanonicalF32(weapon.inaccuracy_stand),
            inaccuracy_land: CanonicalF32(weapon.inaccuracy_land),
            inaccuracy_move: CanonicalF32(weapon.inaccuracy_move),
            recoil_magnitude: CanonicalF32(weapon.recoil_magnitude),
            address: format!("0x{:X}", weapon.address),
            vdata_ptr_offset: weapon.vdata_ptr_offset,
        }
    }
}

#[derive(Serialize)]
struct WeaponsCatalog<'a> {
    build_number: Option<u32>,
    weapon_count: usize,
    note: &'static str,
    weapons: Vec<WeaponRow<'a>>,
}

pub fn render_json(weapons: &[Weapon], build: Option<u32>) -> String {
    serde_json::to_string_pretty(&WeaponsCatalog {
        build_number: build,
        weapon_count: weapons.len(),
        note: "Values read live from CCSWeaponBaseVData weapons present in dumped session.",
        weapons: weapons.iter().map(WeaponRow::from).collect(),
    })
    .expect("weapon catalog serialization cannot fail")
}

#[cfg(test)]
mod tests {
    use super::CanonicalF32;

    #[test]
    fn canonical_float_uses_shortest_f32_text_and_roundtrips() {
        let value = 0.1_f32;
        let json = serde_json::to_string(&CanonicalF32(value)).unwrap();
        assert_eq!(json, "0.1");
        assert_eq!(json.parse::<f32>().unwrap().to_bits(), value.to_bits());
    }

    #[test]
    fn canonical_float_emits_null_for_nonfinite_values() {
        assert_eq!(
            serde_json::to_string(&CanonicalF32(f32::NAN)).unwrap(),
            "null"
        );
        assert_eq!(
            serde_json::to_string(&CanonicalF32(f32::INFINITY)).unwrap(),
            "null"
        );
    }
}
