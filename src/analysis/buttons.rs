use std::collections::BTreeMap;

use anyhow::{Result, bail};

use log::debug;

use memflow::prelude::v1::*;

use pelite::pattern;
use pelite::pe64::{Pe, PeView};

use crate::source2::KeyButton;

pub type ButtonMap = BTreeMap<String, umem>;

/// Input-event bind names (stateless elements).
pub type BindNames = Vec<String>;

/// Input-event name table, build 14188: 24 qword pointers at client.dll
/// RVA 0x1C96EA0 (names in .rdata). Consumers sub_180D04CF0 / sub_180D04E50
/// validate +/-input-event names (V_stricmp_fast loop). 10 of the 24 are
/// NOT KeyButtons (turnup/turndown/moveup/movedown/klook/strafe/yaw/pitch/
/// forwardback/rightleft): registered into interface qword_182797920, no
/// +0x88 chain and no state field, so the KeyButton walker cannot see them
/// by design (IDA-verified on build 14186).
pub fn bind_names<P: Process + MemoryView>(process: &mut P) -> Result<BindNames> {
    const NAME_TABLE_RVA: u64 = 0x1C96EA0;
    const NAME_TABLE_COUNT: u64 = 24;

    let module = process.module_by_name("client.dll")?;
    let mut out = BindNames::new();

    for i in 0..NAME_TABLE_COUNT {
        let addr = match process.read_addr64(module.base + NAME_TABLE_RVA + i * 8) {
            Ok(a) if !a.is_null() => a,
            _ => continue,
        };
        if let Ok(name) = process.read_utf8_lossy(addr, 32)
            && !name.is_empty()
            && !name.contains('\u{FFFD}')
            && !out.iter().any(|n| n == &name)
        {
            out.push(name);
        }
    }

    if out.is_empty() {
        bail!(
            "input-event name table looks empty (RVA {:#X})",
            NAME_TABLE_RVA
        );
    }

    debug!("found {} input-event bind names", out.len());
    Ok(out)
}

pub fn buttons<P: Process + MemoryView>(process: &mut P) -> Result<ButtonMap> {
    let module = process.module_by_name("client.dll")?;

    let buf = process
        .read_raw(module.base, module.size as _)
        .data_part()?;

    let view = PeView::from_bytes(&buf)?;

    let mut save = [0; 2];

    if !view
        .scanner()
        .finds_code(pattern!("488b15${'} 4885d2 74? 488b02 4885c0"), &mut save)
    {
        bail!("outdated button list pattern");
    }

    let list_head = process.read_addr64(module.base + save[1]).data_part()?;

    read_buttons(process, &module, list_head)
}

fn read_buttons(
    mem: &mut impl MemoryView,
    module: &ModuleInfo,
    list_head: Address,
) -> Result<ButtonMap> {
    let mut result = ButtonMap::new();

    let mut button_ptr = Pointer64::<KeyButton>::from(list_head);

    while !button_ptr.is_null() {
        let button = mem.read_ptr(button_ptr).data_part()?;
        let name = mem.read_utf8_lossy(button.name.address(), 32).data_part()?;

        let state_addr = button_ptr.address() + offset_of!(KeyButton.state);

        if let Some(state_rva) = state_addr.to_umem().checked_sub(module.base.to_umem()) {
            debug!(
                "found \"{}\" at {:#X} ({} + {:#X})",
                name,
                state_addr.to_umem(),
                module.name,
                state_rva
            );

            result.insert(name, state_rva);
        }

        button_ptr = button.next;
    }

    Ok(result)
}
