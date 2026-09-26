# Reference study: scros22/cs2-universal-offsets (cs2-sdk / cs2-sdk.com)

Study of the upstream project for design borrowing. Read-only; our vtable/interface
data is untouched and its vtable approach must NOT be ported (described only).

## Fetch method + confidence

- No git clone. Files fetched via `web_fetch` / `Invoke-WebRequest` from
  `https://raw.githubusercontent.com/scros22/cs2-universal-offsets/main/<path>` and the
  tree via `https://api.github.com/repos/scros22/cs2-universal-offsets/git/trees/main?recursive=1`.
- **Opened and verified (HTTP 200):**
  `README.md`, `docs/README.md`, `docs/SIGNATURES.md`, `docs/Offsets.md`, `docs/Engine-Structs.md`,
  `docs/Protobufs.md`, `docs/Schemas.md`, `docs/Catalogues.md`, `docs/Interfaces-and-Vtables.md`,
  `docs/Status-and-Self-Healing.md`, `docs/Website.md`,
  `src/patterns/mod.rs`, `src/patterns/database.rs` (head + regex census), `src/patterns/writers.rs`,
  `src/patterns/offsets_writer.rs`, `src/analysis/schemas.rs`, `src/analysis/offsets.rs`,
  `src/analysis/weapons.rs`, `src/analysis/entities.rs`, `src/analysis/vtables.rs`,
  `src/analysis/interfaces.rs`, `src/analysis/protobufs.rs`, `src/analysis/schema_lookup.rs`,
  `src/output/engine_structs.rs`, `src/output/macros_base.hpp` (SCHEMA_FIELD region),
  `src/main.rs` (grep), `src/output/mod.rs` (grep), `include/engine/engine_structs.json`.
- **UNVERIFIED (not opened):** wiki HTML itself (the repo states `docs/` mirrors the wiki — used
  the mirror); `.github/docs/` **does not exist** in the tree (only `.github/workflows/build.yml`);
  `src/checks.rs` body (behaviour described only by `docs/Status-and-Self-Healing.md`);
  `tools/verify/{dbscan,genpat,heal}.py` sources (docs only); `include/schemas/schemas.json`
  (4.2 MB — shape taken from docs + the Rust `Class`/`Enum` structs); `include/patterns/patterns.json`
  body (shape from `docs/SIGNATURES.md`); `include/interfaces/interfaces.hpp` body (sample from docs);
  `discord-bot/*`; `docs/{API,Getting-Started,Output-Layout,FAQ,Changelog,Contributing,Discord-Bot}.md`.
- **Site/API backend code is NOT in this repository** (repo tree has no site/ dir; `docs/Website.md`
  says the site fronts the committed JSON). Anything about how `GET /api/netmessages` is computed is
  UNVERIFIED — only the documented contract below.
- Repo facts (our side) come from local reads of `src/patterns/*`, `src/analysis/*`,
  `src/output/*`, `site/public/viewer.html`.

## Patterns design

Database: `src/patterns/database.rs` — static `CS2_PATTERNS: &[Pattern]`, ~576–578 entries on
build 14184 (docs README: 578 entries, 577 resolve). Entry shape
(`src/patterns/mod.rs` `struct Pattern`): `name, module, needle, resolve, extra_off, prototype`.
Resolve kinds actually present (regex census): `NONE` (raw) 482, `REL32_1` 31, `RIPREL_3` 50,
`RIPREL_2` 5; `extra_off: 4` on exactly one entry (`ConvarGet`), `extra_off: 8` on one more.

- **`StringRef` is NOT implemented.** It appears only in doc comments
  (`src/patterns/mod.rs` header, `database.rs` header) and a defensive `resolve == "StringRef"`
  skip in `src/patterns/writers.rs`. `ResolveKind` has only `None / Rel32 {rel_off} / RipRel {rel_off}`,
  and no database entry uses a string needle. Treat as vestigial documentation.
- **How "found" is decided** (`src/patterns/mod.rs::scan_pattern`):
  1. Parse IDA needle (`?`/`??` = one-byte wildcard).
  2. Scan **`.text` first** with `find_all_pattern` (all matches); the **first** match is the anchor.
     No hit → fall back to `.rdata`, then to the **full image** (covers non-standard sections like
     client.dll `.PAGE`); in the fallbacks `matches` is forced to 1.
  3. `resolve()` → final RVA: `None`: `match + extra_off` (extra_off moves rva AND va together);
     `Rel32/RipRel`: `target = match + rel_off + 4 + int32(match+rel_off) + extra_off`
     (Rel32 = E8/E9 call/jmp target; RipRel = 48 8B/8D/89 05/0D data global).
  4. Any failure ⇒ `PatternHit::fail` (not published; counted in `missing`, named in the run log).
- **Match counting / ambiguity policy:** `matches = text_hits.len()` — raw match sites.
  `matches > 1` ⇒ ambiguous counter ⇒ run-log warning, and the release-gate check
  `patterns_unique` in `status.json` **fails the run (exit 1)** so an ambiguous pattern cannot be
  published (`docs/Status-and-Self-Healing.md`). Policy: every published pattern must match exactly
  once; ambiguous entries are fixed before release. **Ours differs:** we count *distinct resolved
  targets* for Rel32/RipRel (5 call sites of one function = 1 semantic match), only warn via
  `ui::ambiguous`, have an `ALLOW_MULTI` allowlist (currently empty), and no fail gate.
- **Alias folding** (`src/patterns/mod.rs::fold_aliases`): entries resolving to the same
  `(module_lowercase, rva)` are one function. Primary chosen by rank: not a variant suffix
  (`_v2/_v3/_raw/_E8/_caller/_legacy/_Client/_inv`) > class-qualified (`CClass_Method`) > longest >
  alphabetical; the rest become sorted, deduped `aliases`; a prototype carried only by an alias is
  promoted to the primary; **duplicate rows are dropped** (`retain`). `unique_functions` = found rows
  after folding. Additionally `scan_all` strips class prefixes for the published name
  (`CCSGOInput_CreateMove` → `CreateMove` via `display_name`) but **reverts to the full qualified
  name for every row when two entries would collide on the same short name**. **Ours differs:**
  `annotate_function_aliases` mirrors aliases onto *every* row and keeps all duplicates; no
  collision reversion.
- **`extra_off`:** per-entry constant applied inside `resolve()` (see above); docs: `ConvarGet`
  needle starts 4 bytes before its function, so `extra_off: 4`.
- **`bytes`:** `capture_prologue` — first **24 concrete bytes** at the resolved RVA, IDA-space-separated,
  only when RVA ∈ `.text`. Used by self-healing (below) as the previous-dump anchor.
- **`pattern_synth`:** `synthesize_pattern(mc, rva)` — try lengths `[16, 20, 24, 28, 32, 40, 48]`;
  `relocatable_mask` wildcards rel32 displacements of `E8`/`E9`, near `jcc` (`0F 8x`),
  REX.W RIP-relative ops (`8B/89/8D/03/0B/13/1B/23/2B/33/3B/85` + ModRM `mod=00 rm=101`),
  and plain `8B/89/8D` RIP-relative; `count_matches_capped(..., 2)` in `.text`; first length with
  exactly 1 match wins, otherwise longest attempt is emitted best-effort. Paste-safe for
  IDA/x64dbg/ReClass. (Our local copy is byte-identical in algorithm.)
- **Self-healing (v2.1.6+, ours has NONE):** `load_previous(include/patterns/patterns.json)` builds
  `PrevMap` (name + aliases → 24 prologue bytes + old rva). On `!found || matches > 1`,
  `heal()` searches those bytes in the new `.text`: exactly 1 hit **and** preceding byte ∈
  `{0xCC, 0xC3, 0x00}` ⇒ synthesize a fresh unique pattern there and publish it with
  `healed_from: <old pattern>`; `RipRel` globals cannot heal; `tools/verify/heal.py --apply`
  copies healed patterns back into the database (`src/patterns/mod.rs::load_previous/heal`,
  `docs/Status-and-Self-Healing.md`).
- **Verification loop (docs only):** every function entry checked against fresh IDA (function start +
  Hex-Rays prototype refresh + behaviour), cross-checked vs the a2x dumper on the same build;
  `tools/verify/dbscan.py` rescans the DB against DLLs on disk without a game process;
  `genpat.py` grows a pattern instruction-by-instruction (wildcarding displacements/immediates) until
  unique in `.text`.
- Emitters: `patterns.json` (`total_scanned, found, unique_functions, missing, modules, patterns[]`
  with `name/module/resolve/pattern/rva/va/prototype/bytes/pattern_synth/aliases/healed_from`),
  `patterns.hpp` (prefers `pattern_synth`, skips StringRef-without-synth, `// also known as:` alias
  comment) — `src/patterns/writers.rs`.

## Engine structs

- **Which structs (12 on build 14184):** `CCSGOInput`, `CUserCmd` (0x98), `CCSGOUserCmdPB` (0x48),
  `CBaseUserCmdPB` (0x88), `CSubtickMoveStep` (0x38), `CInButtonStatePB` (0x30),
  `CCSGOInputHistoryEntryPB` (0x78), `CSGOInterpolationInfoPB` (0x28), `CMsgQAngle` (0x28),
  `CMsgVector` (0x28), `CSwapChainDx11` (rendersystemdx11.dll, `m_pSwapChain` @ +0x170),
  `CViewSetup`. Rationale (`docs/Engine-Structs.md`): non-schema C++ types or protobuf impl types
  whose layout exists only in the generated parser; nothing in the process describes them, so each
  field is hand-confirmed in IDA + a working internal. The list grows one verified struct at a time.
- **Source of truth:** const table in `src/output/engine_structs.rs` — `EStruct { name, module, desc,
  size: Option<u32>, instance_pattern: Option<&'static str>, instance_note, fields: &[EField],
  functions: &[EFunc] }` with `EField { name, offset, ty, note }` and `EFunc { name, pattern }`.
  Every field carries a human `note` (what it is + how confirmed). Offsets are **hand-curated**
  there; **function and instance addresses are NOT hardcoded** — each names a database pattern and is
  resolved from the same run's pattern pass.
- **Derivation at emit time:** `src/output/mod.rs::write_engine_structs(out_dir, build_number,
  &report.hits)` (called from `src/main.rs` after the pattern pass) looks each `EFunc.pattern` /
  `instance_pattern` up in the `PatternHit` list by name; a miss emits
  `// k<X>_rva: pattern <Y> did not resolve in this dump` instead of a constant.
- **`engine/engine_structs.json` schema** (verified from `include/engine/engine_structs.json`):
  top level `{ build_number, note, struct_count, structs: [...] }`; per struct
  `{ name, module, desc, size: "0x98" | null, instance: "<how to reach an object>",
  instance_rva: "0x…" | null, fields: [ { name, offset: "0x688", type: "QAngle", note } ],
  functions: [ { name: "CreateMove", pattern: "<db name>", rva: "0xB65A70" } ] }`.
  All addresses are hex strings; keys sorted alphabetically within a struct (serde default).
- **Drop-in `.h` generation:** `engine_structs::render_header(s, build, hits)` →
  `include/engine/<name lowercased>.h` (`cusercmd.h`, …). Shape: banner comment
  (`// cusercmd.h - CS2 build 14184 - cs2-sdk.com`), `namespace <StructName> {`,
  `inline constexpr std::size_t kSize = 0x98;`, one
  `inline constexpr std::ptrdiff_t k<Fn>_rva = 0x…; // pattern <db name>` per resolved function,
  then column-aligned fields
  `inline constexpr std::ptrdiff_t m_field = 0xOFF; // <type> - <note>`.
  One header per struct, include-able alone. Writer loop: `src/output/mod.rs` (~line 257).
- **Ours vs upstream:** our `src/output/engine_structs.rs` ships **47 structs** (adds all
  `CNETMsg_*`/`CSVCMsg_*` messages, econ structs, `CNetworkGameClient`, `CConVar`, …) but hardcodes
  `EFunc { rva: Some(0x…) }` and `instance_rva: Some(0x…)` per struct and has no `size` field —
  the exact practice upstream removed.

## Offsets

Three kinds of resolved globals (`docs/Offsets.md`, `src/patterns/offsets_writer.rs`):

| kind | source | count (14184) |
|---|---|---|
| `global` | `src/analysis/offsets.rs` — pelite `pattern_map!` phf table per module (`finds_code`, callbacks chain derived values, e.g. `dwCSGOInput`→`dwViewAngles`, `dwPrediction`→`dwLocalPlayerPawn`); miss ⇒ `error!("outdated pattern")` + skip | 32 |
| `signature` | `riprel` entries of the pattern DB (a RIP-relative load inside a verified function) | 62 |
| `interface` | `src/analysis/interfaces.rs` — walk each module's `CreateInterface` export → `InterfaceReg` list → `resolve_rip(create_fn)`; opcode byte at `create_fn+1`: `0x8D` = lea (instance IS the object, `deref: false`) vs `0x8B` = mov (global pointer, `deref: true`) | 111 |

- **`offsets/offsets.json`** = only the `global` kind: `{ "client.dll": { "dwEntityList": "0x27130E8", … } }`,
  hex strings, **a2x-compatible**: same names, same patterns, same semantics as the a2x/cs2-dumper
  output, byte-for-byte shaped so old consumers and diffs keep working; values cross-checked against
  a2x's dump of the same build. A few entries are member offsets named `dwOwner_member`
  (`dwGameEntitySystem_highestEntityIndex`, `dwSensitivity_sensitivity`, `dwNetworkGameClient_*`, …).
- **`offsets/offsets_all.json`** = all three kinds tagged: top `{ note, count, modules }`,
  per module an array sorted case-insensitively by name of
  `{ name, hpp_name, rva, kind, [deref] }`. `deref` only on `kind: interface`.
- **a2x-compatible naming / `offsets.hpp`:** `render_offsets_hpp` merges all three sources into one
  `namespace offsets { <ns_short(module)> { constexpr ptrdiff_t <name> = 0x…; } }` tree —
  `ns_short` turns `client.dll`→`client` (cs2::offsets style; the module comment also documents the
  a2x stem `client_dll`), `clean_off_name` strips a leading `dw` (only when followed by uppercase)
  and trailing `_ptr`, `sanitise_ident` flattens `::` to `_`; the pattern-scan (`global`) pass is
  inserted first so canonical `dwXxx` wins name clashes, then `riprel` signature globals, then
  interfaces with a **`p` prefix when `needs_deref`** (the constant is the address of the pointer).
  The API resolves names with or without `dw`, by the hpp identifier, and `module/` pins a module;
  `offsets.json` mirrors the a2x block byte-for-byte.
- **Ours:** `src/patterns/offsets_writer.rs` already has the same three emitters
  (`render_offsets_hpp/json/all_json`) with the same kinds, `hpp_name`, `deref`, `p` prefix —
  no adoption needed here.

## Net messages (upstream)

**Upstream DOES publish a netmessage catalogue — but only through the site/API, not as a committed file.**

- Contract (`docs/Protobufs.md`, "Net messages"): `GET /api/netmessages` joins **the message ids the
  engine routes — `NET_Messages`, `SVC_Messages`, `CLC_Messages`, plus the user-message and
  entity-message schema enums (196 ids on build 14184), read from the schema enums** — to their
  names and, where the client holds one, to the protobuf layout from `protobufs.json`.
  Filters: `?group=SVC`, `?q=usercmd`. The site's **Net Messages** tab shows the same table
  ("Message id ↔ name ↔ protobuf, by group" — `docs/Website.md`).
- Fields per row: message id, group (NET/SVC/CLC/user/entity), name, and (when present) the
  protobuf message layout (size / fields with offset, field number, has-bit, type, label).
- **There is NO `netmessages.json` under `include/`** (full tree listing), and **no netmessage
  emitter in this repo's `src/`** (grep for `netmsg|NetMessage|NET_Messages` across `src/main.rs`,
  `src/output/mod.rs`, `src/checks.rs` finds only an unrelated comment). The join's implementation
  lives in the cs2-sdk.com API backend, which is **not in this repository — UNVERIFIED**; its two
  inputs (`schemas.json` enums and `protobufs.json`) are committed here.
- Protobuf layouts themselves come from `src/analysis/protobufs.rs`: parse libprotobuf
  `DescriptorTable` reflection (`FileDescriptorProto` blobs `0A <len> "<name>.proto"`, `MigrationSchema`,
  `offsets[]` header), fields kept in **declaration order** (not field-number order — verified against
  `CBaseUserCmdPB::_InternalParse`), modules `client/engine2/networksystem/server .dll`.
  Emitter: `#pragma pack(1)` structs with explicit `_pad`, `kSizeOf`, `kHasBits`, per-field
  `static_assert(offsetof(...))` in `protobufs.hpp`.
- **Ours:** the viewer's Net Messages tab is a protobuf browser (Messages segment from
  `protobufs.json` + Offsets segment from `offsets.json`); we do **not** build the id↔name↔protobuf
  join. Our `engine_structs.rs` instead hardcodes `CNETMsg_*`/`CSVCMsg_*` layouts as structs.

## Classes & schemas

- **Dump** (`src/analysis/schemas.rs`): walk `schemasystem.dll` type scopes → per class binding:
  `name`, `module_name`, `parent_name` (via `base_classes` chain), `size: u32`, `alignment: u8`,
  `metadata` (annotation names — `NetworkChangeCallback`, `NetworkVarNames{type_name}`, unknown),
  fields `{ name, type_name, offset: i32, metadata: Vec<String> }` (`MNetworkEnable`,
  `MPropertyDescription`, …); enums `{ name, alignment, size, members { name, value, metadata } }`.
  Unreadable classes/fields are skipped best-effort; modules with nothing are dropped.
- **`schemas/schemas.json` shape** (docs/Schemas.md + Rust structs): `{ "<module>.dll": {
  "classes": [ { "name", "parent", "size" (decimal), "metadata": [], "fields": [ { "name",
  "offset" (decimal), "type", "metadata": [] } ] } ], "enums": [ { "name", "alignment",
  "members": [ { "name", "value", "metadata": [] } ] } ] } }`. Class `alignment` exists on the Rust
  struct; the docs sample shows it only on enums — exact JSON emission of class alignment UNVERIFIED.
- **Per-module `<module>_dll.hpp`** (`src/output/sdk_classes.rs`): one header per module,
  `namespace <module> {`; banner comment with module/class count/enum count/generated_at; forward
  declarations for every referenced type; cross-module includes (`client_dll.hpp` includes
  `server_dll.hpp`); all include `../macros.hpp`; per class:

  ```cpp
  // C_CSPlayerPawn
  //   parent: C_CSPlayerPawnBase
  //   fields: 104
  //   size: 0x3710
  class C_CSPlayerPawn : public C_CSPlayerPawnBase {
  public:
      SCHEMA_FIELD(CCSPlayer_BulletServices*, m_pBulletServices, 0x1570) // type comment
  };
  ```

  Enums emitted as `enum class` with underlying width; `client_dll.hpp` additionally carries
  `client::InputButton` (kbutton RVAs as enum). No `static_assert(sizeof)` in the schema headers
  (only the `// size:` comment; the Rust comment says size enables exact static_assert + `_pad`
  generation "in future"). Headers with no classes/enums are skipped.
- **`SCHEMA_FIELD(TYPE, NAME, OFFSET)`** (`src/output/macros_base.hpp`): expands to two inline
  accessors — `inline TYPE& NAME() noexcept { return ::sdk::field_ref<TYPE>(this, OFFSET); }` and a
  const overload via `decltype` — i.e. a **pure view with no data member**: cast a pointer, call
  `pawn->m_iHealth()` as an lvalue. `SCHEMA_PAD(NAME, SIZE)` = `std::byte NAME[SIZE]`. The same
  file ships Source-2 type aliases (`int32`, `float32`, `GameTime_t`, …), `CHandle<T>`
  (15-bit index / serial split, `kInvalid = 0xFFFFFFFF`, `Get()` resolving through
  `CGameEntitySystem` so a reused slot returns `nullptr`), and declares
  `CS2_GetEntityByIndex/CS2_GetEntityByHandle` (defined inline in `impl/entity_system.hpp`).
- **Ours:** identical lineage — same `Class` struct, same header layout
  (`// parent: / // fields: / // size:`), byte-identical `SCHEMA_FIELD`. No adoption gap.

## Weapons & entity detection

Both walkers are **schema-driven with hardcoded last-known fallbacks**:

- **Schema first:** every field offset resolved from this run's schema dump through
  `schema_lookup::field` (search class then parents, bounded 24 hops). Upstream adds
  **`schema_lookup::field_or(map, class, name, fallback)`** — on a miss (schema pass skipped/failed)
  it returns the last-known constant and `warn!`s "schema lookup missed X::Y - using last-known 0x…"
  into the log (`src/analysis/schema_lookup.rs`). Fallback constants are marked "LAST-KNOWN (14169)".
  **Ours:** `field()` only, no `field_or`; our walkers **hard-fail** (`anyhow!`/`bail!`) when a schema
  field is missing (`src/analysis/entities.rs:47-56`, `weapons.rs:172`) — stricter, but a skipped
  schema pass kills the catalogue instead of degrading with logged fallbacks.
- **Entity-system geometry (verified 14169, both repos identical):**
  `pEntitySystem` pattern global → list; `chunk = *(list + 0x10 + 8*(i>>9))`;
  identity inline at `chunk + 0x70*(i & 0x1FF)`; `identity+0x00 = CEntityInstance*`,
  `identity+0x20 = designer-name char*`; handle masks `0x7FFF` index / `0x1FF` slot;
  weapons walk caps `MAX_ENTITY_INDEX = 8192`, entity snapshot 16384.
- **Weapon detection:** designer name starts `weapon_*` ⇒ weapon entity. Then the
  **`CCSWeaponBaseVData*` pointer**: upstream tries the **schema-derived location first
  (`C_BaseEntity::m_nSubclassID + 8`, where the resolved subclass vdata lives)**, then the candidate
  list `VDATA_PTR_CANDIDATES = [0x388, 0x340, 0x348, 0x338, 0x350, 0x358, 0x390]`, each validated by
  dereferencing to a vdata with sane values, so drift picks the right one — never garbage
  (`src/analysis/weapons.rs`). **Ours:** candidate list only (`[0x340, 0x348, 0x388, …]`), no
  schema-first try.
- **`CCSWeaponBaseVData` fields captured** (`weapons/weapons.json`): `name` (`m_szName`,
  CGlobalSymbol / interned char* — variants share the entity's designer name, vdata knows the real
  one), `damage` (i32), `headshot_multiplier`, `armor_ratio`, `penetration`, `range`,
  `range_modifier`, `cycle_time`, `price` (i32), `num_bullets` (i32), `max_speed`, `spread`,
  `inaccuracy_stand`, `inaccuracy_move`, `recoil_magnitude`, plus `address` (vdata VA) and
  `vdata_ptr_offset` (diagnostic). `CFiringModeFloat` fields store the primary-fire value at the
  field offset. Value reads are best-effort with sanity gates (ours: damage `1..=1000` etc.).
  Fallback offsets (14169): `F_PRICE 0x70C … F_RANGE_MODIFIER 0x83C`.
  Coverage: only weapons spawned as entities at dump time (44 = every weapon in a match).
- **Entity snapshot** (`src/analysis/entities.rs`): `index, classname` (designer name), and
  `health / max_health / team / origin` read at schema offsets of `C_BaseEntity`
  (`m_iHealth`, `m_iMaxHealth`, `m_iTeamNum`, `m_pGameSceneNode` → `CGameSceneNode::m_vecAbsOrigin`)
  with **range sanity gates** (health `-16384..=1_000_000`, max_health `0..=1_000_000`,
  team `<= 4`, origin finite and `|c| < 2^20`) so logic/non-spatial entities emit `null`, not
  pointer garbage; plus per-classname `by_class` counts. Explicitly "a live snapshot, not a
  reference table".

## Vtable approach (describe only — DO NOT port)

Upstream (`src/analysis/vtables.rs`, `src/analysis/rtti.rs`, `docs/Interfaces-and-Vtables.md`):

- For each registered interface instance (`CreateInterface` walk), read `*(void**)instance` = the
  **primary** vftable and walk it as a contiguous function-pointer array, **max 256 slots**, stopping
  at the first entry that is not a code address. Each slot is classified into `(module, rva)` by
  testing the VA against loaded-module image ranges (no per-section gating — thunks are legal targets).
- **RTTI class name** recovered from `vftable[-1]` → COL → `TypeDescriptor`, with pattern/self-RVA
  sanity checks; `None` when the vtable has no RTTI.
- **Method-name recovery:** default `method_<N>`; a writer-side post-pass (`recover_names`) cross-
  references each method RVA against the pattern DB — an exact `(module, rva)` hit replaces
  `method_<N>` with the pattern name (analyzer stays pure). ~33–34 named slots per build.
- Emitters: `interfaces/interfaces.hpp` — one pure-virtual struct per interface in vtable-slot order
  plus `p<Name>()` accessor returning `(*vt)[slot]` for hooking; `interfaces/vtables.json` —
  `rtti_class`, `vtable_module`, `vtable_rva` (decimal), `methods: [{index, module, rva, name}]`.
- Only the **primary** vtable; classes reached only via secondary vtables (multiple inheritance) are
  not covered. Design rationale: "a slot index changes only when Valve reorders virtuals; byte
  patterns move with every codegen change — prefer the slot, keep signatures for non-virtuals".

**Difference from ours (do not change ours):** our repo runs the same primary-walker lineage
(`src/analysis/vtables.rs`, `recover_names`) **plus a static RTTI sweep** (`src/analysis/rtti_scan.rs`)
that discovers ~13k vtables (hence the separate `vtsec` viewer tab), records them table-level-only in
snapshots to stay under GitHub's 100 MB limit (`VTableInfo.synthetic` flag), and ships the full
method list in `vtables.json`. Upstream is deliberately primary-vtable-only for the 110 registered
interfaces. Our vtable/interface data stays as-is.

## Concrete ideas worth adopting (prioritized)

1. **Resolve engine-struct function/instance RVAs from the pattern pass instead of hardcoding
   `EFunc { rva: Some(0x…) }` / `instance_rva`** — add `pattern: &str` + `size` to our `EStruct`,
   emit `// did not resolve` comments on miss. Kills our per-build manual RVA re-verification.
   → `src/output/engine_structs.rs`, `src/output/mod.rs::write_engine_structs`, `src/main.rs`
   (~line 241, "Engine struct layouts: function/instance RVAs from this run").
2. **Self-healing for stale/ambiguous patterns**: re-anchor via the previous dump's 24 prologue bytes
   (exactly one `.text` hit right after `int3`/`ret` padding ⇒ synthesize fresh unique pattern,
   publish with `healed_from`). We already emit `bytes` — we just never consume it.
   → `src/patterns/mod.rs::load_previous` / `::heal`, `docs/Status-and-Self-Healing.md`,
   `tools/verify/heal.py`.
3. **`status.json` release-gate self-checks** — `patterns_unique` (fail run on ambiguous),
   `global_twins` (a2x `dwXxx` vs `pXxx` must agree), `globals_in_data` / `globals_not_code`
   (global must not land in `.text`/`.rdata`), `function_prologues`, `protobufs_vs_engine`
   (hand-verified engine-struct fields vs reflection-table layout), `verified_fields/hooks`;
   any `fail` ⇒ exit 1 so a broken dump cannot ship.
   → `src/checks.rs` + `docs/Status-and-Self-Healing.md` (check bodies UNVERIFIED — docs only).
4. **Alias folding with primary ranking + duplicate-drop + short-name collision reversion** —
   publish one row per function, rank primary (non-variant > class-qualified > longest > alpha),
   promote alias-carried prototypes, revert to full names when short names collide. We currently keep
   every duplicate row with mirrored aliases.
   → `src/patterns/mod.rs::fold_aliases` + the collision block in `::scan_all`.
5. **`schema_lookup::field_or` logged last-known fallback for the walkers** — keep schema-first, but
   degrade to a warning + constant instead of `bail!`, so `--skip-schema` runs still emit
   weapons/entities catalogues and stale offsets become visible in the log.
   → `src/analysis/schema_lookup.rs` (`field_or`).
6. **Build the net-message id table** (join `NET_Messages` / `SVC_Messages` / `CLC_Messages` /
   user-message / entity-message **schema enums already inside our `schemas.json`** to
   `protobufs.json` layouts: id ↔ name ↔ group ↔ protobuf) so our Net Messages tab shows the
   engine's routed ids, not just protobuf messages. Pure data join; no process needed.
   → contract in `docs/Protobufs.md` ("Net messages"); implementation lives in upstream's site API
   (not in repo — UNVERIFIED).
7. **Schema-first `CCSWeaponBaseVData*` pointer** — try `C_BaseEntity::m_nSubclassID + 8` before the
   hardcoded candidate list, validating by deref; fewer wrong-vdata reads after layout drift.
   → `src/analysis/weapons.rs` (`VDATA_PTR_CANDIDATES` doc comment + resolve order).
8. **`tools/verify/genpat.py` + `dbscan.py`** — deterministic pattern generation (grow
   instruction-by-instruction, wildcarding displacements/immediates, until unique in `.text`) and
   offline DB rescan against DLLs without launching the game. We have `tools/validate_patterns.py`
   + ad-hoc `_verify_chunk.py`; genpat's growth loop is the missing piece for authoring new entries.
   → `tools/verify/genpat.py`, `tools/verify/dbscan.py`, `docs/Status-and-Self-Healing.md`
   (sources UNVERIFIED — behaviour from docs).

Already at parity (no action): `offsets_all.json` tagging + `hpp_name` + interface `deref`/`p`
prefix; `SCHEMA_FIELD`/schema headers; `pattern_synth`/`bytes` synthesis algorithm; interface
`needs_deref` opcode detection; entity-list geometry and sanity gates; protobuf declaration-order
layout; `patterns.hpp`/`offsets.hpp` emitters.
