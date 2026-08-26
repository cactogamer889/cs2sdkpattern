//! Curated **engine struct** layouts — the non-schema (non-networked) client
//! structs that tool authors constantly re-reverse because they never appear in
//! schema dumps: `CCSGOInput`, its per-command `CUserCmd` ring entry, and
//! `CViewSetup`. Offsets are reverse-engineered from client.dll (build 14169)
//! and emitted as `engine/engine_structs.json` plus a drop-in `.h` per struct.
//!
//! These are hand-curated constants (like `verified_features`), not read from
//! live memory — struct layouts aren't values. Re-verify after a CS2 update.

use serde_json::json;

pub struct EField {
    pub name: &'static str,
    pub offset: u32,
    pub ty: &'static str,
    pub note: &'static str,
}
pub struct EFunc {
    pub name: &'static str,
    pub rva: u32,
}
pub struct EStruct {
    pub name: &'static str,
    pub module: &'static str,
    pub desc: &'static str,
    /// RVA of the global that holds a pointer to the instance, if any.
    pub instance_rva: Option<u32>,
    pub instance_note: &'static str,
    pub fields: &'static [EField],
    pub functions: &'static [EFunc],
}

pub const ENGINE_STRUCTS: &[EStruct] = &[
    EStruct {
        name: "CCSGOInput",
        module: "client.dll",
        desc: "Client input singleton — turns raw mouse/keyboard state into the per-tick CUserCmd sent to the server. Not a schema (networked) class.",
        instance_rva: Some(0x23BA790),
        instance_note: "(CCSGOInput*)(client.dll + 0x23BA790) — static object embedded at this RVA; the init routine (sub_1800EA030) constructs it in place and its vtable is written to qword_1823BA790",
        fields: &[
            EField { name: "vtable",                offset: 0x000, ty: "void**",    note: "CCSGOInput vftable" },
            EField { name: "m_pButtons",            offset: 0x020, ty: "kbutton*[]", note: "registered in_* commands (in_forward, in_jump, ...)" },
            EField { name: "m_flForwardMove",       offset: 0x260, ty: "float",      note: "forward move for current cmd" },
            EField { name: "m_flLeftMove",          offset: 0x264, ty: "float",      note: "left move for current cmd" },
            EField { name: "m_flMouseDX",           offset: 0x26C, ty: "int32",      note: "accumulated raw mouse delta X" },
            EField { name: "m_angSubtickMoveAngle", offset: 0x270, ty: "QAngle",     note: "per-subtick move-direction source" },
            EField { name: "m_angViewHistory",      offset: 0x288, ty: "QAngle",     note: "previous / interpolated view-angle history" },
            EField { name: "m_angViewAngles",       offset: 0x688, ty: "QAngle",     note: "current command view angles — pitch 0x688 / yaw 0x68C / roll 0x690; mouse delta is added into yaw here each frame" },
            EField { name: "m_mouseAccumHistory",   offset: 0x6F8, ty: "struct",     note: "input-delta smoothing sub-object {int count; void* samples; ...}" },
            EField { name: "m_nTargetEntityIndex", offset: 0x5D8, ty: "int32",      note: "target entity index for this input frame" },
            EField { name: "m_nCommandNumber",      offset: 0xB50, ty: "int",        note: "command / sequence number (add 0x18*slot for splitscreen)" },
            EField { name: "m_pUserCmds",           offset: 0xB58, ty: "CUserCmd*",  note: "ring buffer base, 1088-byte entries (add 0x18*slot for splitscreen)" },
        ],
        // vtable slots (relative to *off_181AFE570): 5=CreateMove, 23=MouseInputEnabled, 76=EnableCursor
        functions: &[
            EFunc { name: "CreateMove", rva: 0xB1FB80 },
            EFunc { name: "CreateMove_vtable5", rva: 0xB09570 },
            EFunc { name: "MouseInputEnabled_vtable23", rva: 0xB18B60 },
            EFunc { name: "EnableCursor_vtable76", rva: 0x2277D0 },
            EFunc { name: "GetViewAngles", rva: 0xAD5CA0 },
            EFunc { name: "SetViewAngles", rva: 0xB24580 },
            EFunc { name: "GetUserCmd", rva: 0x0 },
        ],
    },
    EStruct {
        name: "CUserCmd",
        module: "client.dll",
        desc: "One entry in CCSGOInput's per-command ring buffer (1088 bytes / 0x440 each) — the resolved view angle + button masks CreateMove writes each tick. This is the client working buffer, not the networked protobuf.",
        instance_rva: None,
        instance_note: "CCSGOInput.m_pUserCmds[i]  (base at CCSGOInput+0xB58, stride 1088)",
        fields: &[
            EField { name: "m_nButtons",             offset: 0x000, ty: "uint64", note: "pressed (down) button mask" },
            EField { name: "m_nButtonsQueuedDown",   offset: 0x008, ty: "uint64", note: "bits forced DOWN this cmd (subtick)" },
            EField { name: "m_nButtonsQueuedChange", offset: 0x010, ty: "uint64", note: "bits that CHANGED this cmd (subtick gate)" },
            EField { name: "m_angViewAngles",        offset: 0x018, ty: "QAngle", note: "clamped view angle for this cmd — pitch 0x18 / yaw 0x1C / roll 0x20" },
            EField { name: "m_nSubtickCount",        offset: 0x02C, ty: "int",    note: "subtick move-step count" },
            EField { name: "m_pSubtickData",         offset: 0x030, ty: "void*",  note: "subtick move-step data" },
            EField { name: "m_flMouseDX",            offset: 0x430, ty: "float",  note: "raw mouse-delta X (accumulated)" },
            EField { name: "m_flMouseDY",            offset: 0x434, ty: "float",  note: "raw mouse-delta Y" },
        ],
        functions: &[],
    },
    EStruct {
        name: "CCSGOUserCmdPB",
        module: "client.dll",
        desc: "The legacy protobuf-based user command (`CCSGOUserCmdPB`) still present in the input path — carries movecmds + base command. Superseded by `CSGOUserCmdPB` in the vectorized subtick pipeline but kept for older overlap.",
        instance_rva: None,
        instance_note: "embedded in CUserCmd (newer wrapper) at +0x70 via c_user_cmd::pb",
        fields: &[
            EField { name: "_has_bits", offset: 0x000, ty: "uint32", note: "proto2 has-bits for optional fields" },
            EField { name: "movecmds",  offset: 0x008, ty: "RepeatedPtrField<CMsgMove>", note: "deferred move commands broadcast this tick" },
            EField { name: "base",      offset: 0x018, ty: "CBaseUserCmdPB", note: "base command (buttons pb + subtick steps)" },
        ],
        functions: &[],
    },
    EStruct {
        name: "CBaseUserCmdPB",
        module: "client.dll",
        desc: "Base of the protobuf user command — holds the `buttons` + `viewangles` protobuf messages and the subtick-move-step repeated field (`+0x18`). APIs read/write the step list via `RepeatedPtrField<CSubtickMoveStep>`.",
        instance_rva: None,
        instance_note: "c_user_cmd.pb.mutable_base() → +0x18 from CUserCmd",
        fields: &[
            EField { name: "_has_bits",        offset: 0x000, ty: "uint32", note: "proto2 has-bits (buttons 0x1, viewangles 0x2, ...)" },
            EField { name: "subtick_moves",    offset: 0x018, ty: "RepeatedPtrField<CSubtickMoveStep>", note: "k_off_subtick_moves — add/read subtick steps; pRep+tElements backed by an arena (pArena)" },
            EField { name: "buttons",          offset: 0x028, ty: "CInButtonStatePB", note: "mutable_buttons_pb() — 3x uint64 buttonstate1/2/3" },
            EField { name: "viewangles",       offset: 0x058, ty: "CMsgQAngle", note: "protobuf view angles" },
        ],
        functions: &[],
    },
    EStruct {
        name: "CInButtonStatePB",
        module: "client.dll",
        desc: "Protobuf mirror of the native button state inside CBaseUserCmdPB. Kept in sync by the subtick recorder so server replication matches the native mask.",
        instance_rva: None,
        instance_note: "CBaseUserCmdPB.mutable_buttons_pb()",
        fields: &[
            EField { name: "_has_bits",    offset: 0x000, ty: "uint32", note: "has-bits" },
            EField { name: "buttonstate1", offset: 0x008, ty: "uint64", note: "down mask" },
            EField { name: "buttonstate2", offset: 0x010, ty: "uint64", note: "queued-down mask" },
            EField { name: "buttonstate3", offset: 0x018, ty: "uint64", note: "queued-change mask" },
        ],
        functions: &[],
    },
    EStruct {
        name: "CSubtickMoveStep",
        module: "client.dll",
        desc: "One subtick move step placed in `CBaseUserCmdPB.subtick_moves` (arena-backed RepeatedPtrField). Each records a single button-edge + the fractional server time it occurred so the server can re-simulate precisely.",
        instance_rva: None,
        instance_note: "element of CBaseUserCmdPB.subtick_moves (+0x18) — tElements owns instances created via maintsys CreateSubtickMoveStep/schema",
        fields: &[
            EField { name: "m_button",  offset: 0x000, ty: "uint64", note: "button whose edge this step records" },
            EField { name: "m_pressed", offset: 0x008, ty: "bool",   note: "true = press, false = release" },
            EField { name: "m_when",    offset: 0x010, ty: "float",  note: "fractional server time of the edge" },
        ],
        functions: &[],
    },
    EStruct {
        name: "CViewSetup",
        module: "client.dll",
        desc: "The camera/view description filled each frame (fov, world origin, view angles). Written by OverrideView; read by the renderer. Not a schema class.",
        instance_rva: None,
        instance_note: "received by OverrideView (client.dll + 0xC987F0) in rdx",
        fields: &[
            EField { name: "m_flFov",         offset: 0x498, ty: "float",  note: "field of view" },
            EField { name: "m_vecOrigin",     offset: 0x4A0, ty: "Vector", note: "world eye origin — x 0x4A0 / y 0x4A4 / z 0x4A8" },
            EField { name: "m_angViewAngles", offset: 0x4B8, ty: "QAngle", note: "view angles — pitch 0x4B8 / yaw 0x4BC / roll 0x4C0" },
        ],
        functions: &[EFunc { name: "OverrideView", rva: 0xC987F0 }],
    },
    EStruct {
        name: "CNetworkGameClient",
        module: "engine2.dll",
        desc: "Client-side network state singleton (engine2) — connection signon state, tick bookkeeping, local player slot, background-map flag. Not a schema class.",
        instance_rva: Some(0x90D490),
        instance_note: "(CNetworkGameClient*)(engine2.dll + 0x90D490) — resolved by the dwNetworkGameClient signature; also reachable via NetworkSystemService",
        fields: &[
            EField { name: "m_pLocalPlayer",      offset: 0x0F8, ty: "CPlayerSlot", note: "local player slot index" },
            EField { name: "m_bIsBackgroundMap",  offset: 0x171, ty: "bool",        note: "true while in a background (community) map" },
            EField { name: "m_nSignOnState",      offset: 0x230, ty: "int",         note: "CSignOnState — 0 none, 1 challenge, 2 connected, 3 new, 4 prespawn, 5 spawn, 6 full" },
            EField { name: "m_nMaxClients",       offset: 0x240, ty: "int",         note: "server max player count" },
            EField { name: "m_nServerTickCount",  offset: 0x24C, ty: "int",         note: "server-side current tick (same as deltaTick field base)" },
            EField { name: "m_nDeltaTick",        offset: 0x24C, ty: "int",         note: "delta/base tick for incoming snapshots" },
            EField { name: "m_nClientTickCount",  offset: 0x378, ty: "int",         note: "client-side predicted tick" },
        ],
        functions: &[
            EFunc { name: "ClientSidePredict", rva: 0x65C50 },
            EFunc { name: "ProcessTick", rva: 0x6A2D0 },
            EFunc { name: "SetSignonState", rva: 0x60740 },
            EFunc { name: "SendMoveInternal", rva: 0x65130 },
        ],
    },
    EStruct {
        name: "CConVar",
        module: "tier0.dll",
        desc: "A registered console variable (tier0). Header of the CUtlTSHash<CConVar> registry; value union at +0x58 holds the current typed value (float / int / bool / string pointer).",
        instance_rva: Some(0x3A44F0),
        instance_note: "(ICvar*)(tier0.dll + 0x3A44F0) — the VEngineCvar007 interface object; Find() walks registry entries",
        fields: &[
            EField { name: "szName",             offset: 0x000, ty: "const char*", note: "convar name" },
            EField { name: "m_pDefaultValue",    offset: 0x008, ty: "CVValue_t*",  note: "default value pointer" },
            EField { name: "szDescription",      offset: 0x020, ty: "const char*", note: "description string" },
            EField { name: "nType",              offset: 0x028, ty: "EConVarType", note: "EConVarType enum (short)" },
            EField { name: "nRegistered",        offset: 0x02C, ty: "uint32",      note: "registration sequence" },
            EField { name: "nFlags",             offset: 0x030, ty: "uint32",      note: "FCVAR_* flags (FCVAR_HIDDEN bit 4, FCVAR_CHEAT bit 14)" },
            EField { name: "value",              offset: 0x058, ty: "CVValue_t",   note: "current value union — read float at 0x58 for numeric convars" },
        ],
        functions: &[EFunc { name: "Find", rva: 0x0 }],
    },
    EStruct {
        name: "CCSPlayer_MovementServices",
        module: "client.dll",
        desc: "Per-player movement services (CCSPlayer_MovementServices). Holds input button state, duck, ladder, jump/stamina and ground/move vectors. Not a schema singleton — read via CBasePlayerPawn + m_pMovementServices.",
        instance_rva: None,
        instance_note: "CBasePlayerPawn.m_pMovementServices (schema CPlayerPawnComponent + 0x38 m_pOuter)",
        fields: &[
            EField { name: "m_pOuter",                  offset: 0x038, ty: "CBasePlayerPawn*", note: "owning pawn" },
            EField { name: "m_nImpulse",                offset: 0x048, ty: "uint32", note: "impulse command" },
            EField { name: "m_nButtons",                offset: 0x050, ty: "CInButtonState", note: "down/pressed/released button masks" },
            EField { name: "m_nQueuedButtonDownMask",   offset: 0x070, ty: "uint64", note: "queued subtick button-down mask" },
            EField { name: "m_nQueuedButtonChangeMask", offset: 0x078, ty: "uint64", note: "queued subtick button-change mask" },
            EField { name: "m_nButtonDoublePressed",    offset: 0x080, ty: "uint64", note: "double-press mask" },
            EField { name: "m_nLastCommandNumberProcessed", offset: 0x190, ty: "uint32", note: "last processed command number" },
            EField { name: "m_flCmdForwardMove",        offset: 0x1B0, ty: "float", note: "forward move for current cmd" },
            EField { name: "m_flCmdLeftMove",           offset: 0x1B4, ty: "float", note: "left move for current cmd" },
            EField { name: "m_vecLastMovementImpulses", offset: 0x1E0, ty: "Vector", note: "last movement impulse" },
            EField { name: "m_AnimationState",          offset: 0x310, ty: "CCSPlayerAnimationState*", note: "animation state pointer" },
            EField { name: "m_bDucked",                 offset: 0x408, ty: "bool", note: "ducking" },
            EField { name: "m_flDuckAmount",            offset: 0x40C, ty: "float", note: "duck progress" },
            EField { name: "m_flDuckSpeed",             offset: 0x410, ty: "float", note: "duck speed" },
            EField { name: "m_flStamina",               offset: 0x69C, ty: "float", note: "stamina" },
            EField { name: "m_nLastJumpTick",           offset: 0x708, ty: "uint32", note: "last jump tick" },
            EField { name: "m_flLastJumpFrac",          offset: 0x70C, ty: "float", note: "last jump fraction" },
            EField { name: "m_vecForward",              offset: 0x65C, ty: "Vector", note: "forward vector" },
            EField { name: "m_vecLeft",                 offset: 0x668, ty: "Vector", note: "left vector" },
            EField { name: "m_vecUp",                   offset: 0x674, ty: "Vector", note: "up vector" },
        ],
        functions: &[],
    },
EStruct {
        name: "CInButtonState",
        module: "client.dll",
        desc: "Triple-mask button state used by CUserCmd (m_button_state). Three 64-bit masks encode down / queued-down / queued-change so subtick macros know press vs hold vs release.",
        instance_rva: None,
        instance_note: "embedded in CUserCmd at +0x70 (after the CSGOUserCmdPB) and in CCSPlayer_MovementServices.m_nButtons",
        fields: &[
            EField { name: "vtable",         offset: 0x000, ty: "void**",  note: "CInButtonState vftable" },
            EField { name: "m_button_state", offset: 0x008, ty: "uint64",  note: "currently down mask (IN_ATTACK=1, IN_JUMP=2, IN_DUCK=4, ...)" },
            EField { name: "m_button_state2", offset: 0x010, ty: "uint64",  note: "queued-down mask (pressed this command)" },
            EField { name: "m_button_state3", offset: 0x018, ty: "uint64",  note: "queued-change mask (edge transitions, subtick gate)" },
        ],
        functions: &[],
    },
    EStruct {
        name: "CEconItemSystem",
        module: "client.dll",
        desc: "Economy item system singleton. Reached from CCSource2Client the same way skinchangers do; obscures the global item definition & paint-kit schemas.",
        instance_rva: None,
        instance_note: "CCSource2Client::GetEconItemSystem() — vtable slot 128 in the blegacyatt SDK",
        fields: &[
            EField { name: "m_ptrItemSchema", offset: 0x008, ty: "CEconItemSchema*", note: "GetEconItemSchema(): reads the schema pointer at +0x8" },
        ],
        functions: &[EFunc { name: "GetEconItemSchema", rva: 0x0 }],
    },
    EStruct {
        name: "CEconItemSchema",
        module: "client.dll",
        desc: "Static definition of all economy items: the sorted item-definition map (every weapon/knife/glove/agent) and the paint-kit map used to enumerate finishes without a live entity. Offsets from the blegacyatt SDK.",
        instance_rva: None,
        instance_note: "CEconItemSystem::GetEconItemSchema() return; maps are CUtlMap red-black trees",
        fields: &[
            EField { name: "m_sortItemDefMap", offset: 0x0F8, ty: "CUtlMap<defidx,CEconItemDefinition*>", note: "get_sorted_item_definition_map() — all item definitions" },
            EField { name: "m_paintKits",    offset: 0x2F0, ty: "CUtlMap<int,CPaintKit*>", note: "get_paint_kits() — every paint kit / finish" },
            EField { name: "m_musicKits",    offset: 0x4D0, ty: "CUtlMap<int,CMusicKit*>", note: "get_music_kits()" },
        ],
        functions: &[],
    },
    EStruct {
        name: "CEconItemDefinition",
        module: "client.dll",
        desc: "One item definition from CEconItemSchema's sorted map. `item_type` is a localized hashable string (#CSGO_Type_Knife / #Type_Hands / #Type_CustomPlayer) that drives knife/glove/agent classification; get_model_name() feeds the item-schema walker.",
        instance_rva: None,
        instance_note: "node value in CEconItemSchema.m_sortItemDefMap",
        fields: &[
            EField { name: "m_pKvItem",      offset: 0x008, ty: "void*",    note: "keyvalues item block" },
            EField { name: "m_iDefinitionIndex", offset: 0x010, ty: "uint16", note: "definition index — >=500 knife range (CSGO_Type_Knife), 5028/5029 default gloves" },
            EField { name: "m_iItemRarity",  offset: 0x037, ty: "uint8",   note: "item rarity (0=default, 5=gold ...)" },
            EField { name: "m_szItemBaseName", offset: 0x0A0, ty: "char*", note: "localized base-name token" },
            EField { name: "m_szItemType",   offset: 0x0B0, ty: "char*",    note: "item type token (#CSGO_Type_Knife, #Type_Hands, #Type_CustomPlayer, weapon classes)" },
            EField { name: "m_szItemDesc",   offset: 0x0C0, ty: "char*",    note: "item description" },
            EField { name: "m_pModelName",   offset: 0x148, ty: "const char*", note: "get_model_name() — model path used for T/CT agent + knife/glove classification" },
            EField { name: "m_pSimpleWeaponName", offset: 0x230, ty: "const char*", note: "get_simple_weapon_name() — e.g. weapon_ak47" },
            EField { name: "m_pWeaponName",  offset: 0x248, ty: "const char*", note: "get_weapon_name()" },
            EField { name: "m_pItemName",    offset: 0x260, ty: "const char*", note: "get_item_name() — stem used to match paint kits via default_generated/<stem>_<kit>_light_png.vtex_c" },
            EField { name: "m_pViewModel",   offset: 0x348, ty: "const char*", note: "get_view_model()" },
        ],
        functions: &[],
    },
    EStruct {
        name: "CPaintKit",
        module: "client.dll",
        desc: "A paint kit / finish inside CEconItemSchema.m_paintKits. m_name is the finish stem (e.g. fade_ak47) matched against default_generated item textures to pair finishes with items.",
        instance_rva: None,
        instance_note: "node value in CEconItemSchema.m_paintKits",
        fields: &[
            EField { name: "m_id",           offset: 0x000, ty: "int",       note: "paint kit id" },
            EField { name: "m_name",         offset: 0x008, ty: "const char*", note: "finish name token" },
            EField { name: "m_descriptionString", offset: 0x010, ty: "const char*", note: "legacy description string" },
            EField { name: "m_descriptionTag", offset: 0x018, ty: "const char*", note: "description localization tag (used for display name)" },
            EField { name: "m_rarity",       offset: 0x048, ty: "int",       note: "rarity for phase suffix / sort (emerald/ruby/etc.)" },
        ],
        functions: &[],
    },
];

/// Structured JSON of every engine struct.
pub fn render_json(build: Option<u32>) -> String {
    let structs: Vec<_> = ENGINE_STRUCTS
        .iter()
        .map(|s| {
            json!({
                "name": s.name,
                "module": s.module,
                "desc": s.desc,
                "instance_rva": s.instance_rva.map(|r| format!("0x{:X}", r)),
                "instance": s.instance_note,
                "fields": s.fields.iter().map(|f| json!({
                    "name": f.name,
                    "offset": format!("0x{:X}", f.offset),
                    "type": f.ty,
                    "note": f.note,
                })).collect::<Vec<_>>(),
                "functions": s.functions.iter().map(|fn_| json!({
                    "name": fn_.name,
                    "rva": format!("0x{:X}", fn_.rva),
                })).collect::<Vec<_>>(),
            })
        })
        .collect();

    serde_json::to_string_pretty(&json!({
        "build_number": build,
        "note": "Non-schema client struct layouts, reverse-engineered from client.dll. Offsets drift between builds.",
        "struct_count": ENGINE_STRUCTS.len(),
        "structs": structs,
    }))
    .unwrap_or_else(|_| "{}".into())
}

/// Generate a drop-in C++ header for a single struct (offset constants + notes).
pub fn render_header(s: &EStruct, build: Option<u32>) -> String {
    let mut out = String::new();
    let guard = s.name.to_ascii_uppercase();
    out.push_str(&format!(
        "// {}.h  ·  CS2{}  ·  cs2-sdk.com\n",
        lower(s.name),
        build.map(|b| format!(" build {b}")).unwrap_or_default()
    ));
    out.push_str(&format!("// {}\n", s.desc));
    out.push_str("// Reverse-engineered from ");
    out.push_str(s.module);
    out.push_str("; offsets drift between builds — re-verify after a CS2 update.\n");
    out.push_str(&format!("#pragma once\n#include <cstdint>\n\nnamespace {} {{\n", s.name));

    if let Some(rva) = s.instance_rva {
        out.push_str(&format!(
            "\n// instance:  {}\ninline constexpr std::ptrdiff_t kInstance_rva = 0x{:X};\n",
            s.instance_note, rva
        ));
    } else {
        out.push_str(&format!("\n// instance:  {}\n", s.instance_note));
    }
    for fn_ in s.functions {
        out.push_str(&format!(
            "inline constexpr std::ptrdiff_t k{}_rva = 0x{:X};\n",
            fn_.name, fn_.rva
        ));
    }

    out.push_str("\n// --- fields ---\n");
    let w = s.fields.iter().map(|f| f.name.len()).max().unwrap_or(0);
    for f in s.fields {
        out.push_str(&format!(
            "inline constexpr std::ptrdiff_t {:<w$} = 0x{:<4X}; // {} — {}\n",
            f.name, f.offset, f.ty, f.note,
            w = w
        ));
    }
    out.push_str(&format!("}} // namespace {}\n", s.name));
    let _ = guard;
    out
}

fn lower(s: &str) -> String {
    s.to_ascii_lowercase()
}
