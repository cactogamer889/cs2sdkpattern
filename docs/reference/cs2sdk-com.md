# cs2-sdk.com site reference

Public site: https://cs2-sdk.com/ (upstream of https://github.com/scros22/cs2-universal-offsets).
Current at fetch time: build **14184**, generated `2026-09-25T18:31:54+01:00`, 1 session (`latest`).

## Fetch method + confidence

No browser provider. Sources, in order of authority:

1. **SPA shell HTML** — `pwsh Invoke-WebRequest https://cs2-sdk.com/` → Vite SPA, single bundle `/assets/index-BCI9uxi7.js` (379 KB) + `/assets/index-B97fjBUZ.css`.
2. **Bundle source** (primary evidence for ALL tab/UI claims) — downloaded the minified bundle and read the actual component source: nav array `Uh`, tab switch in `Rv`, per-component functions (`hx` patterns, `iv` offsets, `_x` vtables, `Lx`/`Px`/`Tx` classes, `Dx` convars, `Fx` netmessages, `Ux` weapons, `Bx` gameevents, `Kx` entities, `Xx` engine, `ev` features, `Cv` collections, `Mv` API, `av` downloads, `Fh` status, `tx` overview, `Xh` global search, `Vh` sidebar, `Jh` header). Every "UI control" claim below is read from JSX in that file. Confidence: HIGH.
3. **Server-provided docs** — `https://cs2-sdk.com/llms.txt` and `https://cs2-sdk.com/api` (machine-readable index incl. endpoint table + `raw_files` list). Confidence: HIGH (server-generated).
4. **Live API spot-checks** (this fetch session): `GET /api/offset/dwLocalPlayerPawn`, `GET /api/pattern/CreateMove`, `POST /api/query`, `GET /api/summary`, `GET /api/downloads`, `GET /api/sessions`, `GET /api/bundle` (1,745,577 bytes). Confidence: HIGH for shapes quoted.

UNVERIFIED (not executed / not observed):
- `GET /api/refresh` semantics — client calls it from the header refresh button ("Pull latest dump from GitHub"), then reloads `/api/sessions` + `/api/bundle`. Endpoint existence = HIGH (client code), behavior (triggers GitHub pull?) = UNVERIFIED (deliberately not invoked; likely a server-side action).
- `GET /api/buttons`, `GET /api/health`, `GET /api/export/patterns.txt` response bodies — described by `/api` index but not fetched. The downloads manifest lists `cs2_patterns_14184.txt`, 64,804 bytes, "All patterns (formatted list), 527 patterns".
- Exact contents of `/raw/*` files (paths confirmed via `/api` `raw_files`; bodies not fetched).
- Mobile-only rendering details (bundle has `hide-sm`/`hide-md` classes; behavior inferred).

## Site architecture (context for the rest)

- Data flow: `GET /api/sessions` → `GET /api/bundle?session=<id>` (1.7 MB: `manifest`, `signatures`, `vtables`, `protobufs`, `schemaModules`, `features`) → big tabs render from bundle; **session-scoped tabs** fetch their own endpoint (`offsets`, `convars`, `netmessages`, `weapons`, `gameevents`, `entities`, `engine`). `GET /api/status` polled every 60 s.
- Tab + selection are persisted in localStorage (`cs2sdk:tab`, `cs2sdk:session`) and deep-linkable: `?tab=<id>` and `?collection=<base64url>` are consumed on load then stripped via `history.replaceState`. `document.title` = `Tab · Item — CS2 SDK · Universal Offsets & Signatures`.
- Retry policy on GETs: up to 4 attempts with backoff 600/1500/3500 ms on 408/425/429/500/502/503/504/520-524.
- Header (`Jh`): session `<select>`, refresh button, build + "dumped" chips, GitHub link (scros22/cs2-universal-offsets), Discord link, global search input. A full-width banner (`Iv`) warns when a new CS2 build is pending/dumping, the auto-dump failed, or self-checks failed; clicking it opens the Status tab.
- Sidebar (`Vh`): search box + tab list with counts, plus a per-tab secondary list: signatures→"Modules", vtables→"Interfaces", classes→"Classes", features→"Features", collections→"Collections" (clicking an entry sets the tab's selection/filter). Breadcrumbs (`M`) above content.

## Tab-by-tab

Nav array (exact, from bundle): `overview, status, signatures, offsets, vtables, classes, convars, netmessages, weapons, gameevents, entities, engine, features, collections, api, downloads` — labels: Overview, Status, Patterns, Offsets, Interfaces, Classes, ConVars, Net Messages, Weapons, Game Events, Entities, Engine, Features, Collections, API, Downloads. **16 tabs.**

Shared row affordances: every table row can carry a **star** (save to a local collection) and a **copy** button (clipboard). Global search filters every tab (highlighted matches via `<mark>`).

### 1. `overview` — Overview
- Purpose: landing dashboard for the dump.
- Content: `CS2 Dump · Build N` + generated-at; GitHub repo button. "Pattern scan" panel: big `found / total_scanned`, stat blocks **Found / Missing / Cache / Ambiguous / Elapsed (ms)**, gradient coverage bar with `% coverage`. 11 clickable stat cards (Patterns, Offsets, Interfaces, Classes, ConVars, Net Messages, Weapons, Game Events, Entities, Engine, Features) that jump to the matching tab. "Coverage by module" bars (red <60 %, amber 60–90 %, green ≥90 %, `found/total` + %), "Modules" panel.
- Data: `/api/bundle` (manifest, signatures.scan stats, vtables, protobufs, features) + `/api/summary` (counts).
- Pushes: navigation only; links out to GitHub.

### 2. `status` — Status
- Purpose: trust page — is this dump usable?
- Content: CS2 build, client version, dumped-at, dumper; **Self-checks** list (pass/warn/fail + details; "All checks passed."); **Unresolved signatures** (or "Every signature … resolves on this build"); pipeline update state (current / pending / dumping / failed + message); **Known issues** + "Open an issue" link.
- Data: `/api/status?session=` (polled every 60 s app-wide; drives the banner).
- Pushes: external issue-tracker link.

### 3. `signatures` — Patterns
- Purpose: browser for every dumped function signature.
- UI controls: count line ("N of M functions · K aliases folded"); **resolve filter chips** (All + dynamic values from data, e.g. `raw`/`resolved`/`n/a`); **module filter** (from sidebar selection); global query; **infinite scroll** (rows render in 120-row chunks via IntersectionObserver, `rootMargin 800px`).
- Columns: ★ | Resolve (colored chip) | Name (+ alias chips "also known as") | Module | RVA | Pattern (truncated) | Proto badge | Copy.
- Row click → **detail drawer**: `module · resolve`, name + aliases ("any of these names works in the API"), star, Pattern (IDA) + Copy pattern, RVA, **function prototype** (C++ syntax-highlighted) + Copy prototype, and a step-by-step **"How to find this in IDA"** guide (open byte-pattern search, paste, wildcards, case-sensitive, string xref, verify against RVA, resolve relative call, sanity-check prototype, rename).
- Data: `bundle.signatures` (`name, aliases, module, rva, va, pattern, prototype, resolve`). Search matches name/aliases/module/pattern/prototype/VA/RVA.
- Pushes: clipboard copies; star → collection.

### 4. `offsets` — Offsets
- Purpose: every resolved global RVA (a2x `dwXxx` globals, signature-resolved globals, interface instances).
- UI controls: filtered/total count; **kind chips with counts: All | global | signature | interface**; **Module `<select>`** ("all modules (N)" / per-module counts); global query (name, hpp name, module, value).
- Columns: ★ | Name (+ `hpp: dwXxx` alias when hpp name differs, **`deref`** badge = "RVA holds a pointer — read it to reach the object") | Module | Kind | Value (hex) | Decimal | Copy.
- Footer text: "Every resolved global from `<source>`: the a2x dwXxx globals, globals resolved by signature, and registered interface instances. RVAs are relative to the module base. Field offsets live under Classes → Schemas; fetch many at once with the batch API (`/api/query`)."
- Data: `GET /api/offsets?detail=1&session=` (client fn `offsetsAll`); empty state names `offsets/offsets_all.json`, `offsets.hpp`, `offsets.json`.
- Pushes: clipboard copy of value; star → collection.

### 5. `vtables` — Interfaces
- Purpose: interface → vtable browser with RTTI and per-method RVAs.
- UI controls: counts (interfaces, total methods, "named" methods); **expandable rows** (chevron toggles); global query matches interface/module/RTTI class/method name; selection from sidebar.
- Columns: ▸ | Interface | Module | RTTI Class | VTable RVA | Methods (count + badge "N named via pattern database") | Copy RVA. Expanded row: `Methods · N · M named` grid — `# | Name | Module | RVA` (named methods highlighted, per-RVA copy).
- Data: `bundle.vtables` (`{module: {iface: {rtti_class, vtable_rva, method_count, methods[]}}}`).
- Pushes: clipboard copies.

### 6. `classes` — Classes
- Purpose: two sub-tabs.
- **Protobufs**: table `Message | Module | Size | Fields`; expand → `Name | # | Type | Label | Offset` (per-offset copy); search matches message/module/field names; counts "N of M messages".
- **Schemas**: **module chips** (schema modules, `client_dll` → displayed `client.dll`) + right-side toggle **Classes | Raw .hpp**; count line "N classes · M enums".
  - Classes view: `Class | Parent | Size | Fields` with expandable rows → metadata chips, `Name | Offset | Type` per field (◆ = has metadata), **per-class star and per-field star**, copy per offset. Search matches class/parent/field name + enum name/member. Per-module result cache (Map).
  - Raw view: raw C++ header text from `GET /api/schema?module=`.
- Data: `bundle.protobufs`, `bundle.schemaModules`, `GET /api/schemas?session=&module=` (per module), `GET /api/schema?module=`.
- Pushes: clipboard copies; stars → collections.

### 7. `convars` — ConVars
- UI: toggle **ConVars | ConCommands**; counts "N of M …" plus totals; global query matches name/description/flag names.
- Columns (convars): ConVar | Type | Value | Flags (decoded `flag_names` chips) | Description | Copy(name). Commands view analogous.
- Data: `GET /api/convars?session=` → `{convars, commands, convar_count, command_count}` (live: 4110 convars / 1185 commands).
- Pushes: clipboard copy of name.

### 8. `netmessages` — Net Messages
- UI: **group filter chips** (All + groups present, i.e. NET/SVC/CLC/UserMessage/EntityMessage); count line "N messages · K protobuf-linked"; query matches name/protobuf.
- Columns: Group | ID | Message | Protobuf | Fields | Copy(protobuf name).
- Data: `GET /api/netmessages?session=` → `{categories:[{group, messages[]}]}` (196 messages).
- Pushes: clipboard copy.

### 9. `weapons` — Weapons
- UI: count + optional API `note`; query matches name.
- Columns: Weapon | Damage | HS × | Armor | Pen | Range | Cycle | Price | Spread | Bullets (all numeric, tabular).
- Data: `GET /api/weapons?session=` → `{weapons, note?}` from live `CCSWeaponBaseVData` (44 weapons).
- Pushes: none beyond search.

### 10. `gameevents` — Game Events
- UI: counts (events, fields); expandable rows; query matches event name + field names.
- Columns: ▸ | Event | ID | **Local** (badge if event is local) | Fields | Copy(name). Expanded → `Field | Type` grid (type colored).
- Data: `GET /api/gameevents?session=` → `{events:[{name,id,local,fields:[{name,type,description}]}]}` (273 events).
- Pushes: clipboard copy.

### 11. `entities` — Entities
- Purpose: **live entity snapshot taken at dump time** (not a static table).
- UI: counts "N of M entities · K classes"; **top-14 `by_class` chips** (`classname count`, hidden once a query is typed); query matches classname.
- Columns: Index | Class | Health (shown `hp/max`, dimmed at 0) | Team (colored: T `#e0a15e`, CT `#7dd3fc`, spectator, unassigned) | Origin ("x, y, z" rounded).
- Empty state: "Entities are read from the world at dump time — run the dump in-game for a snapshot."
- Data: `GET /api/entities?session=` → `{entities, entity_count, class_count, by_class}` (165 entities in current dump).
- Pushes: none.

### 12. `engine` — Engine
- Purpose: non-schema engine struct layouts (CCSGOInput, CUserCmd, CViewSetup, …).
- UI: counts (matched/total structs, matched/total fields); **per-struct visibility checkboxes persisted in localStorage `cs2sdk:engine:open`** (default: all open when ≤3 structs); query matches struct name (shows whole struct) or individual fields; "jump to struct" scrolls smoothly to `engine-<name>` anchor.
- Content per struct: name, module, size, `instance_rva`, field rows (`name offset type`), functions; **"Copy as C++"** builds a `namespace X { constexpr std::ptrdiff_t kInstance_rva = …; constexpr std::ptrdiff_t field = 0x…; // type }` header.
- Data: `GET /api/engine?session=` → `{structs:[{name,module,size,instance_rva,fields[],functions[]}]}` (12 structs). Empty state names `engine/engine_structs.json`.
- Pushes: clipboard C++ snippet.

### 13. `features` — Features
- Purpose: "verified feature recipes" — how to implement a feature internally vs externally.
- UI: **internal | external mode toggle** (localStorage `cs2sdk:features:mode`; tooltip: internal = code inside cs2.exe (hooks, direct reads, game functions); external = separate process ReadProcessMemory/WriteProcessMemory, no hooks); **category chips** (All + ordered known categories + any others); query over name/summary/category/steps/notes/fields(class.field.note)/globals/functions.
- Detail drawer: summary, notes, **internal vs external recipe switch** ("Show the internal recipe" / "No external version"), sections **Globals | Functions (name, purpose, pattern/RVA) | ConVars | Notes**, and **"Copy this recipe's offsets, globals and function RVAs as a C++ header"** (status: Copied / Copy as C++).
- Data: `bundle.features` ← `verified_features.json`. Empty state: "No verified_features.json — This dump session does not include the feature recipes."
- Pushes: clipboard C++ header; star → collection.

### 14. `collections` — Collections
- Purpose: personal, local watchlist of starred items, validated against the live build.
- UI: sidebar groups; create (name + Create/Cancel); per-item **live status via POST `/api/query`** (`pending`, `ok`, `changed` = "Value changed since you saved it (likely a CS2 update)", `missing` = "Not found in this build", `error` = "Lookup failed"); signature items resolve locally against bundle (`ok/missing/changed`).
- Actions per collection: **Export → C++ header / JSON (re-importable) / Plain text (same layout as patterns.txt)**; **"Copy a link that imports this collection"** (URL `?collection=<base64url JSON {v:1,n:name,i:[[kind,module,name,ord?]]}>`, kinds `s`=signature, `o`=offset, `c`=schema); Rename; Delete. Import: file picker `accept=".json"` with source detection ("Detected: …", counts chips, "exported from build N", preview list capped at 50) → save to new or existing collection; guards: "That collection is full", "Download failed in this browser".
- Data: localStorage only + `POST /api/query` for value re-checks.
- Pushes: file downloads (header/JSON/txt), shareable URL, no server storage.

### 15. `api` — API
- Purpose: human + machine docs for the public HTTP API, plus a live console.
- Sections: header blurb ("public JSON API — CORS `Access-Control-Allow-Origin: *`, no auth, no keys. All endpoints accept `?session=<id>` (default `latest`)"), buttons → `/llms.txt`, `/api`; chips: session id (copyable), build, "dumped".
  - **Batch query `POST /api/query`**: code tabs **curl / JavaScript / Python / GET URL** (persisted `cs2sdk:codetab:api`), request/response examples with `found/missing/resolved/ambiguous/counts/warnings` explained.
  - **Name matching** ordered list: exact → case-insensitive → alias (class-prefix-stripped display name; `CCSGOInput_CreateMove`/`CCSGOInput::CreateMove` → `CreateMove`; offsets with/without `dw`) → `module/Name` pin → schema parent-chain climbing (`declared_in` in detail).
  - **Errors & limits**: HTTP 400 `{success:false,error}`, 413 body > 64 KB, 404 unknown session; missing names are NOT errors; ≤1000 names, ≤256 chars/name.
  - **Endpoints** table (rendered from `GET /api`), **Raw files** list (every `/raw/<file>`).
  - **Try it** console: editable JSON body textarea + `detail` checkbox + Reset + Run (Ctrl/Cmd+Enter) → live `POST /api/query`, result pane with status chip, elapsed ms, copy, `pre` output.
- Pushes: real `POST /api/query` calls from the console; links to `/llms.txt`, `/api`.

### 16. `downloads` — Downloads
- Purpose: one-click artifacts for the current build.
- Data: `GET /api/downloads?session=` → `{build_number, generated_at, items:[{bytes,filename,format,group,href,label,desc?}]}` (25 items at fetch).
- UI: hero card = the `txt` item ("All patterns — formatted list", desc, human size, "plain-text, grouped by module", `.txt` badge) → `/api/export/patterns.txt`; then **grouped panels** with per-file rows (icon by format, label, size). Groups present: **Patterns, Engine structs, Offsets & SDK, Runtime data, Interfaces & protobufs**.
- Pushes: plain `<a href download>` GETs (see next section for the exact list).

## Public API surface

Base: `https://cs2-sdk.com`. All CORS-open, no auth. All accept `?session=<id>` (default `latest`). Source: `/llms.txt` + `/api` index; shapes marked ✓ were fetched live.

- `GET /api` ✓ — index: name/desc/build_number/generated_at/sessions/conventions/batch_query/endpoints/raw_files.
- `POST /api/query` ✓ — body `{signatures:{name:true}|[names], offsets:[], schemas:["Class.field"], convars:[], detail:bool}`.
  ✓ response: `{success, build, generated_at, session, detail, found:{signatures:{name:"85 D2 …"}, offsets:{name:"0x27130E8"}, schemas:{"C_BaseEntity.m_iHealth":"0x34C"}, convars:{sv_cheats:{kind,value,type,flags,flag_names,description}}}, missing:{kind:[names]}, counts:{requested,found,missing}}`; +`resolved` (non-exact match `{name,module,match}`), `ambiguous` (candidates list; client.dll preferred), `warnings`.
  - `detail:1` → objects: signature `{name,pattern,module,rva,prototype,resolve}`; offset `{name,module,value,value_dec}`; schema adds `type/size/parent/declared_in`.
  - Limits: body ≤ 65,536 B, ≤ 1000 names, name ≤ 256 chars. 400 malformed, 413 too big, 404 bad session.
- `GET /api/query?signatures=A,B&offsets=X&schemas=Class.field&convars=n&detail=1` — same via query string (repeat param appends).
- `GET /api/summary` ✓ — `{build_number, generated_at, convars, commands, netmessages, weapons, gameevents, entities, engine, offsets, status:{ok,has_status,pass,warn,fail,update,client_version}}`.
- `GET /api/health` — liveness + session count (not fetched).
- `GET /api/sessions` ✓ — `[{id:"latest",label:"Latest dump",isLatest,generated_at,build_number}]`.
- `GET /api/bundle?session=` ✓ (1.7 MB) — `manifest, signatures, vtables, protobufs, schemaModules, features`.
- `GET /api/offsets?session=&module=` — offsets grouped by module; `?detail=1` = full records `{module,name,hpp_name,value,kind,deref}` (client `offsetsAll`).
- `GET /api/offset/<name>` ✓ — `{name, module, value:"0x255E658", value_dec:39183960, kind:"global"}`.
- `GET /api/patterns?module=&name=` (alias `/api/signatures`) — pattern list, name = substring.
- `GET /api/pattern/<name>` ✓ (alias `/api/signature/<name>`) — `{name, module, resolve:"raw", va, rva, pattern, bytes, pattern_synth, prototype}`; aliases + `module/Name` resolve; non-exact hits carry `resolved`.
- `GET /api/protobufs?module=&message=`, `GET /api/vtables?module=`, `GET /api/buttons` (kbutton table; not fetched), `GET /api/schema?module=client_dll` (C++ header text), `GET /api/schemas?module=&class=` (structured classes/enums: size, field offsets/types/annotations, enum members).
- `GET /api/convars?q=&kind=convars|commands`, `GET /api/netmessages?group=&q=`, `GET /api/weapons?q=`, `GET /api/gameevents?q=`, `GET /api/entities?q=`, `GET /api/status`, `GET /api/engine`, `GET /api/downloads` ✓.
- `GET /api/export/patterns.txt?session=` — aligned module-grouped `.txt` (downloads manifest: 64,804 B, 527 patterns).
- `GET /api/refresh` — client-called; semantics UNVERIFIED (not invoked).
- `GET /raw/<file>` — raw artifact verbatim. Confirmed file list (`/api` → `raw_files`):
  `buttons.hpp, buttons.json, convars/convars.{hpp,json}, cs2-sdk.log, cs2.hpp, engine/engine_structs.json, entities/entities.json, gameevents/gameevents.json, impl/entity_system.hpp, interfaces/interfaces.hpp, interfaces/vtables.json, macros.hpp, manifest.json, offsets/offsets.{hpp,json}, offsets/offsets_all.json, patterns/patterns.{hpp,json}, protobufs/protobufs.{hpp,json}, schemas/<18 module>_dll.hpp, schemas/schemas.json, status.json, verified_features.json, weapons/weapons.json`.

### Which file backs which tab

| Tab | File(s) / endpoint |
|---|---|
| overview | `/api/bundle` manifest + signatures scan stats, `/api/summary` |
| status | `/api/status` (= `status.json`) |
| patterns | `/api/bundle` signatures (= `patterns/patterns.json`) |
| offsets | `offsets/offsets_all.json` via `/api/offsets?detail=1` |
| interfaces | `interfaces/vtables.json` via `/api/bundle` |
| classes | `protobufs/protobufs.json` + `schemas/schemas.json` via `/api/bundle`, `/api/schemas`, `/api/schema` |
| convars | `convars/convars.json` via `/api/convars` |
| net messages | `/api/netmessages` (schemas enums + protobufs) |
| weapons | `weapons/weapons.json` via `/api/weapons` |
| game events | `gameevents/gameevents.json` via `/api/gameevents` |
| entities | `entities/entities.json` via `/api/entities` |
| engine | `engine/engine_structs.json` via `/api/engine` |
| features | `verified_features.json` via `/api/bundle` |
| collections | localStorage + `POST /api/query` re-validation |
| api | `/api` index + docs authored in bundle |
| downloads | `/api/downloads` manifest → `/api/export/*`, `/raw/*` |

## Download tab

25 artifacts (fetch-time, build 14184), grouped; hero = `cs2_patterns_14184.txt` (64,804 B, `/api/export/patterns.txt`):

- **Patterns**: `patterns.json` (833,121 B, `/raw/patterns/patterns.json`) + the hero `.txt`.
- **Engine structs**: `engine_structs.json` (22,805 B) + 12 per-struct `.h` headers (`ccsgoinput.h`, `cusercmd.h`, `cviewsetup.h`, `cbaseusercmdpb.h`, `ccsgousercmdpb.h`, `ccsgoinputhistoryentrypb.h`, `cinbuttonstatepb.h`, `cmsgqangle.h`, `cmsgvector.h`, `csgointerpolationinfopb.h`, `csubtickmovestep.h`, `cswapchaindx11.h`) under `/raw/engine/`.
- **Offsets & SDK**: `offsets.hpp` (14,544 B), `offsets.json` (1,364 B), `cs2.hpp` (1,206 B single-include amalgamation), `schemas.json` (4,210,389 B).
- **Runtime data**: `convars.json` (1,668,454 B), `weapons.json` (20,117 B), `gameevents.json` (104,193 B), `entities.json` (37,296 B).
- **Interfaces & protobufs**: `vtables.json` (986,367 B), `protobufs.json` (1,011,590 B).

Serving: manifest rows are `{bytes, filename, format, group, href, label, desc?}`; the tab renders `<a href download>`, so artifacts are served statically (GET), generated by the dumper pipeline (not on demand). Formats offered: `.txt`, `.json`, `.hpp/.h`. Header-ish raw files also exist but are not surfaced in the tab (e.g. `convars/convars.hpp`, `patterns/patterns.hpp`, `interfaces/interfaces.hpp`, `macros.hpp`, `manifest.json`, `status.json`, `verified_features.json`, `cs2-sdk.log`).

## Ideas worth porting (prioritized)

1. **Global fuzzy search with kind-grouped dropdown** — one header input (hotkeys `Ctrl/Cmd+K`, `/`), scores name/alias/module/prototype/RVA/pattern, groups results by kind (6 per kind, 24 total), lazily fetches convars/netmessages/weapons/gameevents only on first focus, Enter jumps to the tab and opens the detail drawer. Our viewer has per-tab search only.
2. **Status tab + health banner** — self-checks pass/warn/fail, unresolved signatures, known issues, pipeline update state; a full-width banner appears automatically when the dump is stale (new build pending) or a check failed. Builds trust in the data; we have nothing like it.
3. **`POST /api/query` batch lookup with alias resolution** — exact → case-insensitive → alias/class-prefix-stripped → `module/` pin, plus `resolved`/`ambiguous`/`missing` (never an error). Expose it as an in-page "Try it" console (editable JSON, detail toggle, Run, status+ms) exactly like their API tab.
4. **Collections (stars) with live re-validation + share links** — star any row (pattern/offset/schema field), group into named local collections, re-check values against the current build via one batch query showing `changed`/`missing` badges, then export as C++ header / re-importable JSON / plain text, and share via a base64url `?collection=` URL. Zero server storage.
5. **IDA walkthrough drawer per signature** — detail panel with IDA pattern + copy, RVA, syntax-highlighted prototype + copy, alias list, and a step-by-step "How to find this in IDA" recipe (wildcards, xref, RVA verify, rel-call resolve, rename). Uniquely useful for users; no competitor does it.
6. **Per-module coverage dashboard on Overview** — pattern scan found/missing/cache/ambiguous/elapsed + % coverage bar, plus per-module bars with red/amber/green thresholds, each clickable through to the filtered tab.
7. **Downloads tab as a grouped manifest** — one `/api/downloads` JSON (`label/href/format/size/group`) rendered into grouped cards with a featured "all patterns .txt" hero; decouples UI from file list and auto-tracks new artifacts (engine struct `.h` files, amalgamation `cs2.hpp`).
8. **Offset table ergonomics** — kind chips with live counts (global/signature/interface), module `<select>` with counts, `hpp:` alias display, `deref` warning badge, hex+decimal columns, and a footer that says exactly where each value family comes from.

Runner-ups: infinite-scroll tables (120-row chunks) for big lists; `?tab=`/`?selection=` deep links consumed on load then stripped; 60 s status polling; retry-with-backoff on all GETs; features tab with internal/external recipe toggle and copy-as-C++ header.
