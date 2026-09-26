# Pattern API and viewer reliability design

## Scope

Compare the current dumper with the external project, repair the Vercel Download tab, and provide a secure authenticated ingestion API for agents publishing validated dump data. Discord integration is explicitly excluded. No anti-cheat bypass, evasion, injection, stealth, or offensive automation is added.

## Evidence-led parity fixes

1. Preserve pattern provenance and aliases when names collide; do not silently discard a resolved hit.
2. Add schema field lookup with bounded parent traversal for entity/weapon field resolution. Missing schema data, classes, or fields fail explicitly; no hardcoded offset fallback is allowed.
3. Add `offsets_all.json`, combining global offsets, RIP-relative pattern globals, and registered interfaces with kind/provenance fields.
4. Emit unresolved engine functions as `null`, not a fake `0x0` address.
5. Correct enum storage size to binding size, separate from enumerator count.
6. Replace ignored output writes with checked/atomic writes where practical. Failed required stages must not be reported as fully successful. Obsolete patterns must be updated and verified; unresolved patterns are never replaced by guessed addresses or fallback signatures.
7. Normalize floating-point output to the shortest decimal representation without changing the underlying f32 value.
8. Fix weapon identity: read validated VData `m_szName`; use designer name only as an observed fallback. Deduplicate after reading, so R8/M4A1-S/USP-S/MP5-SD variants cannot collapse or mislabel.
9. Add schema version, build/capture provenance, and explicit coverage metadata to the weapons catalog while retaining existing row fields for viewer compatibility.
10. Document artifact contracts and the public ingestion API.

## Download tab

Use canonical lowercase `/data/...` URLs. Replace the case-mismatched `data/Patterns/...` links with the actual `data/patterns/...` path. Keep current card UI and names. The page is served inside an iframe `srcDoc`; use site-relative URLs so downloads work on Vercel and local viewer mode. A missing optional file is rendered as unavailable rather than a broken link. Keep full-dump download behavior intact.

## Vercel API

Add Next.js route handlers under `site/app/api`:

- `GET /api/health`: liveness and configured adapter status, never secrets.
- `GET /api/manifest`: current manifest/build metadata.
- `GET /api/index`: machine-readable endpoint/dataset index.
- `POST /api/ingest`: authenticated dump publication.

`POST /api/ingest` requires `Authorization: Bearer $INGEST_TOKEN`. It accepts JSON only, caps request size, validates the envelope and known dataset names, rejects path traversal and executable/unknown content, and requires a matching build/session manifest. It writes through a server-only adapter. The default adapter is GitHub Contents API, configured by `GITHUB_TOKEN`, `GITHUB_REPOSITORY`, and `GITHUB_BRANCH`; it creates an atomic commit per accepted dump. Vercel’s ephemeral filesystem is never treated as durable storage. The adapter is isolated behind a small interface so Vercel Blob can replace it later without changing the route contract.

Responses are JSON with explicit status. Authentication failures, malformed payloads, unsupported datasets, size violations, and adapter failures receive distinct 4xx/5xx responses. No token or raw upstream error is echoed. CORS is restricted to the site origin; agents use server-to-server calls. Public GET routes may be readable, but ingest is never public.

Configuration:

- `INGEST_TOKEN` required only for POST.
- `GITHUB_TOKEN` required for default write adapter.
- `GITHUB_REPOSITORY=owner/name`.
- `GITHUB_BRANCH=main`.
- `NEXT_PUBLIC_SITE_ORIGIN` optional allowlist origin.
- `.env.example` documents names only; secret values remain ignored.

## Data integrity

Validate before publication. Reject malformed JSON, inconsistent build numbers, unknown dataset names, duplicate path keys, oversized values, and unsafe names. Preserve a private diagnostic address outside the public catalog. Weapons retain gameplay VData only; skin/economy records are out of scope until a trusted item-definition source exists.

## Tests and verification

- Rust unit tests for enum size selection, weapon identity/deduplication, pattern aliases, unresolved RVA representation, and offset rendering.
- Node/Next tests or a small runnable self-check for API auth, allowlists, size limits, and GitHub adapter request shape.
- `npm run build`.
- `cargo fmt --check`.
- `cargo test`.
- Static checks that every Download URL maps to a checked-in file.
- Inspect final diff, commit locally, then push only to `cacto` remote. Do not push `origin` unless explicitly requested.

## Deliberate simplifications

No Discord bot. No public write endpoint. No filesystem persistence on Vercel. No skin/media catalog without a trusted source. No anti-cheat evasion features. Add Blob/KV only when a real operational need appears.
