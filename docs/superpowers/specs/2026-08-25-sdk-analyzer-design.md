# CS2 SDK Analyzer incremental design

## Scope

Evolve the existing external dumper and WebView viewer into one coherent SDK
Analyzer, CS2-to-CS:GO comparison tool and modular SDK generator. Preserve the
working live scanners and emitters while introducing one canonical, versioned
model shared by analysis, generation, comparison, search and UI.

This design explicitly avoids a framework rewrite, parallel mock data model, or
second parser inside the SDK Generator.

## Current architecture

The current pipeline is:

1. `src/main.rs` attaches to `cs2.exe` through memflow.
2. `src/analysis/*` extracts buttons, interfaces, offsets, schemas and vtables.
3. `src/patterns/*` scans module images and resolves raw/REL32/RIPREL patterns.
4. Live walkers extract ConVars, entities, weapons and game events.
5. Protobuf reflection runs after pattern scanning.
6. `src/output/*` immediately emits independent JSON and C++ artifacts.
7. `src/bin/viewer.rs` serves those files to the embedded WebView frontend.
8. `src/csgocompariso/mod.rs` independently reparses source trees and generated
   JSON into shallow comparison records.

The strongest existing systems are the PE-aware pattern scanner, live schema
extractor, CreateInterface traversal, vtable walker and modular emitters.

## Concrete problems

### Data integrity

- No complete intermediate representation exists.
- Output files can mix builds and partial runs.
- Writes are non-atomic and several errors are discarded.
- Manifest stage status is too coarse.
- Dataset provenance, hashes, completeness and confidence are absent.

### Analyzer correctness

- Protobuf migration offsets are associated after sorting fields by number,
  although generated protobuf layout follows declaration order.
- Multiple inheritance is reduced to one parent.
- Enum `size` currently stores enumerator count.
- Unknown vtable slots are emitted as callable `virtual void method_N()`, which
  is ABI unsafe.
- Entity and weapon walkers retain old hardcoded layouts despite live schemas.
- Entity and weapon traversal is duplicated.

### Comparison

- Records use one untyped string value and one source occurrence.
- Matching is global lexical O(N²), one-way CSGO-to-CS2 only.
- The displayed confidence is an uncalibrated name similarity score.
- Split, merged, renamed, new, removed, ambiguous and extraction failure cannot
  be represented independently.
- Dedupe discards corroborating sources and does not label conflicts.

### Viewer

- One monolithic HTML file owns state, fetching, indexing and rendering.
- Generated offsets, buttons, netvars and verified feature data are hidden.
- Protobuf fields are rendered using the wrong JSON shape.
- Overview coverage can report false 100% values.
- Background comparison refresh is not reliably observed by the UI.
- Every poll refetches and reparses every large dataset.
- No global search, stable routes, XRefs, standard detail panel or SDK generator.
- Release viewer opens a console and startup/runtime errors lack a complete
  in-app diagnostics path.

## Canonical model

`SdkSnapshot` becomes the only canonical representation consumed by emitters,
comparison, indexes, API and generator.

```text
SdkSnapshot
  schema_version
  analyzer_version
  generated_at
  build
  modules[]
  symbols[]
  relations[]
  conflicts[]
  stages[]
  artifacts[]
```

### Symbol

```text
Symbol
  id: SymbolId
  kind: SymbolKind
  name
  normalized_name
  namespace
  module
  address/rva/size
  status
  attributes
  sources[]
  evidence[]
```

`SymbolKind` supports:

```text
Module, Class, Struct, Enum, EnumMember, Function, Method, Field,
Pattern, Offset, Interface, VTable, VTableMethod, Entity, Weapon,
GameEvent, EventKey, ProtobufMessage, ProtobufField, ConVar, Button
```

`SymbolStatus` supports:

```text
Verified, Derived, Probable, Unresolved, Conflicting
```

Kind-specific data lives in typed enum payloads, never an untyped `value`
string. Existing analyzer maps remain adapters during migration.

## Provenance

Every fact retains all known origins.

```text
SourceRef
  source_id
  source_kind: LiveProcess | GeneratedArtifact | SourceRepository | Curated
  engine: CS2 | CSGO
  root
  path
  line_start/line_end
  repository_revision
  game_build
  module_fingerprint
  extractor_version
  observed_at
```

Multiple agreeing sources are preserved as corroboration. Differing facts are
stored as `Conflict` records rather than silently choosing one.

## Diagnostics and stages

Each analyzer returns `StageResult<T>`:

```text
StageReport
  name
  status: Passed | Partial | Failed | Skipped
  started_at/finished_at/duration
  input_fingerprints[]
  counts
  warnings[]
  errors[]
  coverage
```

Partial results remain usable, but publication records exactly what is missing.
The manifest contains every stage and artifact report.

## Relations and XRefs

Relations are explicit graph edges:

```text
Inherits, Contains, UsesType, Calls, References, Owns,
ResolvedByPattern, UsesOffset, UsesInterface, UsesVTableSlot,
ControllerToPawn, PawnToWeaponServices, ActiveWeapon,
CS2Equivalent, CSGOEquivalent, SplitInto, MergedFrom
```

Each edge stores provenance, status and evidence. Viewer XRefs use precomputed
forward and reverse relation indexes.

## Indexes

Indexes are constructed once per immutable snapshot:

```text
by_id
by_normalized_name
by_compact_name
by_token
by_kind
by_module
by_namespace
by_source
by_category
by_rva
by_pattern_hash
forward_relations
reverse_relations
```

Internally use hash-based postings; serialize deterministically. Global/fuzzy
search uses exact, compact and rare-token postings before edit-distance scoring.
No global O(N²) scans during navigation.

## Comparison Engine

Components:

```text
SymbolNormalizer
CandidateIndex
LexicalMatcher
StructuralMatcher
RelationshipMatcher
ConfidenceScorer
ComparisonResolver
```

Candidate generation is category-compatible and indexed. Scoring considers:

- exact/normalized/alias name;
- symbol kind and owner context;
- module compatibility;
- fields, types, offsets and inheritance;
- function prototype and vtable neighborhood;
- usage category and graph relations;
- source corroboration and conflicts.

Output statuses:

```text
Identical, Equivalent, Similar, Changed, Renamed, Split, Merged,
NewInCS2, RemovedFromCS2, Ambiguous, Unknown
```

Every mapping stores score components, evidence, reasons and penalties. Split
and merged require structural/relationship evidence; lexical similarity alone
cannot produce a strong equivalence.

## API contracts

The existing loopback server remains. Initial routes:

```text
GET /api/index
GET /api/revision
GET /api/snapshot/summary
GET /api/search?q=&kind=&module=&source=
GET /api/symbol/{id}
GET /api/symbol/{id}/xrefs
GET /api/patterns
GET /api/comparison
GET /api/comparison/{id}
GET /api/logs?level=&category=&tail=
GET /api/generator/options
POST /api/generator/run
```

`/api/index` is the source of truth for dataset availability, build,
provenance, revision and errors. Correct 404/500 responses replace empty 200s.
The server enforces GET/HEAD except for explicitly defined local generator
actions.

## Viewer migration

Preserve Wry/WebView2. Migrate the monolith incrementally into embedded modules:

```text
api, store, router, datasetRegistry, searchIndex,
tableView, detailPanel, comparisonView, generatorView, logsView
```

The first UI correctness pass fixes protobuf rendering, stale comparison,
endpoint health, Overview metrics, event-listener accumulation and Release
console behavior. Later pages consume only indexed snapshot/API data.

Navigation target:

```text
Overview
SDK: Classes, Structs, Enums, Interfaces, Entities, Weapons,
     Events, Input, Network, Protobuf
Patterns, Offsets, VTables, Schemas, Modules
Comparison, SDK Generator, Logs, Settings
```

## SDK Generator

The generator consumes `SdkSnapshot` plus selection options. It never reparses
source repositories.

```text
generated_sdk/
  core/
  engine/
  client/
  entities/
  weapons/
  input/
  protobuf/
  network/
  events/
  interfaces/
  schemas/
  offsets/
  patterns/
  sdk.hpp
```

Generated includes are validated by a compile fixture. Unknown facts are
included only when requested and retain status/provenance comments.

## Migration plan

1. Add canonical model, provenance, diagnostics and snapshot serialization.
   Existing analyzers adapt into it; current emitters continue unchanged.
2. Add staged atomic publication and artifact/build validation.
3. Fix protobuf declaration-order mapping and reconcile UserCmd models.
4. Unify vtable analysis and stop emitting unsafe unknown virtual prototypes.
5. Drive entities/weapons from schema-derived offsets and shared traversal.
6. Complete game-event manager/listener and static/live event reconciliation.
7. Add symbol indexes, XRefs, global/fuzzy search and conflict-aware dedupe.
8. Replace lexical comparison with the typed evidence engine.
9. Add API/index/revision routes and progressively migrate Viewer pages.
10. Add SDK Generator over `SdkSnapshot`.
11. Remove the Release console after native/in-app diagnostics are available.

At each step the project must build; existing artifacts remain available until
their snapshot-backed replacement is validated. No functional scanner,
analyzer or emitter is removed solely for architectural purity.

## Testing

- Unit tests for normalization, dedupe, provenance, index lookup and relation
  traversal.
- Protobuf fixtures covering declaration order, message pointers, repeated
  fields, oneofs and UserCmd.
- Comparison fixtures for exact, renamed, structural, usage, split, merged,
  CS2-only, CSGO-only and ambiguous cases.
- Snapshot roundtrip/version tests.
- Generated SDK compile fixture.
- API integration tests for status codes and dataset consistency.
- Viewer E2E for global search, Patterns detail, XRefs, Comparison, Logs and
  SDK Generator.
- Windows Release check confirming no external console.
