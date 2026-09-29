# CGameEventManager layout re-verification — build 14186 vs IDA IDB

**VERDICT: OK (stale patterns / dumper-side bug)** — no runtime field moved.
`src/output/gameevents.rs` / `src/analysis/gameevents.rs` **not edited**.

## 0. Build identity (root cause of the confusion)

| artifact | build | md5 |
|---|---|---|
| IDA IDB input (`client.dll` open in ida-pro-mcp:13339) | **14184** | `7be7125ce76607cdba63f4860344e328` (database.rs:6268 → build 14184) |
| disk `…\game\csgo\bin\win64\client.dll` (updated 2026-09-28 22:29) | **14186** | `b5a7285232003eff40969fe9f8fd3b39` |
| `site/public/data/patterns/patterns.json` (scan of live process, dwBuildNumber=14186) | 14186 | prologue bytes match **disk**, not IDB (393 same / 123 diff vs IDB) |

The IDA instances were started 2026-09-27 21:19 — **before** the update. Everything read
out of the IDB is build-14184 data. The dumper does not read the IDB; it reads patterns.json.

## 1. Anchor: patterns.json is current, IDB is stale by +0x40

Scanned the **14186 disk file** (own PE section table, rip-rel re-evaluated):

| anchor | 14186 disk (re-derived) | patterns.json | IDA IDB (14184) |
|---|---|---|---|
| `pGameEventManager` | `0x2797720` (idiom `48 8B 0D / 48 8D 15 / 41 B8 0D…` unique site `0x161ad9`) | `0x2797720` ✅ | `0x27976E0` ❌ +0x40 |
| `pEntityList` | `0x27151E8` (site `0x15b94f9`) | `0x27151E8` ✅ | `0x27151A8` ❌ +0x40 |
| `pEntitySystem` | not re-derived (heuristic pattern no match) | `0x25464D0` | `0x25464D0` (was exact) |

Ref-count proof in the 14186 image: rva `0x2797720` has **14** code refs and they are exactly
the GM xref set from the IDB (`sub_180161AB0`×5, `sub_18016BAD0`, `sub_180999AE0`,
`sub_18099C8C0`×2, `sub_180D0C600`×5); rva `0x27976E0` now carries 94 refs of an unrelated
singleton. In build 14184 the GM sat at `0x27976E0` and `0x2797720` held `IMEManager001`
(`qword_182797720 = a2("IMEManager001", 0)` in `sub_180B654F0`). **The globals swapped
+0x40 between 14184 and 14186 — patterns.json already carries the 14186 value.**

## 2. Layout: every function the walker depends on, byte-compared 14184 IDB vs 14186 disk

Same RVA, whole-body compare, rip-rel / rel32 disp32 masked:

| function (role) | rva | size | diff | unexplained |
|---|---|---|---|---|
| `sub_1809CA6E0` AddListener | `0x9CA6E0` | 284 | 0 | 0 |
| `sub_1809FF380` RegisterEvent | `0x9FF380` | 2830 | 0 | 0 |
| `sub_180A1EB00` UnserializeEvent | `0xA1EB00` | 1764 | 0 | 0 |
| `sub_180A0F0C0` Serialize | `0xA0F0C0` | 1700 | 4 | 0 (all rip-rel) |
| `sub_1809CA360` dispatch | `0x9CA360` | 894 | 0 | 0 |
| `sub_1809CC440` CUtlVector growth | `0x9CC440` | 286 | 0 | 0 |
| `sub_180394AF0` name→index | `0x394AF0` | 398 | 0 | 0 |
| `sub_1809ECC30` hash→name index | `0x9ECC30` | 278 | 0 | 0 |
| `sub_1809CC560` | `0x9CC560` | 293 | 0 | 0 |
| `sub_1809CCA30` | `0x9CCA30` | 260 | 0 | 0 |
| `sub_180161AB0` register/fire idiom | `0x161AB0` | 174 | 10 | 0 (rip-rel → GM +0x40) |
| `sub_180D0C600` GM user | `0xD0C600` | 2820 | 43 | 0 (2 "unexplained" bytes = non-REX `8B 0D` disp32) |
| `sub_180999AE0` | `0x999AE0` | 584 | 10 | 0 |
| `sub_18099C8C0` | `0x99C8C0` | 2474 | 33 | 0 |
| `sub_18016BAD0` | `0x16BAD0` | 70 | 2 | 0 |

**Zero code deltas → the object layout did not change.** Type table `off_181C29500`
(0x100 bytes at rva `0x1C29500`) is **byte-identical** disk vs IDB, entries
`local0, string1, float2, int3, bool6, uint647, ehandle8, playercontroller9`
(terminator `0xFFFFFFFF`); `short4`/`byte5` come from the second table `0x1C29210`.

## 3. Itemized field verification (all on build-14186 bytes)

| gameevents.rs field | const | source in code | 14186 |
|---|---|---|---|
| count u32 | `M_COUNT 0x08` | `sub_1809CC440` `++*a1` (a1=`mgr+8`), `sub_180A1EB00` loop `*(int*)(a1+8)` | ✅ identical |
| descriptor base | `M_DESC_BASE 0x10` | `*((_QWORD*)a1+1)`; AddListener `*(_QWORD*)(a1+16)+88LL*id` | ✅ identical |
| vector alloc / flags (walker-adjacent) | `+0x18` / `+0x1C` | `a1[4]` / `a1[5]` in growth fn | ✅ identical |
| info size/flags | `M_INFO_FLAGS 0xC4` | `(*(_DWORD*)(a1+196)&0x7FFFFFFF)` | ✅ identical |
| info base | `M_INFO_BASE 0xC8` | `*(_QWORD*)(a1+200)` | ✅ identical |
| descriptor stride | `DESC_STRIDE 88` | growth + `88LL * …` in AddListener/Unserialize | ✅ identical |
| descriptor id | `D_ID 0x08` | `*(desc+8)=id` (RegisterEvent), `*(_DWORD*)(v7+8)` | ✅ identical |
| descriptor name-index | `D_NAME_IDX 0x0C` | `*(desc+12)=name_idx`, `*(v7+12)` | ✅ identical |
| descriptor local flag | `D_LOCAL 0x28` | `*(desc+40)` byte (+0x29 reliable) | ✅ identical |
| key count | `D_KEY_COUNT 0x38` | `*(desc+56)` | ✅ identical |
| keys base | `D_KEYS_BASE 0x40` | `*(desc+64)` | ✅ identical |
| info stride | `INFO_STRIDE 32` | `32LL * idx + …` in AddListener/Unserialize/name lookup | ✅ identical |
| info name @+16 | `INFO_NAME 16` | `*(32*idx + base + 16)` | ✅ identical |
| info id @+24 | (bounds check) | `*(32*SHIDWORD(v10)+v8+24) = *a3` (`sub_1809ECC30`) | ✅ identical |
| key stride | `KEY_STRIDE 72` | RegisterEvent key fill | ✅ identical |
| key name @+8 | `K_NAME 0x08` | RegisterEvent | ✅ identical |
| key desc @+0x38 | `K_DESC 0x38` | RegisterEvent CUtlString | ✅ identical |
| key type @+0x40 | `K_TYPE 0x40` | RegisterEvent type id | ✅ identical |
| type ids 0..9 | `type_name()` | table `0x1C29500` bytes identical; `player_pawn→8`, `player_controller→9` hard-coded in RegisterEvent | ✅ identical |
| `+0x184` name hash, `+0x220/0x224` mutex | not read by walker | inside RegisterEvent/FireEvent bodies (byte-identical) | ✅ present, unchanged |

`pGameEventManager` resolution path (`src/main.rs:337` → patterns report hit) uses rva
`0x2797720`, correct for 14186. No artifact anywhere in the repo still carries `0x27976E0`.

## 4. Why the runtime walk reported `count=0`

The bail in `src/analysis/gameevents.rs:86` fires when `manager == 0` (`"g_pGameEventManager
is null"`), or `count == 0 || desc_base == 0 || count > 4096` (`"…unpopulated (count=…)"`).
The reported message proves the singleton **pointer was read and non-null**, i.e. anchor and
read path worked. Since layout + anchor are both correct for 14186, `count=0` means the
`CUtlVector` at `manager+8` was genuinely **empty at read time**: legacy `*.gameevents`
descriptors are registered after the dump was taken (menu), i.e. a *state/timing* condition,
not a field move. Evidence: the same walker produced `event_count: 273`
(`site/public/data/gameevents/gameevents.json`, build 14183) on a populated run.

Secondary, independent stale artifact: the **IDA IDB is build 14184** — any rva read out of it
(GM `0x27976E0`, `pEntityList 0x27151A8`) is 0x40 low for 14186. If some tool still derives
offsets from the IDB instead of patterns.json it will read the wrong global; that path should
be re-opened against a 14186 `.i64` (this report does not change `gameevents.rs`).

## 5. Evidence files

- `tools/_ge_final.json` — per-function 14184 vs 14186 byte compare, global ref counts
- `tools/_ge_anchors14186.json` — anchor re-derivation on disk 14186 + type-table identity
- `tools/_ge_delta.json` — full mismatch contexts for `sub_180D0C600`
- `tools/_ge_anchor.json`, `tools/_ge_v14186b.json`, `tools/_ge_reg.json` — earlier passes
- scripts: `tools/_ge_final.py`, `tools/_ge_anchors14186.py`, `tools/_ge_reg.py`, `tools/_ge_v14186b.py`
