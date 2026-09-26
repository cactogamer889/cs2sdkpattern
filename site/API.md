# Server API

All routes are implemented **inside the app as Next.js App Router route handlers** (`site/app/api/*/route.ts`, all logic in `site/lib/api.mjs`). The site needs **no separate Vercel API project, no serverless-function configuration, and no external service**: Vercel only builds and serves the Next.js app, and every `/api/*` path below is one in-app route handler. People push/contribute directly from the hosted site through these handlers.

Routes:

- `GET /api/health` — liveness, published-manifest availability, and boolean adapter configuration status.
- `GET /api/manifest` — the current build/session manifest.
- `GET /api/index` — the fixed dataset index and endpoint names.
- `POST /api/ingest` — authenticated publication of one dataset.
- `POST /api/contributions` — authenticated submission of pattern contributions (this page). `GET /api/contributions` returns `405 method_not_allowed` (`Allow: POST, OPTIONS`), the same read-only method policy `/api/ingest` uses.

## Contribution contract

Send JSON only (`Content-Type: application/json`); `Authorization: Bearer $INGEST_TOKEN` is required — the same token as ingest, so submissions are never open/unauthenticated. The body has exactly one key:

```json
{
  "contributions": [
    {
      "name": "dwEntityList",
      "module": "client.dll",
      "pattern": "48 8B 05 ?? ?? ?? ?? 48 8B 0C C1",
      "resolve": "riprel"
    }
  ]
}
```

Field rules (validated in this order):

- `name` — required, string, `^[A-Za-z0-9_.-]{1,64}$`.
- `module` — required, safe module filename as in ingest pattern validation (`^[A-Za-z0-9][A-Za-z0-9_.-]*\.dll$`, ≤128 characters, no `..`).
- `pattern` — required, IDA-style needle exactly as `src/patterns/mod.rs` parses it: whitespace-separated tokens of `?`, `??`, or exactly two hex digits; trimmed, ≤1024 characters, no control characters.
- `resolve` — optional, one of `raw`, `riprel`, `rel32`; defaults to `raw`.
- No other fields are accepted; no `__proto__`/`constructor`/`prototype` keys.

Limits: 4 MiB request body (`request_too_large`), ≤64 contributions per request and ≤128 KiB serialized submission (`contributions_too_large`), 64 JSON nesting levels, stored queue capped at 5000 records and 3 MiB (`dataset_too_large`).

Safety: any path-bearing key or value (client-supplied filesystem path, filename, destination) is rejected as `client_path_not_allowed` — the server maps the dataset to the one fixed repository path `site/public/data/contributions/contributions.json` and never accepts a path, filename, or destination from the client. Validation runs **before** any GitHub call, so rejected input never reaches the adapter. Accepted contributions are appended (existing records preserved, oldest dropped beyond the 5000-record cap) through the same GitHub Contents API adapter as ingest — one commit per request. The `contributions` dataset appears in `/api/index` with `ingestible: false`; `/api/ingest` cannot overwrite it.

Success (`201`, `no-store`):

```json
{
  "status": "accepted",
  "accepted": 1,
  "stored": 1,
  "dataset": "contributions",
  "build_number": 14183,
  "session_id": "2026-09-24T13:36:11.050011700-03:00"
}
```

Error codes for `POST /api/contributions` (standard envelope `{ "status": "error", "error": <code>, "message": ... }`):

| `error` code | status | meaning |
| --- | --- | --- |
| `unauthorized` | 401 | missing or incorrect bearer token |
| `ingest_not_configured` | 503 | `INGEST_TOKEN` missing/invalid server-side |
| `unsupported_media_type` | 415 | content type is not `application/json` |
| `request_too_large` | 413 | body exceeds `MAX_REQUEST_BYTES` (4 MiB) |
| `invalid_json`, `empty_body`, `duplicate_json_keys` | 400 | malformed JSON body |
| `invalid_envelope` | 400 | body not an object, missing/empty/non-array `contributions`, or unknown top-level field |
| `client_path_not_allowed` | 400 / 422 | path-like key (envelope) or path-like value (item field) |
| `invalid_contribution` | 422 | invalid `name`, `module`, `pattern`, `resolve`, or unsupported/missing item field |
| `contributions_too_large` | 413 | >64 items or >128 KiB serialized |
| `dataset_too_large` | 413 | merged stored queue would exceed 3 MiB |
| `adapter_not_configured` | 503 | GitHub publication not configured |
| `adapter_failure` | 502 | GitHub Contents API failure |
| `manifest_unavailable` | 503 | no published manifest to attach build/session to |
| `session_mismatch` | 409 | manifest changed during publication |
| `method_not_allowed` | 405 | any method other than `POST`/`OPTIONS` on this route |

## Ingest contract

Send JSON only (`Content-Type: application/json`) with one dataset per request:

```json
{
  "manifest": {
    "build_number": 14183,
    "session_id": "2026-09-24T13:36:11.050011700-03:00"
  },
  "dataset": "patterns",
  "content": { "patterns": [] }
}
```

`Authorization: Bearer $INGEST_TOKEN` is required. For normal datasets, the manifest must match the build and session currently published by the site. The fixed `manifest` dataset is the authenticated bootstrap path for a new build/session: its content must match the envelope and be a valid manifest. Dataset names are an allowlist; the server maps each name to a fixed repository path. Client filesystem paths, extensions, and output destinations are rejected. One successful dataset is one GitHub Contents API commit.

Limits: 4 MiB request body, 3 MiB serialized dataset, 64 JSON nesting levels. `/api/index` marks artifacts requiring a future chunked or sanitized publication path as `ingestible: false`; current `snapshot.json`, `interfaces/vtables.json`, `schemas/schemas.json`, `comparison.json`, and `offsets_all.json` are deferred, and `contributions/contributions.json` is published only through `POST /api/contributions`, never `/api/ingest`. JavaScript-unsafe integers are rejected; producers must emit u64 values as decimal strings or `null`. Unknown root fields, unsafe dataset names, malformed JSON, duplicate/inconsistent metadata, and non-JSON content are rejected. Nested dataset records preserve the producer's domain-specific schema. `available` and byte counts in `/api/index` describe the checked-in deployment snapshot; a GitHub publication becomes publicly readable after the corresponding deployment. No skin/economy records or private diagnostic addresses are added by this API.

## Configuration

Set `INGEST_TOKEN` (authenticates both `POST /api/ingest` and `POST /api/contributions`), `GITHUB_TOKEN`, `GITHUB_REPOSITORY=owner/name`, and `GITHUB_BRANCH` (default `main`) in the Vercel server environment. `NEXT_PUBLIC_SITE_ORIGIN` is an optional exact HTTP(S) origin allowed for browser CORS. No secret value is returned by any route.

Public GET responses are short-lived cacheable JSON. Ingest responses are `no-store`; CORS is emitted only for the exact configured origin. Auth, validation, configuration, and adapter failures return distinct JSON status codes without upstream response bodies or tokens.
