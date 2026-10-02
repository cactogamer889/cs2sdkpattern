//! Curated **engine struct** layouts — non-schema client structs and protobuf
//! message definitions recovered from libprotobuf reflection tables. The
//! protobuf structs carry `_has_bits_` at +0x10 (proto2 optional tracking) and
//! follow `#pragma pack(1)` with exact padding. Offsets are reverse-engineered
//! from client.dll and emitted as `engine/engine_structs.json` plus a drop-in
//! `.h` per struct.
//!
//! These are hand-curated *field* constants (like `verified_features`), not
//! read from live memory — struct layouts aren't values. Function and
//! instance *addresses*, however, are resolved from this run's pattern pass
//! by pattern name at emit time (never hardcoded): a miss emits
//! `null` / `// … did not resolve`, never a stale constant.

use serde_json::json;

pub struct EField {
    pub name: &'static str,
    pub offset: u32,
    pub ty: &'static str,
    pub note: &'static str,
}
pub struct EFunc {
    pub name: &'static str,
    /// Pattern-database entry resolved from this run's pattern pass **by
    /// name** (upstream practice — never a hardcoded RVA). `None` = the
    /// database carries no pattern for this function yet.
    pub pattern: Option<&'static str>,
}
pub struct EStruct {
    pub name: &'static str,
    pub module: &'static str,
    pub desc: &'static str,
    /// `sizeof` when hand-verified (emitted as `"0x98"`-style hex, or `null`
    /// when unknown).
    pub size: Option<u32>,
    /// Pattern-database entry whose resolved RVA identifies the instance /
    /// owning global, resolved from this run's pattern pass. `None` = no
    /// database pattern covers it.
    pub instance_pattern: Option<&'static str>,
    pub instance_note: &'static str,
    pub fields: &'static [EField],
    pub functions: &'static [EFunc],
}

// ───────────────────────────────────────────────────────────────────
//  Helper: all protobuf messages share a 0x10-byte common header
//  (_InternalMetadata + arena). has_bits_ sits at +0x10 for proto2
//  messages; proto3 messages have no has_bits.
// ───────────────────────────────────────────────────────────────────

/// Offset of the has_bits_ word inside any proto2 message.
const HB: u32 = 0x10;
/// Size of the common protobuf message header (metadata + arena pointer).
const HDR: u32 = 0x18;

pub const ENGINE_STRUCTS: &[EStruct] = &[
    // ═══════════════════════════════════════════════════════════════
    //  A. Protobuf base types (shared across all CS2 network messages)
    // ═══════════════════════════════════════════════════════════════
    EStruct {
        name: "CMsgVector",
        size: Some(0x28),
        module: "protobuf",
        desc: "Generic 3D vector protobuf message. Base type used by shoot positions, world offsets, and many CS2 network messages. has-bit i: *(uint32_t*)((char*)msg + 0x10) & (1u << i)",
        instance_pattern: None,
        instance_note: "embedded in many network messages",
        fields: &[
            EField {
                name: "x",
                offset: HDR,
                ty: "float",
                note: "has-bit 0",
            },
            EField {
                name: "y",
                offset: HDR + 4,
                ty: "float",
                note: "has-bit 1",
            },
            EField {
                name: "z",
                offset: HDR + 8,
                ty: "float",
                note: "has-bit 2",
            },
            EField {
                name: "w",
                offset: HDR + 12,
                ty: "float",
                note: "has-bit 3",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CMsgVector2D",
        size: None,
        module: "protobuf",
        desc: "2D vector protobuf message. Has x/y fields.",
        instance_pattern: None,
        instance_note: "embedded in protobuf messages",
        fields: &[
            EField {
                name: "x",
                offset: HDR,
                ty: "float",
                note: "has-bit 0",
            },
            EField {
                name: "y",
                offset: HDR + 4,
                ty: "float",
                note: "has-bit 1",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CMsgQAngle",
        size: Some(0x28),
        module: "protobuf",
        desc: "Quaternion angle (pitch/yaw/roll) protobuf message. Primary view-angle transport in CBaseUserCmdPB and CSGOInputHistoryEntryPB.",
        instance_pattern: None,
        instance_note: "embedded in CBaseUserCmdPB.viewangles, CSGOInputHistoryEntryPB.view_angles",
        fields: &[
            EField {
                name: "x",
                offset: HDR,
                ty: "float",
                note: "has-bit 0 — pitch",
            },
            EField {
                name: "y",
                offset: HDR + 4,
                ty: "float",
                note: "has-bit 1 — yaw",
            },
            EField {
                name: "z",
                offset: HDR + 8,
                ty: "float",
                note: "has-bit 2 — roll",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CMsgQuaternion",
        size: None,
        module: "protobuf",
        desc: "Quaternion protobuf message (x, y, z, w). Used in CMsgTransform.",
        instance_pattern: None,
        instance_note: "embedded in CMsgTransform.orientation",
        fields: &[
            EField {
                name: "x",
                offset: HDR,
                ty: "float",
                note: "has-bit 0",
            },
            EField {
                name: "y",
                offset: HDR + 4,
                ty: "float",
                note: "has-bit 1",
            },
            EField {
                name: "z",
                offset: HDR + 8,
                ty: "float",
                note: "has-bit 2",
            },
            EField {
                name: "w",
                offset: HDR + 12,
                ty: "float",
                note: "has-bit 3",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CMsgTransform",
        size: None,
        module: "protobuf",
        desc: "Position + orientation + scale transform protobuf message.",
        instance_pattern: None,
        instance_note: "embedded in spawn group load messages",
        fields: &[
            EField {
                name: "position",
                offset: HDR,
                ty: "CMsgVector*",
                note: "has-bit 0",
            },
            EField {
                name: "orientation",
                offset: HDR + 8,
                ty: "CMsgQuaternion*",
                note: "has-bit 1",
            },
            EField {
                name: "scale",
                offset: HDR + 16,
                ty: "float",
                note: "has-bit 2",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CMsgRGBA",
        size: None,
        module: "protobuf",
        desc: "RGBA color protobuf message (4× int32). Used in CNETMsg_DebugOverlay.",
        instance_pattern: None,
        instance_note: "embedded in CNETMsg_DebugOverlay.colors",
        fields: &[
            EField {
                name: "r",
                offset: HDR,
                ty: "int32",
                note: "has-bit 0",
            },
            EField {
                name: "g",
                offset: HDR + 4,
                ty: "int32",
                note: "has-bit 1",
            },
            EField {
                name: "b",
                offset: HDR + 8,
                ty: "int32",
                note: "has-bit 2",
            },
            EField {
                name: "a",
                offset: HDR + 12,
                ty: "int32",
                note: "has-bit 3",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CMsgPlayerInfo",
        size: None,
        module: "protobuf",
        desc: "Player identity protobuf message. Carries name, xuid, steamid, userid, fakeplayer, ishltv.",
        instance_pattern: None,
        instance_note: "embedded in CSVCMsg_CmdKeyValues / game event lists",
        fields: &[
            EField {
                name: "name",
                offset: HDR,
                ty: "string_t*",
                note: "has-bit 0 — string",
            },
            EField {
                name: "xuid",
                offset: HDR + 8,
                ty: "uint64",
                note: "has-bit 1 — fixed64",
            },
            EField {
                name: "steamid",
                offset: HDR + 16,
                ty: "uint64",
                note: "has-bit 2 — fixed64",
            },
            EField {
                name: "userid",
                offset: HDR + 24,
                ty: "int32",
                note: "has-bit 3 — int32",
            },
            EField {
                name: "fakeplayer",
                offset: HDR + 28,
                ty: "bool",
                note: "has-bit 4 — bool",
            },
            EField {
                name: "ishltv",
                offset: HDR + 29,
                ty: "bool",
                note: "has-bit 5 — bool",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CEntityMsg",
        size: None,
        module: "protobuf",
        desc: "Base entity message — carries a target_entity handle.",
        instance_pattern: None,
        instance_note: "base of entity-targeted protobuf messages",
        fields: &[EField {
            name: "target_entity",
            offset: HDR,
            ty: "uint32",
            note: "has-bit 0 — uint32",
        }],
        functions: &[],
    },
    // ─────────────────────────────────────────────────────────────
    //  B. CMsg_CVars + CMsg_CVars.CVar (SetConVar payload)
    // ─────────────────────────────────────────────────────────────
    EStruct {
        name: "CMsg_CVars",
        size: None,
        module: "protobuf",
        desc: "Container of console-variable key/value pairs. Carried by CNETMsg_SetConVar.",
        instance_pattern: None,
        instance_note: "CNETMsg_SetConVar.convars → +0x18",
        fields: &[EField {
            name: "cvars",
            offset: HDR,
            ty: "RepeatedPtrField<CMsg_CVars.CVar>",
            note: "has-bit 0",
        }],
        functions: &[],
    },
    EStruct {
        name: "CMsg_CVars_CVar",
        size: None,
        module: "protobuf",
        desc: "Single console variable name/value pair inside CMsg_CVars.cvars. No has-bits (proto3 sub-message).",
        instance_pattern: None,
        instance_note: "element of CMsg_CVars.cvars",
        fields: &[EField {
            name: "name",
            offset: 0x10,
            ty: "string_t*",
            note: "string — no has-bit",
        }],
        functions: &[],
    },
    // ═══════════════════════════════════════════════════════════════
    //  C. CNETMsg_* — Network-layer messages (client → server, server → client)
    // ═══════════════════════════════════════════════════════════════
    EStruct {
        name: "CNETMsg_NOP",
        size: None,
        module: "protobuf",
        desc: "No-operation network message. Empty — just the 0x18 common header.",
        instance_pattern: None,
        instance_note: "no fields",
        fields: &[],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_SplitScreenUser",
        size: None,
        module: "protobuf",
        desc: "Split-screen user notification. Tells which local slot a subsequent message applies to.",
        instance_pattern: None,
        instance_note: "sent when splitscreen context changes",
        fields: &[EField {
            name: "slot",
            offset: HDR,
            ty: "int32",
            note: "has-bit 0 — slot index",
        }],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_Tick",
        size: None,
        module: "protobuf",
        desc: "Server tick synchronization message. The most frequent network message — carries tick number, host timing stats, and HLTV replay state.",
        instance_pattern: None,
        instance_note: "received every server tick",
        fields: &[
            EField {
                name: "tick",
                offset: HDR,
                ty: "uint32",
                note: "has-bit 1 — server tick",
            },
            EField {
                name: "host_computationtime",
                offset: HDR + 8,
                ty: "uint32",
                note: "has-bit 2",
            },
            EField {
                name: "host_computationtime_std_deviation",
                offset: HDR + 12,
                ty: "uint32",
                note: "has-bit 3",
            },
            EField {
                name: "legacy_host_loss",
                offset: HDR + 16,
                ty: "uint32",
                note: "has-bit 4",
            },
            EField {
                name: "host_unfiltered_frametime",
                offset: HDR + 20,
                ty: "uint32",
                note: "has-bit 5",
            },
            EField {
                name: "hltv_replay_flags",
                offset: HDR + 24,
                ty: "uint32",
                note: "has-bit 6",
            },
            EField {
                name: "expected_long_tick",
                offset: HDR + 28,
                ty: "uint32",
                note: "has-bit 7",
            },
            EField {
                name: "expected_long_tick_reason",
                offset: HDR,
                ty: "string_t*",
                note: "has-bit 0 — string",
            },
            EField {
                name: "host_frame_dropped_pct_x10",
                offset: HDR + 32,
                ty: "uint32",
                note: "has-bit 8",
            },
            EField {
                name: "host_frame_irregular_arrival_pct_x10",
                offset: HDR + 36,
                ty: "uint32",
                note: "has-bit 9",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_StringCmd",
        size: None,
        module: "protobuf",
        desc: "Raw console command string sent from client to server. Carries the command text and an optional prediction sync value.",
        instance_pattern: None,
        instance_note: "client sends when executing +forward, say, etc.",
        fields: &[
            EField {
                name: "command",
                offset: HDR,
                ty: "string_t*",
                note: "has-bit 0 — string",
            },
            EField {
                name: "prediction_sync",
                offset: HDR + 8,
                ty: "uint32",
                note: "has-bit 1",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_SetConVar",
        size: None,
        module: "protobuf",
        desc: "Console-variable replication message. Wraps a CMsg_CVars carrying all convar changes.",
        instance_pattern: None,
        instance_note: "carries CMsg_CVars",
        fields: &[EField {
            name: "convars",
            offset: HDR,
            ty: "CMsg_CVars*",
            note: "has-bit 0 — message",
        }],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_SignonState",
        size: None,
        module: "protobuf",
        desc: "Signon/connection state notification from server. Tracks which of the 7 SignonState_t phases the client is in, plus map name, player count, and addons.",
        instance_pattern: None,
        instance_note: "server sends on connection state changes",
        fields: &[
            EField {
                name: "players_networkids",
                offset: HDR,
                ty: "RepeatedPtrField<string_t>",
                note: "repeated string — no has-bit",
            },
            EField {
                name: "map_name",
                offset: HDR + 24,
                ty: "string_t*",
                note: "has-bit 0 — string",
            },
            EField {
                name: "addons",
                offset: HDR + 32,
                ty: "string_t*",
                note: "has-bit 1 — string",
            },
            EField {
                name: "signon_state",
                offset: HDR + 40,
                ty: "int32",
                note: "has-bit 2 — enum SignonState_t (0=NONE..6=FULL)",
            },
            EField {
                name: "spawn_count",
                offset: HDR + 44,
                ty: "uint32",
                note: "has-bit 3",
            },
            EField {
                name: "num_server_players",
                offset: HDR + 48,
                ty: "uint32",
                note: "has-bit 4",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_SpawnGroup_Load",
        size: None,
        module: "protobuf",
        desc: "Spawn-group load message from server. Carries world name, entity filter, manifest, and world offset transform for loading a map or map segment.",
        instance_pattern: None,
        instance_note: "server sends during map load",
        fields: &[
            EField {
                name: "worldname",
                offset: HDR,
                ty: "string_t*",
                note: "has-bit 0 — string",
            },
            EField {
                name: "entitylumpname",
                offset: HDR + 8,
                ty: "string_t*",
                note: "has-bit 1 — string",
            },
            EField {
                name: "entityfiltername",
                offset: HDR + 16,
                ty: "string_t*",
                note: "has-bit 2 — string",
            },
            EField {
                name: "spawngroupmanifest",
                offset: HDR + 24,
                ty: "string_t*",
                note: "has-bit 3 — bytes",
            },
            EField {
                name: "localnamefixup",
                offset: HDR + 32,
                ty: "string_t*",
                note: "has-bit 4 — string",
            },
            EField {
                name: "parentnamefixup",
                offset: HDR + 40,
                ty: "string_t*",
                note: "has-bit 5 — string",
            },
            EField {
                name: "savegamefilename",
                offset: HDR + 48,
                ty: "string_t*",
                note: "has-bit 6 — string",
            },
            EField {
                name: "worldgroupname",
                offset: HDR + 56,
                ty: "string_t*",
                note: "has-bit 7 — string",
            },
            EField {
                name: "world_offset_pos",
                offset: HDR + 64,
                ty: "CMsgVector*",
                note: "has-bit 8 — message",
            },
            EField {
                name: "world_offset_angle",
                offset: HDR + 72,
                ty: "CMsgQAngle*",
                note: "has-bit 9 — message",
            },
            EField {
                name: "spawngrouphandle",
                offset: HDR + 80,
                ty: "uint32",
                note: "has-bit 10",
            },
            EField {
                name: "spawngroupownerhandle",
                offset: HDR + 84,
                ty: "uint32",
                note: "has-bit 11",
            },
            EField {
                name: "flags",
                offset: HDR + 88,
                ty: "uint32",
                note: "has-bit 12 — SpawnGroupFlags_t",
            },
            EField {
                name: "tickcount",
                offset: HDR + 92,
                ty: "int32",
                note: "has-bit 13",
            },
            EField {
                name: "manifestloadpriority",
                offset: HDR + 96,
                ty: "int32",
                note: "has-bit 14",
            },
            EField {
                name: "worldgroupid",
                offset: HDR + 100,
                ty: "uint32",
                note: "has-bit 15",
            },
            EField {
                name: "manifestincomplete",
                offset: HDR + 104,
                ty: "bool",
                note: "has-bit 16",
            },
            EField {
                name: "leveltransition",
                offset: HDR + 105,
                ty: "bool",
                note: "has-bit 17",
            },
            EField {
                name: "creationsequence",
                offset: HDR + 108,
                ty: "uint32",
                note: "has-bit 18",
            },
            EField {
                name: "spawngroupparenthandle",
                offset: HDR + 112,
                ty: "uint32",
                note: "has-bit 19",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_SpawnGroup_ManifestUpdate",
        size: None,
        module: "protobuf",
        desc: "Spawn-group manifest update. Sends incremental manifest bytes and handle.",
        instance_pattern: None,
        instance_note: "server sends during streaming",
        fields: &[
            EField {
                name: "spawngroupmanifest",
                offset: HDR,
                ty: "string_t*",
                note: "has-bit 0 — bytes",
            },
            EField {
                name: "spawngrouphandle",
                offset: HDR + 8,
                ty: "uint32",
                note: "has-bit 1",
            },
            EField {
                name: "manifestincomplete",
                offset: HDR + 12,
                ty: "bool",
                note: "has-bit 2",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_SpawnGroup_SetCreationTick",
        size: None,
        module: "protobuf",
        desc: "Spawn-group creation tick assignment.",
        instance_pattern: None,
        instance_note: "server sends after load",
        fields: &[
            EField {
                name: "spawngrouphandle",
                offset: HDR,
                ty: "uint32",
                note: "has-bit 0",
            },
            EField {
                name: "tickcount",
                offset: HDR + 4,
                ty: "int32",
                note: "has-bit 1",
            },
            EField {
                name: "creationsequence",
                offset: HDR + 8,
                ty: "uint32",
                note: "has-bit 2",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_SpawnGroup_Unload",
        size: None,
        module: "protobuf",
        desc: "Spawn-group unload notification.",
        instance_pattern: None,
        instance_note: "server sends on group unload",
        fields: &[
            EField {
                name: "spawngrouphandle",
                offset: HDR,
                ty: "uint32",
                note: "has-bit 0",
            },
            EField {
                name: "flags",
                offset: HDR + 4,
                ty: "uint32",
                note: "has-bit 1",
            },
            EField {
                name: "tickcount",
                offset: HDR + 8,
                ty: "int32",
                note: "has-bit 2",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_SpawnGroup_LoadCompleted",
        size: None,
        module: "protobuf",
        desc: "Spawn-group load completion acknowledgment.",
        instance_pattern: None,
        instance_note: "server sends when load finishes",
        fields: &[EField {
            name: "spawngrouphandle",
            offset: HDR,
            ty: "uint32",
            note: "has-bit 0",
        }],
        functions: &[],
    },
    EStruct {
        name: "CNETMsg_DebugOverlay",
        size: None,
        module: "protobuf",
        desc: "Debug overlay message carrying vectors, colors, dimensions, times, bools, uint64s, and strings for server-side debug drawing.",
        instance_pattern: None,
        instance_note: "server sends for debug rendering",
        fields: &[
            EField {
                name: "vectors",
                offset: HDR,
                ty: "RepeatedPtrField<CMsgVector>",
                note: "repeated message — no has-bit",
            },
            EField {
                name: "colors",
                offset: HDR + 24,
                ty: "RepeatedPtrField<CMsgRGBA>",
                note: "repeated message — no has-bit",
            },
            EField {
                name: "dimensions",
                offset: HDR + 48,
                ty: "RepeatedField<float>",
                note: "repeated float — no has-bit",
            },
            EField {
                name: "times",
                offset: HDR + 72,
                ty: "RepeatedField<float>",
                note: "repeated float — no has-bit",
            },
            EField {
                name: "bools",
                offset: HDR + 96,
                ty: "RepeatedField<bool>",
                note: "repeated bool — no has-bit",
            },
            EField {
                name: "uint64s",
                offset: HDR + 120,
                ty: "RepeatedField<uint64>",
                note: "repeated uint64 — no has-bit",
            },
            EField {
                name: "strings",
                offset: HDR + 144,
                ty: "RepeatedPtrField<string_t>",
                note: "repeated string — no has-bit",
            },
            EField {
                name: "etype",
                offset: HDR + 168,
                ty: "int32",
                note: "has-bit 0",
            },
        ],
        functions: &[],
    },
    // ═══════════════════════════════════════════════════════════════
    //  D. CSVCMsg_* — Server-to-client game messages
    // ═══════════════════════════════════════════════════════════════
    EStruct {
        name: "CSVCMsg_GameEvent",
        size: None,
        module: "protobuf",
        desc: "Single game event from server. Carries eventid, event_name, and a repeated list of key/value pairs.",
        instance_pattern: None,
        instance_note: "server sends for game events (player_death, round_start, ...)",
        fields: &[
            EField {
                name: "eventid",
                offset: HDR,
                ty: "int32",
                note: "has-bit 0",
            },
            EField {
                name: "event_name",
                offset: HDR + 8,
                ty: "string_t*",
                note: "has-bit 1 — string",
            },
            EField {
                name: "keys",
                offset: HDR + 16,
                ty: "RepeatedPtrField<CSVCMsg_GameEvent_key_t>",
                note: "has-bit 2 — repeated message",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CSVCMsg_GameEvent_key_t",
        size: None,
        module: "protobuf",
        desc: "Key/value pair inside CSVCMsg_GameEvent.keys. Tagged union: type field selects which val_* is active.",
        instance_pattern: None,
        instance_note: "element of CSVCMsg_GameEvent.keys",
        fields: &[
            EField {
                name: "type",
                offset: HDR + 32,
                ty: "int32",
                note: "has-bit 0 — value type tag",
            },
            EField {
                name: "val_string",
                offset: HDR + 40,
                ty: "string_t*",
                note: "has-bit 1 — string",
            },
            EField {
                name: "val_float",
                offset: 0x18,
                ty: "float",
                note: "no has-bit — float value",
            },
            EField {
                name: "val_long",
                offset: 0x00,
                ty: "int32",
                note: "has-bit 16 — int32 value (union start)",
            },
            EField {
                name: "val_short",
                offset: 0x01,
                ty: "int32",
                note: "has-bit 8 — short value",
            },
            EField {
                name: "val_bool",
                offset: 0x10,
                ty: "bool",
                note: "no has-bit",
            },
            EField {
                name: "val_uint64",
                offset: 0x08,
                ty: "uint64",
                note: "no has-bit",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CSVCMsgList_GameEvents",
        size: None,
        module: "protobuf",
        desc: "Batch of game events with per-event tick stamps.",
        instance_pattern: None,
        instance_note: "used in snapshot batching",
        fields: &[EField {
            name: "events",
            offset: HDR + 8,
            ty: "RepeatedPtrField<CSVCMsgList_GameEvents.event_t>",
            note: "has-bit 1 — repeated message",
        }],
        functions: &[],
    },
    EStruct {
        name: "CSVCMsg_GameSessionConfiguration",
        size: None,
        module: "protobuf",
        desc: "Game session configuration from server. Carries hostname, map name, gamemode, tick interval, player limits, and flags (multiplayer, headless, background, transition).",
        instance_pattern: None,
        instance_note: "server sends during connection setup",
        fields: &[
            EField {
                name: "hostname",
                offset: HDR,
                ty: "string_t*",
                note: "has-bit 0 — string",
            },
            EField {
                name: "savegamename",
                offset: HDR + 8,
                ty: "string_t*",
                note: "has-bit 1 — string",
            },
            EField {
                name: "s1_mapname",
                offset: HDR + 16,
                ty: "string_t*",
                note: "has-bit 2 — string",
            },
            EField {
                name: "gamemode",
                offset: HDR + 24,
                ty: "string_t*",
                note: "has-bit 3 — string",
            },
            EField {
                name: "server_ip_address",
                offset: HDR + 32,
                ty: "string_t*",
                note: "has-bit 4 — string",
            },
            EField {
                name: "data",
                offset: HDR + 40,
                ty: "string_t*",
                note: "has-bit 5 — bytes",
            },
            EField {
                name: "landmarkname",
                offset: HDR + 48,
                ty: "string_t*",
                note: "has-bit 6 — string",
            },
            EField {
                name: "no_steam_server",
                offset: HDR + 56,
                ty: "bool",
                note: "has-bit 7",
            },
            EField {
                name: "is_multiplayer",
                offset: HDR + 64,
                ty: "bool",
                note: "has-bit 8",
            },
            EField {
                name: "is_loadsavegame",
                offset: HDR + 65,
                ty: "bool",
                note: "has-bit 9",
            },
            EField {
                name: "is_background_map",
                offset: HDR + 66,
                ty: "bool",
                note: "has-bit 10",
            },
            EField {
                name: "is_headless",
                offset: HDR + 67,
                ty: "bool",
                note: "has-bit 11",
            },
            EField {
                name: "min_client_limit",
                offset: HDR + 68,
                ty: "uint32",
                note: "has-bit 12",
            },
            EField {
                name: "max_client_limit",
                offset: HDR + 72,
                ty: "uint32",
                note: "has-bit 13",
            },
            EField {
                name: "max_clients",
                offset: HDR + 76,
                ty: "uint32",
                note: "has-bit 14",
            },
            EField {
                name: "tick_interval",
                offset: HDR + 80,
                ty: "uint32",
                note: "has-bit 15 — fixed32",
            },
            EField {
                name: "is_localonly",
                offset: HDR + 84,
                ty: "bool",
                note: "has-bit 16",
            },
            EField {
                name: "is_transition",
                offset: HDR + 85,
                ty: "bool",
                note: "has-bit 17",
            },
            EField {
                name: "previouslevel",
                offset: HDR + 86,
                ty: "string_t*",
                note: "has-bit 18 — string",
            },
        ],
        functions: &[],
    },
    // ═══════════════════════════════════════════════════════════════
    //  E. User-command protobuf chain (the core input pipeline)
    // ═══════════════════════════════════════════════════════════════
    EStruct {
        name: "CInButtonStatePB",
        size: Some(0x30),
        module: "protobuf",
        desc: "Protobuf mirror of the native button state inside CBaseUserCmdPB. Three 64-bit masks: buttonstate1 (down), buttonstate2 (queued-down), buttonstate3 (queued-change). Kept in sync by the subtick recorder.",
        instance_pattern: None,
        instance_note: "CBaseUserCmdPB.buttons_pb (+0x38) — POINTER to heap CInButtonStatePB (alloc 0x30), NOT inline",
        fields: &[
            EField {
                name: "buttonstate1",
                offset: HDR,
                ty: "uint64",
                note: "has-bit 0 — currently down mask",
            },
            EField {
                name: "buttonstate2",
                offset: HDR + 8,
                ty: "uint64",
                note: "has-bit 1 — queued-down mask",
            },
            EField {
                name: "buttonstate3",
                offset: HDR + 16,
                ty: "uint64",
                note: "has-bit 2 — queued-change mask",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CSubtickMoveStep",
        size: Some(0x38),
        module: "protobuf",
        desc: "One subtick move step in CBaseUserCmdPB.subtick_moves (arena-backed RepeatedPtrField). Records a single button-edge + fractional server time + optional analog/view deltas so the server can re-simulate precisely.",
        instance_pattern: None,
        instance_note: "element of CBaseUserCmdPB.subtick_moves (+0x18) — sizeof 0x38",
        fields: &[
            EField {
                name: "button",
                offset: HDR,
                ty: "uint64",
                note: "has-bit 0 — button whose edge",
            },
            EField {
                name: "pressed",
                offset: HDR + 8,
                ty: "bool",
                note: "has-bit 1 — true=press, false=release",
            },
            EField {
                name: "when",
                offset: HDR + 12,
                ty: "float",
                note: "has-bit 2 — fractional server time",
            },
            EField {
                name: "analog_forward_delta",
                offset: HDR + 16,
                ty: "float",
                note: "has-bit 3 — analog forward delta",
            },
            EField {
                name: "analog_left_delta",
                offset: HDR + 20,
                ty: "float",
                note: "has-bit 4 — analog left delta",
            },
            EField {
                name: "pitch_delta",
                offset: HDR + 24,
                ty: "float",
                note: "has-bit 5",
            },
            EField {
                name: "yaw_delta",
                offset: HDR + 28,
                ty: "float",
                note: "has-bit 6",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CBaseUserCmdExecutionNotes",
        size: None,
        module: "protobuf",
        desc: "Execution notes attached to CBaseUserCmdPB when the command is ignored or filtered.",
        instance_pattern: None,
        instance_note: "CBaseUserCmdPB.execution_notes (+0x48)",
        fields: &[EField {
            name: "ignored_reason",
            offset: HDR,
            ty: "string_t*",
            note: "has-bit 0 — string",
        }],
        functions: &[],
    },
    EStruct {
        name: "CBaseUserCmdPB",
        size: Some(0x88),
        module: "protobuf",
        desc: "Base protobuf user command — carries the subtick move-step list, buttons protobuf, viewangles, and all input scalars (forwardmove, leftmove, upmove, impulse, weaponselect, mousedx/dy). The central struct in CS2's input pipeline. sizeof = 0x88.",
        instance_pattern: None,
        instance_note: "CUserCmdBasePB.base (+0x18), CSGOUserCmdPB.base (+0x30)",
        fields: &[
            EField {
                name: "subtick_moves",
                offset: HDR,
                ty: "RepeatedPtrField<CSubtickMoveStep>",
                note: "no has-bit — repeated message",
            },
            EField {
                name: "move_crc",
                offset: HDR + 24,
                ty: "string_t*",
                note: "has-bit 0 — bytes",
            },
            EField {
                name: "buttons_pb",
                offset: HDR + 32,
                ty: "CInButtonStatePB*",
                note: "has-bit 1 — POINTER (alloc 0x30, vftable 0x181B24F18) — NOT inline",
            },
            EField {
                name: "viewangles",
                offset: HDR + 40,
                ty: "CMsgQAngle*",
                note: "has-bit 2 — message (copy via sub_1806796C0)",
            },
            EField {
                name: "execution_notes",
                offset: HDR + 48,
                ty: "CBaseUserCmdExecutionNotes*",
                note: "has-bit 3 — message",
            },
            EField {
                name: "legacy_command_number",
                offset: HDR + 56,
                ty: "int32",
                note: "has-bit 4",
            },
            EField {
                name: "client_tick",
                offset: HDR + 60,
                ty: "int32",
                note: "has-bit 5",
            },
            EField {
                name: "forwardmove",
                offset: HDR + 64,
                ty: "float",
                note: "has-bit 6 (CreateMove sub_180B649E0: movss [rax+58h])",
            },
            EField {
                name: "leftmove",
                offset: HDR + 68,
                ty: "float",
                note: "has-bit 7 — side move; field is named leftmove",
            },
            EField {
                name: "upmove",
                offset: HDR + 72,
                ty: "float",
                note: "has-bit 8",
            },
            EField {
                name: "impulse",
                offset: HDR + 76,
                ty: "int32",
                note: "has-bit 9 (movzx byte from 0x182554A50)",
            },
            EField {
                name: "weaponselect",
                offset: HDR + 80,
                ty: "int32",
                note: "has-bit 10",
            },
            EField {
                name: "random_seed",
                offset: HDR + 84,
                ty: "int32",
                note: "has-bit 11 (written after MD5_PseudoRandom)",
            },
            EField {
                name: "mousedx",
                offset: HDR + 88,
                ty: "int32",
                note: "has-bit 12",
            },
            EField {
                name: "mousedy",
                offset: HDR + 92,
                ty: "int32",
                note: "has-bit 13",
            },
            EField {
                name: "pawn_entity_handle",
                offset: HDR + 96,
                ty: "uint32",
                note: "has-bit 14",
            },
            EField {
                name: "consumed_server_angle_changes",
                offset: HDR + 100,
                ty: "uint32",
                note: "has-bit 15",
            },
            EField {
                name: "cmd_flags",
                offset: HDR + 104,
                ty: "int32",
                note: "has-bit 16",
            },
            EField {
                name: "prediction_offset_ticks_x256",
                offset: HDR + 108,
                ty: "uint32",
                note: "has-bit 17 (bit-packed store)",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CUserCmdBasePB",
        size: None,
        module: "protobuf",
        desc: "Wrapper that holds a pointer to CBaseUserCmdPB. The outermost user-command envelope before CSGOUserCmdPB adds CS2-specific fields.",
        instance_pattern: None,
        instance_note: "protobuf envelope — sizeof 0x20",
        fields: &[EField {
            name: "base",
            offset: HDR,
            ty: "CBaseUserCmdPB*",
            note: "has-bit 0 — message pointer",
        }],
        functions: &[],
    },
    EStruct {
        name: "CSGOInterpolationInfoPB",
        size: Some(0x28),
        module: "protobuf",
        desc: "Server-side interpolation info. Carries source/destination ticks and interpolation fraction.",
        instance_pattern: None,
        instance_note: "embedded in CSGOInputHistoryEntryPB.sv_interp0/1, player_interp",
        fields: &[
            EField {
                name: "frac",
                offset: HDR,
                ty: "float",
                note: "has-bit 0",
            },
            EField {
                name: "src_tick",
                offset: HDR + 4,
                ty: "int32",
                note: "has-bit 1",
            },
            EField {
                name: "dst_tick",
                offset: HDR + 8,
                ty: "int32",
                note: "has-bit 2",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CSGOInterpolationInfoPB_CL",
        size: None,
        module: "protobuf",
        desc: "Client-side interpolation info. Carries only the interpolation fraction (no tick pair — client derives ticks from render state).",
        instance_pattern: None,
        instance_note: "embedded in CSGOInputHistoryEntryPB.cl_interp",
        fields: &[EField {
            name: "frac",
            offset: HDR,
            ty: "float",
            note: "has-bit 0",
        }],
        functions: &[],
    },
    EStruct {
        name: "CSGOInputHistoryEntryPB",
        size: Some(0x78),
        module: "protobuf",
        desc: "One input history entry in CSGOUserCmdPB.input_history. Records the view angle, shoot position, target positions for aimbot validation, render/player tick timing, and interpolation state. sizeof = 0x78.",
        instance_pattern: None,
        instance_note: "element of CSGOUserCmdPB.input_history — arena-backed RepeatedPtrField",
        fields: &[
            EField {
                name: "view_angles",
                offset: HDR,
                ty: "CMsgQAngle*",
                note: "has-bit 0 — message",
            },
            EField {
                name: "cl_interp",
                offset: HDR + 8,
                ty: "CSGOInterpolationInfoPB_CL*",
                note: "has-bit 1 — message",
            },
            EField {
                name: "sv_interp0",
                offset: HDR + 16,
                ty: "CSGOInterpolationInfoPB*",
                note: "has-bit 2 — message",
            },
            EField {
                name: "sv_interp1",
                offset: HDR + 24,
                ty: "CSGOInterpolationInfoPB*",
                note: "has-bit 3 — message",
            },
            EField {
                name: "player_interp",
                offset: HDR + 32,
                ty: "CSGOInterpolationInfoPB*",
                note: "has-bit 4 — message",
            },
            EField {
                name: "shoot_position",
                offset: HDR + 40,
                ty: "CMsgVector*",
                note: "has-bit 5 — message (origin for aimbot)",
            },
            EField {
                name: "target_head_pos_check",
                offset: HDR + 48,
                ty: "CMsgVector*",
                note: "has-bit 6 — message (head pos check)",
            },
            EField {
                name: "target_abs_pos_check",
                offset: HDR + 56,
                ty: "CMsgVector*",
                note: "has-bit 7 — message (abs pos check)",
            },
            EField {
                name: "target_abs_ang_check",
                offset: HDR + 64,
                ty: "CMsgQAngle*",
                note: "has-bit 8 — message (abs ang check)",
            },
            EField {
                name: "render_tick_count",
                offset: HDR + 72,
                ty: "int32",
                note: "has-bit 9",
            },
            EField {
                name: "render_tick_fraction",
                offset: HDR + 76,
                ty: "float",
                note: "has-bit 10",
            },
            EField {
                name: "player_tick_count",
                offset: HDR + 80,
                ty: "int32",
                note: "has-bit 11",
            },
            EField {
                name: "player_tick_fraction",
                offset: HDR + 84,
                ty: "float",
                note: "has-bit 12",
            },
            EField {
                name: "frame_number",
                offset: HDR + 88,
                ty: "int32",
                note: "has-bit 13",
            },
            EField {
                name: "target_ent_index",
                offset: HDR + 92,
                ty: "int32",
                note: "has-bit 14",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CSGOUserCmdPB",
        size: Some(0x48),
        module: "protobuf",
        desc: "The top-level CS2 protobuf user command. Contains an input_history repeated field (CSGOInputHistoryEntryPB), a pointer to CBaseUserCmdPB (base), left_hand_desired, attack history indices, and prediction flags. sizeof = 0x48. This is the canonical protobuf user command in CS2's vectorized subtick pipeline.",
        instance_pattern: None,
        instance_note: "embedded in CUserCmd at +0x70 via the protobuf path",
        fields: &[
            EField {
                name: "input_history",
                offset: HDR,
                ty: "RepeatedPtrField<CSGOInputHistoryEntryPB>",
                note: "no has-bit — repeated message",
            },
            EField {
                name: "base",
                offset: HDR + 24,
                ty: "CBaseUserCmdPB*",
                note: "has-bit 0 — message pointer",
            },
            EField {
                name: "left_hand_desired",
                offset: HDR + 32,
                ty: "bool",
                note: "has-bit 1",
            },
            EField {
                name: "is_predicting_body_shot_fx",
                offset: HDR + 33,
                ty: "bool",
                note: "has-bit 2",
            },
            EField {
                name: "is_predicting_head_shot_fx",
                offset: HDR + 34,
                ty: "bool",
                note: "has-bit 3",
            },
            EField {
                name: "is_predicting_kill_ragdolls",
                offset: HDR + 35,
                ty: "bool",
                note: "has-bit 4",
            },
            EField {
                name: "attack1_start_history_index",
                offset: HDR + 36,
                ty: "int32",
                note: "has-bit 5",
            },
            EField {
                name: "attack2_start_history_index",
                offset: HDR + 40,
                ty: "int32",
                note: "has-bit 6",
            },
        ],
        functions: &[],
    },
    // ═══════════════════════════════════════════════════════════════
    //  F. Non-protobuf engine structs (hand-reversed, offsets drift)
    // ═══════════════════════════════════════════════════════════════
    EStruct {
        name: "CCSGOInput",
        size: None,
        module: "client.dll",
        desc: "Client input singleton — turns raw mouse/keyboard state into the per-tick CUserCmd sent to the server. Not a schema (networked) class.",
        instance_pattern: Some("pCSGOInput"),
        instance_note: "(CCSGOInput*)(client.dll + 0x23BA790) — static object embedded at this RVA; the init routine (sub_1800EA030) constructs it in place and its vtable is written to qword_1823BA790",
        fields: &[
            EField {
                name: "vtable",
                offset: 0x000,
                ty: "void**",
                note: "CCSGOInput vftable",
            },
            EField {
                name: "m_pButtons",
                offset: 0x020,
                ty: "kbutton*[]",
                note: "registered in_* commands (in_forward, in_jump, ...)",
            },
            EField {
                name: "m_flForwardMove",
                offset: 0x260,
                ty: "float",
                note: "forward move for current cmd",
            },
            EField {
                name: "m_flLeftMove",
                offset: 0x264,
                ty: "float",
                note: "left move for current cmd",
            },
            EField {
                name: "m_flMouseDX",
                offset: 0x26C,
                ty: "int32",
                note: "accumulated raw mouse delta X",
            },
            EField {
                name: "m_angSubtickMoveAngle",
                offset: 0x270,
                ty: "QAngle",
                note: "per-subtick move-direction source",
            },
            EField {
                name: "m_angViewHistory",
                offset: 0x288,
                ty: "QAngle",
                note: "previous / interpolated view-angle history",
            },
            EField {
                name: "m_angViewAngles",
                offset: 0x688,
                ty: "QAngle",
                note: "current command view angles — pitch 0x688 / yaw 0x68C / roll 0x690; mouse delta is added into yaw here each frame",
            },
            EField {
                name: "m_mouseAccumHistory",
                offset: 0x6F8,
                ty: "struct",
                note: "input-delta smoothing sub-object {int count; void* samples; ...}",
            },
            EField {
                name: "m_nTargetEntityIndex",
                offset: 0x5D8,
                ty: "int32",
                note: "target entity index for this input frame",
            },
            EField {
                name: "m_nCommandNumber",
                offset: 0xB50,
                ty: "int",
                note: "command / sequence number (add 0x18*slot for splitscreen)",
            },
            EField {
                name: "m_pUserCmds",
                offset: 0xB58,
                ty: "CUserCmd*",
                note: "ring buffer base, 1088-byte entries (add 0x18*slot for splitscreen)",
            },
        ],
        // vtable slots (relative to *off_181AFE570): 5=CreateMove, 23=MouseInputEnabled, 76=EnableCursor
        functions: &[
            EFunc {
                name: "CreateMove",
                pattern: Some("CreateMove"),
            },
            EFunc {
                name: "CreateMove_vtable5",
                pattern: None,
            },
            EFunc {
                name: "MouseInputEnabled_vtable23",
                pattern: None,
            },
            EFunc {
                name: "EnableCursor_vtable76",
                pattern: None,
            },
            EFunc {
                name: "GetViewAngles",
                pattern: Some("GetViewAngles"),
            },
            EFunc {
                name: "SetViewAngles",
                pattern: Some("SetViewAngles"),
            },
            EFunc {
                name: "GetUserCmd",
                pattern: None,
            },
        ],
    },
    EStruct {
        name: "CUserCmd",
        size: Some(0x440),
        module: "client.dll",
        desc: "One entry in CCSGOInput's per-command ring buffer (1088 bytes / 0x440 each) — the resolved view angle + button masks CreateMove writes each tick. This is the client working buffer, not the networked protobuf.",
        instance_pattern: None,
        instance_note: "CCSGOInput.m_pUserCmds[i]  (base at CCSGOInput+0xB58, stride 1088)",
        fields: &[
            EField {
                name: "m_nButtons",
                offset: 0x000,
                ty: "uint64",
                note: "pressed (down) button mask",
            },
            EField {
                name: "m_nButtonsQueuedDown",
                offset: 0x008,
                ty: "uint64",
                note: "bits forced DOWN this cmd (subtick)",
            },
            EField {
                name: "m_nButtonsQueuedChange",
                offset: 0x010,
                ty: "uint64",
                note: "bits that CHANGED this cmd (subtick gate)",
            },
            EField {
                name: "m_angViewAngles",
                offset: 0x018,
                ty: "QAngle",
                note: "clamped view angle for this cmd — pitch 0x18 / yaw 0x1C / roll 0x20",
            },
            EField {
                name: "m_nSubtickCount",
                offset: 0x02C,
                ty: "int",
                note: "subtick move-step count",
            },
            EField {
                name: "m_pSubtickData",
                offset: 0x030,
                ty: "void*",
                note: "subtick move-step data",
            },
            EField {
                name: "m_flMouseDX",
                offset: 0x430,
                ty: "float",
                note: "raw mouse-delta X (accumulated)",
            },
            EField {
                name: "m_flMouseDY",
                offset: 0x434,
                ty: "float",
                note: "raw mouse-delta Y",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CViewSetup",
        size: None,
        module: "client.dll",
        desc: "The camera/view description filled each frame (fov, world origin, view angles). Written by OverrideView; read by the renderer. Not a schema class.",
        instance_pattern: None,
        instance_note: "received by OverrideView (client.dll + 0xC987F0) in rdx",
        fields: &[
            EField {
                name: "m_flFov",
                offset: 0x498,
                ty: "float",
                note: "field of view",
            },
            EField {
                name: "m_vecOrigin",
                offset: 0x4A0,
                ty: "Vector",
                note: "world eye origin — x 0x4A0 / y 0x4A4 / z 0x4A8",
            },
            EField {
                name: "m_angViewAngles",
                offset: 0x4B8,
                ty: "QAngle",
                note: "view angles — pitch 0x4B8 / yaw 0x4BC / roll 0x4C0",
            },
        ],
        functions: &[EFunc {
            name: "OverrideView",
            pattern: Some("OverrideView"),
        }],
    },
    EStruct {
        name: "CNetworkGameClient",
        size: None,
        module: "engine2.dll",
        desc: "Client-side network state singleton (engine2) — connection signon state, tick bookkeeping, local player slot, background-map flag. Not a schema class.",
        instance_pattern: Some("pNetworkGameClient"),
        instance_note: "(CNetworkGameClient*)(engine2.dll + 0x90D490) — resolved by the dwNetworkGameClient signature; also reachable via NetworkSystemService",
        fields: &[
            EField {
                name: "m_pLocalPlayer",
                offset: 0x0F8,
                ty: "CPlayerSlot",
                note: "local player slot index",
            },
            EField {
                name: "m_bIsBackgroundMap",
                offset: 0x171,
                ty: "bool",
                note: "true while in a background (community) map",
            },
            EField {
                name: "m_nSignOnState",
                offset: 0x230,
                ty: "int",
                note: "CSignOnState — 0 none, 1 challenge, 2 connected, 3 new, 4 prespawn, 5 spawn, 6 full",
            },
            EField {
                name: "m_nMaxClients",
                offset: 0x240,
                ty: "int",
                note: "server max player count",
            },
            EField {
                name: "m_nServerTickCount",
                offset: 0x24C,
                ty: "int",
                note: "server-side current tick (same as deltaTick field base)",
            },
            EField {
                name: "m_nDeltaTick",
                offset: 0x24C,
                ty: "int",
                note: "delta/base tick for incoming snapshots",
            },
            EField {
                name: "m_nClientTickCount",
                offset: 0x378,
                ty: "int",
                note: "client-side predicted tick",
            },
        ],
        functions: &[
            EFunc {
                name: "ClientSidePredict",
                pattern: Some("ClientSidePredict"),
            },
            EFunc {
                name: "ProcessTick",
                pattern: Some("CNetworkGameClient_ProcessTick"),
            },
            EFunc {
                name: "SetSignonState",
                pattern: Some("Engine_NetworkGameClient_SetSignonState"),
            },
            EFunc {
                name: "SendMoveInternal",
                pattern: None,
            },
        ],
    },
    EStruct {
        name: "CConVar",
        size: None,
        module: "tier0.dll",
        desc: "A registered console variable (tier0). Header of the CUtlTSHash<CConVar> registry; value union at +0x58 holds the current typed value (float / int / bool / string pointer).",
        instance_pattern: Some("pCvarRegistry"),
        instance_note: "(ICvar*)(tier0.dll + 0x3A44F0) — the VEngineCvar007 interface object; Find() walks registry entries",
        fields: &[
            EField {
                name: "szName",
                offset: 0x000,
                ty: "const char*",
                note: "convar name",
            },
            EField {
                name: "m_pDefaultValue",
                offset: 0x008,
                ty: "CVValue_t*",
                note: "default value pointer",
            },
            EField {
                name: "szDescription",
                offset: 0x020,
                ty: "const char*",
                note: "description string",
            },
            EField {
                name: "nType",
                offset: 0x028,
                ty: "EConVarType",
                note: "EConVarType enum (short)",
            },
            EField {
                name: "nRegistered",
                offset: 0x02C,
                ty: "uint32",
                note: "registration sequence",
            },
            EField {
                name: "nFlags",
                offset: 0x030,
                ty: "uint32",
                note: "FCVAR_* flags (FCVAR_HIDDEN bit 4, FCVAR_CHEAT bit 14)",
            },
            EField {
                name: "value",
                offset: 0x058,
                ty: "CVValue_t",
                note: "current value union — read float at 0x58 for numeric convars",
            },
        ],
        functions: &[EFunc {
            name: "Find",
            pattern: None,
        }],
    },
    EStruct {
        name: "CCSPlayer_MovementServices",
        size: None,
        module: "client.dll",
        desc: "Per-player movement services (CCSPlayer_MovementServices). Holds input button state, duck, ladder, jump/stamina and ground/move vectors. Not a schema singleton — read via CBasePlayerPawn + m_pMovementServices.",
        instance_pattern: None,
        instance_note: "CBasePlayerPawn.m_pMovementServices (schema CPlayerPawnComponent + 0x38 m_pOuter)",
        fields: &[
            EField {
                name: "m_pOuter",
                offset: 0x038,
                ty: "CBasePlayerPawn*",
                note: "owning pawn",
            },
            EField {
                name: "m_nImpulse",
                offset: 0x048,
                ty: "uint32",
                note: "impulse command",
            },
            EField {
                name: "m_nButtons",
                offset: 0x050,
                ty: "CInButtonState",
                note: "down/pressed/released button masks",
            },
            EField {
                name: "m_nQueuedButtonDownMask",
                offset: 0x070,
                ty: "uint64",
                note: "queued subtick button-down mask",
            },
            EField {
                name: "m_nQueuedButtonChangeMask",
                offset: 0x078,
                ty: "uint64",
                note: "queued subtick button-change mask",
            },
            EField {
                name: "m_nButtonDoublePressed",
                offset: 0x080,
                ty: "uint64",
                note: "double-press mask",
            },
            EField {
                name: "m_nLastCommandNumberProcessed",
                offset: 0x190,
                ty: "uint32",
                note: "last processed command number",
            },
            EField {
                name: "m_flCmdForwardMove",
                offset: 0x1B0,
                ty: "float",
                note: "forward move for current cmd",
            },
            EField {
                name: "m_flCmdLeftMove",
                offset: 0x1B4,
                ty: "float",
                note: "left move for current cmd",
            },
            EField {
                name: "m_vecLastMovementImpulses",
                offset: 0x1E0,
                ty: "Vector",
                note: "last movement impulse",
            },
            EField {
                name: "m_AnimationState",
                offset: 0x310,
                ty: "CCSPlayerAnimationState*",
                note: "animation state pointer",
            },
            EField {
                name: "m_bDucked",
                offset: 0x408,
                ty: "bool",
                note: "ducking",
            },
            EField {
                name: "m_flDuckAmount",
                offset: 0x40C,
                ty: "float",
                note: "duck progress",
            },
            EField {
                name: "m_flDuckSpeed",
                offset: 0x410,
                ty: "float",
                note: "duck speed",
            },
            EField {
                name: "m_flStamina",
                offset: 0x69C,
                ty: "float",
                note: "stamina",
            },
            EField {
                name: "m_nLastJumpTick",
                offset: 0x708,
                ty: "uint32",
                note: "last jump tick",
            },
            EField {
                name: "m_flLastJumpFrac",
                offset: 0x70C,
                ty: "float",
                note: "last jump fraction",
            },
            EField {
                name: "m_vecForward",
                offset: 0x65C,
                ty: "Vector",
                note: "forward vector",
            },
            EField {
                name: "m_vecLeft",
                offset: 0x668,
                ty: "Vector",
                note: "left vector",
            },
            EField {
                name: "m_vecUp",
                offset: 0x674,
                ty: "Vector",
                note: "up vector",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CInButtonState",
        size: Some(0x20),
        module: "client.dll",
        desc: "Triple-mask button state used by CUserCmd (m_button_state). Three 64-bit masks encode down / queued-down / queued-change so subtick macros know press vs hold vs release.",
        instance_pattern: None,
        instance_note: "embedded in CUserCmd at +0x70 (after the CSGOUserCmdPB) and in CCSPlayer_MovementServices.m_nButtons",
        fields: &[
            EField {
                name: "vtable",
                offset: 0x000,
                ty: "void**",
                note: "CInButtonState vftable",
            },
            EField {
                name: "m_button_state",
                offset: 0x008,
                ty: "uint64",
                note: "currently down mask (IN_ATTACK=1, IN_JUMP=2, IN_DUCK=4, ...)",
            },
            EField {
                name: "m_button_state2",
                offset: 0x010,
                ty: "uint64",
                note: "queued-down mask (pressed this command)",
            },
            EField {
                name: "m_button_state3",
                offset: 0x018,
                ty: "uint64",
                note: "queued-change mask (edge transitions, subtick gate)",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CEconItemSystem",
        size: None,
        module: "client.dll",
        desc: "Economy item system singleton. Reached from CCSource2Client the same way skinchangers do; obscures the global item definition & paint-kit schemas.",
        instance_pattern: None,
        instance_note: "CCSource2Client::GetEconItemSystem() — vtable slot 128 in the blegacyatt SDK",
        fields: &[EField {
            name: "m_ptrItemSchema",
            offset: 0x008,
            ty: "CEconItemSchema*",
            note: "GetEconItemSchema(): reads the schema pointer at +0x8",
        }],
        functions: &[EFunc {
            name: "GetEconItemSchema",
            pattern: None,
        }],
    },
    EStruct {
        name: "CEconItemSchema",
        size: None,
        module: "client.dll",
        desc: "Static definition of all economy items: the sorted item-definition map (every weapon/knife/glove/agent) and the paint-kit map used to enumerate finishes without a live entity. Offsets from the blegacyatt SDK.",
        instance_pattern: None,
        instance_note: "CEconItemSystem::GetEconItemSchema() return; maps are CUtlMap red-black trees",
        fields: &[
            EField {
                name: "m_sortItemDefMap",
                offset: 0x0F8,
                ty: "CUtlMap<defidx,CEconItemDefinition*>",
                note: "get_sorted_item_definition_map() — all item definitions",
            },
            EField {
                name: "m_paintKits",
                offset: 0x2F0,
                ty: "CUtlMap<int,CPaintKit*>",
                note: "get_paint_kits() — every paint kit / finish",
            },
            EField {
                name: "m_musicKits",
                offset: 0x4D0,
                ty: "CUtlMap<int,CMusicKit*>",
                note: "get_music_kits()",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CEconItemDefinition",
        size: None,
        module: "client.dll",
        desc: "One item definition from CEconItemSchema's sorted map. `item_type` is a localized hashable string (#CSGO_Type_Knife / #Type_Hands / #Type_CustomPlayer) that drives knife/glove/agent classification; get_model_name() feeds the item-schema walker.",
        instance_pattern: None,
        instance_note: "node value in CEconItemSchema.m_sortItemDefMap",
        fields: &[
            EField {
                name: "m_pKvItem",
                offset: 0x008,
                ty: "void*",
                note: "keyvalues item block",
            },
            EField {
                name: "m_iDefinitionIndex",
                offset: 0x010,
                ty: "uint16",
                note: "definition index — >=500 knife range (CSGO_Type_Knife), 5028/5029 default gloves",
            },
            EField {
                name: "m_iItemRarity",
                offset: 0x037,
                ty: "uint8",
                note: "item rarity (0=default, 5=gold ...)",
            },
            EField {
                name: "m_szItemBaseName",
                offset: 0x0A0,
                ty: "char*",
                note: "localized base-name token",
            },
            EField {
                name: "m_szItemType",
                offset: 0x0B0,
                ty: "char*",
                note: "item type token (#CSGO_Type_Knife, #Type_Hands, #Type_CustomPlayer, weapon classes)",
            },
            EField {
                name: "m_szItemDesc",
                offset: 0x0C0,
                ty: "char*",
                note: "item description",
            },
            EField {
                name: "m_pModelName",
                offset: 0x148,
                ty: "const char*",
                note: "get_model_name() — model path used for T/CT agent + knife/glove classification",
            },
            EField {
                name: "m_pSimpleWeaponName",
                offset: 0x230,
                ty: "const char*",
                note: "get_simple_weapon_name() — e.g. weapon_ak47",
            },
            EField {
                name: "m_pWeaponName",
                offset: 0x248,
                ty: "const char*",
                note: "get_weapon_name()",
            },
            EField {
                name: "m_pItemName",
                offset: 0x260,
                ty: "const char*",
                note: "get_item_name() — stem used to match paint kits via default_generated/<stem>_<kit>_light_png.vtex_c",
            },
            EField {
                name: "m_pViewModel",
                offset: 0x348,
                ty: "const char*",
                note: "get_view_model()",
            },
        ],
        functions: &[],
    },
    EStruct {
        name: "CPaintKit",
        size: None,
        module: "client.dll",
        desc: "A paint kit / finish inside CEconItemSchema.m_paintKits. m_name is the finish stem (e.g. fade_ak47) matched against default_generated item textures to pair finishes with items.",
        instance_pattern: None,
        instance_note: "node value in CEconItemSchema.m_paintKits",
        fields: &[
            EField {
                name: "m_id",
                offset: 0x000,
                ty: "int",
                note: "paint kit id",
            },
            EField {
                name: "m_name",
                offset: 0x008,
                ty: "const char*",
                note: "finish name token",
            },
            EField {
                name: "m_descriptionString",
                offset: 0x010,
                ty: "const char*",
                note: "legacy description string",
            },
            EField {
                name: "m_descriptionTag",
                offset: 0x018,
                ty: "const char*",
                note: "description localization tag (used for display name)",
            },
            EField {
                name: "m_rarity",
                offset: 0x048,
                ty: "int",
                note: "rarity for phase suffix / sort (emerald/ruby/etc.)",
            },
        ],
        functions: &[],
    },
];

/// Resolve a Pattern-database name (or alias) against this run's pattern
/// pass. `None` = the pattern did not resolve (or the pass was skipped) —
/// callers emit `null` / `did not resolve` comments, never a stale constant.
fn resolve_rva(hits: &[crate::patterns::PatternHit], pattern: &str) -> Option<u64> {
    hits.iter()
        .find(|hit| {
            hit.found
                && (hit.name == pattern
                    || hit.aliases.iter().any(|alias| alias.as_str() == pattern))
        })
        .and_then(|hit| hit.rva)
}

/// Structured JSON of every engine struct.
///
/// Function/instance addresses are resolved from **this run's pattern pass**
/// by pattern name (never a hardcoded RVA): a miss emits `"rva": null`
/// alongside the looked-up `"pattern"` string so consumers can see what was
/// attempted. `size` is the hand-verified `sizeof` as a hex string
/// (`"0x98"`), or `null` when unknown.
pub fn render_json(build: Option<u32>, hits: &[crate::patterns::PatternHit]) -> String {
    let structs: Vec<_> = ENGINE_STRUCTS
        .iter()
        .map(|s| {
            json!({
                "name": s.name,
                "module": s.module,
                "desc": s.desc,
                "size": s.size.map(|size| format!("0x{size:X}")),
                "instance_rva": s.instance_pattern
                    .and_then(|pattern| resolve_rva(hits, pattern))
                    .map(|rva| format!("0x{rva:X}")),
                "instance_pattern": s.instance_pattern,
                "instance": s.instance_note,
                "fields": s.fields.iter().map(|f| json!({
                    "name": f.name,
                    "offset": format!("0x{:X}", f.offset),
                    "type": f.ty,
                    "note": f.note,
                })).collect::<Vec<_>>(),
                "functions": s.functions.iter().map(|fn_| json!({
                    "name": fn_.name,
                    "rva": fn_.pattern
                        .and_then(|pattern| resolve_rva(hits, pattern))
                        .map(|rva| format!("0x{rva:X}")),
                    "pattern": fn_.pattern,
                })).collect::<Vec<_>>(),
            })
        })
        .collect();

    serde_json::to_string_pretty(&json!({
        "build_number": build,
        "note": "Non-schema client struct layouts + protobuf message definitions, reverse-engineered from client.dll. Offsets drift between builds.",
        "struct_count": ENGINE_STRUCTS.len(),
        "structs": structs,
    }))
    .unwrap_or_else(|_| "{}".into())
}

/// Generate a drop-in C++ header for a single struct (offset constants +
/// notes). Function/instance RVAs resolve from this run's pattern pass by
/// pattern name; a miss emits a `// … did not resolve` comment instead of a
/// stale constant.
pub fn render_header(
    s: &EStruct,
    build: Option<u32>,
    hits: &[crate::patterns::PatternHit],
) -> String {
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
    out.push_str(&format!(
        "#pragma once\n#include <cstddef>\n#include <cstdint>\n\nnamespace {} {{\n",
        s.name
    ));
    if let Some(size) = s.size {
        out.push_str(&format!(
            "\ninline constexpr std::size_t kSize = 0x{size:X};\n"
        ));
    }

    out.push_str(&format!("\n// instance:  {}\n", s.instance_note));
    if let Some(pattern) = s.instance_pattern {
        match resolve_rva(hits, pattern) {
            Some(rva) => out.push_str(&format!(
                "inline constexpr std::ptrdiff_t kInstance_rva = 0x{rva:X}; // pattern {pattern}\n"
            )),
            None => out.push_str(&format!(
                "// kInstance_rva: pattern {pattern} did not resolve in this dump\n"
            )),
        }
    }
    for fn_ in s.functions {
        match fn_.pattern {
            Some(pattern) => match resolve_rva(hits, pattern) {
                Some(rva) => out.push_str(&format!(
                    "inline constexpr std::ptrdiff_t k{}_rva = 0x{rva:X}; // pattern {pattern}\n",
                    fn_.name
                )),
                None => out.push_str(&format!(
                    "// k{}_rva: pattern {pattern} did not resolve in this dump\n",
                    fn_.name
                )),
            },
            None => out.push_str(&format!(
                "// k{}_rva unresolved (no pattern in database)\n",
                fn_.name
            )),
        }
    }

    out.push_str("\n// --- fields ---\n");
    let w = s.fields.iter().map(|f| f.name.len()).max().unwrap_or(0);
    for f in s.fields {
        out.push_str(&format!(
            "inline constexpr std::ptrdiff_t {:<w$} = 0x{:<4X}; // {} — {}\n",
            f.name,
            f.offset,
            f.ty,
            f.note,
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

#[cfg(test)]
mod tests {
    use super::*;
    use crate::patterns::PatternHit;

    fn hit(name: &str, rva: Option<u64>) -> PatternHit {
        PatternHit {
            name: name.to_string(),
            found: rva.is_some(),
            rva,
            ..PatternHit::default()
        }
    }

    fn struct_json(hits: &[PatternHit], name: &str) -> serde_json::Value {
        let json: serde_json::Value =
            serde_json::from_str(&render_json(Some(14184), hits)).expect("valid json");
        json["structs"]
            .as_array()
            .expect("structs array")
            .iter()
            .find(|s| s["name"] == name)
            .unwrap_or_else(|| panic!("struct {name} missing"))
            .clone()
    }

    fn function_json<'a>(s: &'a serde_json::Value, name: &str) -> &'a serde_json::Value {
        s["functions"]
            .as_array()
            .expect("functions array")
            .iter()
            .find(|f| f["name"] == name)
            .unwrap_or_else(|| panic!("function {name} missing"))
    }

    #[test]
    fn resolves_instance_and_function_rvas_from_pattern_hits() {
        let hits = vec![
            hit("pCSGOInput", Some(0x23BA790)),
            hit("CreateMove", Some(0xB1FB80)),
            hit("GetViewAngles", Some(0xAD5CA0)),
        ];

        let ccsgo = struct_json(&hits, "CCSGOInput");
        assert_eq!(ccsgo["instance_pattern"], "pCSGOInput");
        assert_eq!(ccsgo["instance_rva"], "0x23BA790");

        let create_move = function_json(&ccsgo, "CreateMove");
        assert_eq!(create_move["pattern"], "CreateMove");
        assert_eq!(create_move["rva"], "0xB1FB80");
        assert_eq!(function_json(&ccsgo, "GetViewAngles")["rva"], "0xAD5CA0");

        // `size`: hex string when hand-verified, null when unknown.
        assert_eq!(ccsgo["size"], serde_json::Value::Null);
        assert_eq!(struct_json(&hits, "CUserCmd")["size"], "0x440");
        assert_eq!(struct_json(&hits, "CInButtonStatePB")["size"], "0x30");
    }

    #[test]
    fn unresolved_patterns_emit_null_rva_not_stale_constants() {
        // Failed hit and skipped pattern pass both resolve to null rva.
        let failed = vec![hit("pCSGOInput", None), hit("CreateMove", None)];
        let ccsgo = struct_json(&failed, "CCSGOInput");
        assert_eq!(ccsgo["instance_rva"], serde_json::Value::Null);
        let create_move = function_json(&ccsgo, "CreateMove");
        assert_eq!(create_move["rva"], serde_json::Value::Null);
        // The attempted lookup stays visible next to the null rva.
        assert_eq!(create_move["pattern"], "CreateMove");

        let empty = struct_json(&[], "CCSGOInput");
        assert_eq!(empty["instance_rva"], serde_json::Value::Null);
        assert_eq!(
            function_json(&empty, "CreateMove")["rva"],
            serde_json::Value::Null
        );
    }

    #[test]
    fn resolves_by_alias_name() {
        let mut aliased = hit("RealName", Some(0x1234));
        aliased.aliases = vec!["CreateMove".to_string()];
        let ccsgo = struct_json(&[aliased], "CCSGOInput");
        assert_eq!(function_json(&ccsgo, "CreateMove")["rva"], "0x1234");
    }

    #[test]
    fn header_documents_resolved_and_missed_patterns() {
        let s = ENGINE_STRUCTS
            .iter()
            .find(|s| s.name == "CCSGOInput")
            .expect("CCSGOInput table entry");

        let resolved = render_header(s, Some(14184), &[hit("pCSGOInput", Some(0x23BA790))]);
        assert!(resolved.contains("kInstance_rva = 0x23BA790; // pattern pCSGOInput"));
        assert!(
            resolved.contains(
                "// kGetViewAngles_rva: pattern GetViewAngles did not resolve in this dump"
            )
        );
        assert!(
            resolved.contains("// kCreateMove_vtable5_rva unresolved (no pattern in database)")
        );

        let missed = render_header(s, Some(14184), &[]);
        assert!(
            missed.contains("// kInstance_rva: pattern pCSGOInput did not resolve in this dump")
        );

        // Hand-verified size lands in the header too.
        let usercmd = ENGINE_STRUCTS
            .iter()
            .find(|s| s.name == "CUserCmd")
            .expect("CUserCmd table entry");
        let header = render_header(usercmd, Some(14184), &[]);
        assert!(header.contains("kSize = 0x440"));
    }
}
