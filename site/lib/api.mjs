import { readFile, stat } from 'node:fs/promises';
import path from 'node:path';
import { Buffer } from 'node:buffer';
import { timingSafeEqual } from 'node:crypto';

export const MAX_REQUEST_BYTES = 4 * 1024 * 1024;
export const MAX_DATASET_BYTES = 3 * 1024 * 1024;
const MAX_MANIFEST_BYTES = 1024 * 1024;
const MAX_GITHUB_RESPONSE_BYTES = 8 * 1024 * 1024;
const MAX_JSON_DEPTH = 64;
const MAX_JSON_NODES = 250_000;
const MAX_JSON_STRING_BYTES = 2 * 1024 * 1024;
const GITHUB_API = 'https://api.github.com';

const hasOwn = (value, key) => Object.prototype.hasOwnProperty.call(value, key);
const isRecord = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);

const DATASETS = {
  manifest: Object.freeze({ file: 'manifest.json', publicPath: '/data/manifest.json' }),
  snapshot: Object.freeze({ file: 'snapshot.json', publicPath: '/data/snapshot.json' }),
  patterns: Object.freeze({ file: 'patterns/patterns.json', publicPath: '/data/patterns/patterns.json' }),
  contributions: Object.freeze({ file: 'contributions/contributions.json', publicPath: '/data/contributions/contributions.json' }),
  offsets: Object.freeze({ file: 'offsets/offsets.json', publicPath: '/data/offsets/offsets.json' }),
  offsets_all: Object.freeze({ file: 'offsets/offsets_all.json', publicPath: '/data/offsets/offsets_all.json' }),
  buttons: Object.freeze({ file: 'buttons.json', publicPath: '/data/buttons.json' }),
  entities: Object.freeze({ file: 'entities/entities.json', publicPath: '/data/entities/entities.json' }),
  gameevents: Object.freeze({ file: 'gameevents/gameevents.json', publicPath: '/data/gameevents/gameevents.json' }),
  protobufs: Object.freeze({ file: 'protobufs/protobufs.json', publicPath: '/data/protobufs/protobufs.json' }),
  convars: Object.freeze({ file: 'convars/convars.json', publicPath: '/data/convars/convars.json' }),
  schemas: Object.freeze({ file: 'schemas/schemas.json', publicPath: '/data/schemas/schemas.json' }),
  vtables: Object.freeze({ file: 'interfaces/vtables.json', publicPath: '/data/interfaces/vtables.json' }),
  interfaces: Object.freeze({ file: 'interfaces/vtables.json', publicPath: '/data/interfaces/vtables.json' }),
  weapons: Object.freeze({ file: 'weapons/weapons.json', publicPath: '/data/weapons/weapons.json' }),
  engine_structs: Object.freeze({ file: 'engine/engine_structs.json', publicPath: '/data/engine/engine_structs.json' }),
  verified_features: Object.freeze({ file: 'verified_features.json', publicPath: '/data/verified_features.json' }),
  comparison: Object.freeze({ file: 'comparison.json', publicPath: '/data/comparison.json' }),
};

export const DATASET_DEFINITIONS = Object.freeze(
  Object.fromEntries(Object.entries(DATASETS).map(([name, definition]) => [name, Object.freeze(definition)])),
);

const FORBIDDEN_PATH_KEYS = new Set([
  'path', 'paths', 'file', 'files', 'filename', 'filenames', 'directory', 'dir',
  'destination', 'target', 'target_path', 'output_path', 'storage_path', 'repo_path',
]);

// These artifacts are exposed publicly but require a future chunked or sanitized publication path.
// `contributions` is excluded from /api/ingest because its dedicated append-only
// publication path is POST /api/contributions, never a wholesale dataset overwrite.
const DEFERRED_DATASETS = new Set(['snapshot', 'schemas', 'vtables', 'interfaces', 'comparison', 'offsets_all', 'contributions']);
const DATASET_EXTRA_PATH_KEYS = Object.freeze({ comparison: new Set(['csgo_root', 'cs2_root']) });
const PROTOBUF_DOMAIN_PATH_KEYS = new Set(['filename', 'dir', 'files', 'file']);

const SAFE_FILENAME_KEYS = new Set(['process', 'module', 'modules', 'module_name']);
const PATTERN_ITEM_KEYS = new Set(['name', 'module', 'resolve', 'va', 'rva', 'pattern', 'bytes', 'pattern_synth', 'prototype']);
const PATTERN_RESOLVE_VALUES = new Set(['raw', 'riprel', 'rel32']);

// Community pattern contributions (POST /api/contributions).
export const MAX_CONTRIBUTIONS_PER_REQUEST = 64;
const MAX_CONTRIBUTIONS_STORED = 5000;
const MAX_CONTRIBUTION_BYTES = 128 * 1024;
const MAX_CONTRIBUTION_PATTERN_CHARS = 1024;
const CONTRIBUTION_ENVELOPE_KEYS = new Set(['contributions']);
const CONTRIBUTION_ITEM_KEYS = new Set(['name', 'module', 'pattern', 'resolve']);

function looksLikeFilesystemPath(value, { allowBareFilename = false, pathBearing = false, allowRelativePath = false } = {}) {
  if (typeof value !== 'string') return false;
  const normalized = value.trim();
  if (!normalized) return false;
  if (/^(?:~[\\/]?|[\\/]{2}|[\\/]|file:(?:[\\/]|\/\/))/i.test(normalized)) return true;
  if (/^[A-Za-z]:[\\/]/.test(normalized)) return true;
  if (pathBearing && /^[A-Za-z][A-Za-z0-9+.-]*:\/\//i.test(normalized)) return true;
  if (pathBearing && /^[A-Za-z]:[^\\/]/.test(normalized)) return true;
  if (pathBearing && !allowRelativePath && /[\\/]/.test(normalized)) return true;
  if (/(?:^|[\\/])\.\.?([\\/]|$)/.test(normalized)) return true;
  return !allowBareFilename && /\.(?:exe|com|scr|bat|cmd|ps1|msi|dll|sys|so|dylib|zip|7z|rar|tar|gz|bz2|xz|json|env|ini|cfg|conf|yaml|yml|toml|xml|pem|key|pdb|log)(?:\s*)$/i.test(normalized);
}

function hasBinaryMagic(bytes) {
  if (!bytes || bytes.length < 2) return false;
  return bytes[0] === 0x4d && bytes[1] === 0x5a
    || bytes[0] === 0x50 && bytes[1] === 0x4b && bytes[2] === 0x03 && bytes[3] === 0x04
    || bytes[0] === 0x7f && bytes.toString('ascii', 1, 4) === 'ELF'
    || bytes[0] === 0x52 && bytes.toString('ascii', 1, 4) === 'ar!'
    || bytes[0] === 0x37 && bytes[1] === 0x7a && bytes[2] === 0xbc && bytes[3] === 0xaf && bytes[4] === 0x27 && bytes[5] === 0x1c
    || bytes[0] === 0x1f && (bytes[1] === 0x8b || bytes[1] === 0x9d || bytes[1] === 0xa0);
}

function looksLikeBinary(value) {
  if (typeof value !== 'string' || !value) return false;
  const normalized = value.trim();
  if (/^(?:MZ|PE\x00\x00)/i.test(normalized)) return true;
  if (hasBinaryMagic(Buffer.from(normalized, 'binary'))) return true;
  if (/^[A-Fa-f0-9]+$/.test(normalized) && normalized.length % 2 === 0 && normalized.length >= 8) {
    try {
      if (hasBinaryMagic(Buffer.from(normalized, 'hex'))) return true;
    } catch {
      return false;
    }
  }
  const compact = normalized.replace(/\s+/g, '');
  if (compact.length >= 4 && compact.length % 4 === 0 && /^[A-Za-z0-9+/]+={0,2}$/.test(compact)) {
    try {
      if (hasBinaryMagic(Buffer.from(compact, 'base64'))) return true;
    } catch {
      return false;
    }
  }
  return false;
}

function isSafeModuleName(value) {
  return typeof value === 'string' && value.length <= 128 && /^[A-Za-z0-9][A-Za-z0-9_.-]*\.dll$/i.test(value) && !value.includes('..');
}

function isSafeName(value) {
  return typeof value === 'string' && value.length > 0 && value.length <= 256 && !/[\\/\u0000-\u001f\u007f]/.test(value) && !['__proto__', 'constructor', 'prototype'].includes(value);
}

function isSafeDisplayName(value) {
  return typeof value === 'string' && value.length > 0 && value.length <= 256 && !/[\u0000-\u001f\u007f]/.test(value) && !['__proto__', 'constructor', 'prototype'].includes(value);
}

const ENVELOPE_KEYS = new Set(['manifest', 'dataset', 'content', 'build_number', 'session_id', 'generated_at']);
const MANIFEST_KEYS = new Set([
  'build_number', 'session_id', 'generated_at', 'process', 'modules', 'offsets_ok', 'signatures_ok',
  'signature_counts', 'snapshot_schema_version', 'snapshot_symbols', 'snapshot_relations', 'stages',
]);
const MANIFEST_STAGE_KEYS = new Set(['name', 'status', 'counts']);
const MANIFEST_STAGE_COUNT_KEYS = new Set(['found', 'total', 'symbols', 'relations', 'messages']);

export class ApiError extends Error {
  constructor(code, status, message) {
    super(message);
    this.name = 'ApiError';
    this.code = code;
    this.status = status;
  }
}

function fail(code, status, message) {
  throw new ApiError(code, status, message);
}

function isSafeToken(value) {
  return typeof value === 'string' && value.length > 0 && value.length <= 512 && !/[\u0000-\u001f\u007f\s]/.test(value);
}

function isSafeSessionId(value) {
  return typeof value === 'string'
    && value.length > 0
    && value.length <= 128
    && /^[A-Za-z0-9][A-Za-z0-9._:+-]*$/.test(value)
    && !value.includes('..');
}

function isSafeBuildNumber(value) {
  return typeof value === 'number' && Number.isSafeInteger(value) && value > 0 && value <= 0xffffffff;
}

function isSafeNonNegativeInteger(value) {
  return typeof value === 'number' && Number.isSafeInteger(value) && value >= 0;
}

function isSafeTimestamp(value) {
  return typeof value === 'string'
    && value.length > 0
    && value.length <= 80
    && !/[\u0000-\u001f\u007f]/.test(value)
    && Number.isFinite(Date.parse(value));
}

function appendVary(headers, value) {
  const current = headers.get('Vary');
  if (!current) {
    headers.set('Vary', value);
    return;
  }
  const values = current.split(',').map((item) => item.trim()).filter(Boolean);
  if (!values.some((item) => item.toLowerCase() === value.toLowerCase())) values.push(value);
  headers.set('Vary', values.join(', '));
}

export function getAllowedOrigin(env = process.env) {
  const raw = typeof env.NEXT_PUBLIC_SITE_ORIGIN === 'string' ? env.NEXT_PUBLIC_SITE_ORIGIN.trim() : '';
  if (!raw) return undefined;
  try {
    const parsed = new URL(raw);
    if (!['http:', 'https:'].includes(parsed.protocol)) return undefined;
    if (parsed.username || parsed.password || parsed.search || parsed.hash) return undefined;
    if (parsed.pathname !== '/' && parsed.pathname !== '') return undefined;
    return parsed.origin;
  } catch {
    return undefined;
  }
}

export function isOriginAllowed(origin, env = process.env) {
  const allowed = getAllowedOrigin(env);
  if (!allowed || typeof origin !== 'string' || origin.length > 2048) return false;
  return origin === allowed;
}

function securityHeaders() {
  return {
    'Content-Type': 'application/json; charset=utf-8',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
    'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'",
  };
}

function responseHeaders({ request, env = process.env, cacheControl = 'no-store', cors = true } = {}) {
  const headers = new Headers(securityHeaders());
  headers.set('Cache-Control', cacheControl);
  if (cors) {
    const allowed = getAllowedOrigin(env);
    const origin = request?.headers?.get?.('origin');
    if (allowed) {
      appendVary(headers, 'Origin');
      if (origin === allowed) headers.set('Access-Control-Allow-Origin', allowed);
    }
  }
  return headers;
}

export function jsonResponse(body, status, request, options = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: responseHeaders({ request, ...options }),
  });
}

function errorResponse(error, request, options = {}) {
  const known = error instanceof ApiError;
  const status = known ? error.status : 500;
  const body = {
    status: 'error',
    error: known ? error.code : 'internal_error',
    message: known ? error.message : 'internal server error',
  };
  return jsonResponse(body, status, request, { cacheControl: 'no-store', ...options });
}

function publicJsonResponse(body, request, env = process.env) {
  return jsonResponse(body, 200, request, {
    env,
    cors: true,
    cacheControl: 'public, max-age=60, s-maxage=300, stale-while-revalidate=86400',
  });
}

export function methodNotAllowed(request, allowedMethods, { env = process.env, cors = true } = {}) {
  const headers = responseHeaders({ request, env, cors, cacheControl: 'no-store' });
  headers.set('Allow', Array.isArray(allowedMethods) ? allowedMethods.join(', ') : String(allowedMethods));
  return new Response(JSON.stringify({ status: 'error', error: 'method_not_allowed', message: 'method is not allowed' }), {
    status: 405,
    headers,
  });
}

function sessionIdFromManifest(manifest) {
  if (!isRecord(manifest)) return undefined;
  if (hasOwn(manifest, 'session_id')) return isSafeSessionId(manifest.session_id) ? manifest.session_id : undefined;
  if (isSafeTimestamp(manifest.generated_at)) return manifest.generated_at;
  return undefined;
}

function isUsablePublishedManifest(value) {
  return isRecord(value) && isSafeBuildNumber(value.build_number) && Boolean(sessionIdFromManifest(value));
}

function safeManifest(manifest) {
  const result = {
    build_number: isSafeBuildNumber(manifest.build_number) ? manifest.build_number : null,
    session_id: sessionIdFromManifest(manifest) ?? null,
  };
  if (isSafeTimestamp(manifest.generated_at)) result.generated_at = manifest.generated_at;
  if (typeof manifest.process === 'string' && manifest.process.length <= 128 && !/[\x00-\x1f\x7f/\\]/.test(manifest.process)) result.process = manifest.process;
  if (Array.isArray(manifest.modules)) result.modules = [...new Set(manifest.modules.filter(isSafeModuleName))].slice(0, 256);
  for (const key of ['offsets_ok', 'signatures_ok']) {
    if (typeof manifest[key] === 'boolean') result[key] = manifest[key];
  }
  if (isRecord(manifest.signature_counts)) {
    const counts = {};
    for (const key of ['found', 'total']) {
      if (isSafeNonNegativeInteger(manifest.signature_counts[key])) counts[key] = manifest.signature_counts[key];
    }
    result.signature_counts = counts;
  }
  for (const key of ['snapshot_schema_version', 'snapshot_symbols', 'snapshot_relations']) {
    if (isSafeNonNegativeInteger(manifest[key])) result[key] = manifest[key];
  }
  if (Array.isArray(manifest.stages)) {
    result.stages = manifest.stages.filter(isRecord).slice(0, 128).map((stage) => {
      const safeStage = {};
      if (isSafeName(stage.name)) safeStage.name = stage.name;
      if (typeof stage.status === 'string' && stage.status.length <= 64 && !/[\u0000-\u001f\u007f/\\]/.test(stage.status)) safeStage.status = stage.status;
      if (isRecord(stage.counts)) {
        safeStage.counts = {};
        for (const [key, value] of Object.entries(stage.counts)) {
          if (MANIFEST_STAGE_COUNT_KEYS.has(key) && isSafeNonNegativeInteger(value)) safeStage.counts[key] = value;
        }
      }
      return safeStage;
    });
  }
  return result;
}

function fixedManifestPath(dataRoot) {
  return path.join(dataRoot, 'manifest.json');
}

async function readSmallJson(filePath, maxBytes, unavailableCode, { requireSession = false } = {}) {
  let info;
  try {
    info = await stat(filePath);
  } catch {
    fail(unavailableCode, 503, 'published manifest is unavailable');
  }
  if (!info.isFile() || info.size > maxBytes) fail(unavailableCode, 503, 'published manifest is unavailable');
  let raw;
  try {
    raw = await readFile(filePath, 'utf8');
  } catch {
    fail(unavailableCode, 503, 'published manifest is unavailable');
  }
  if (Buffer.byteLength(raw, 'utf8') > maxBytes) fail(unavailableCode, 503, 'published manifest is unavailable');
  try {
    rejectDuplicateJsonKeys(raw);
    const value = JSON.parse(raw);
    if (!isRecord(value) || !isSafeBuildNumber(value.build_number) || (requireSession && !sessionIdFromManifest(value))) {
      fail(unavailableCode, 503, 'published manifest is unavailable');
    }
    return value;
  } catch (error) {
    if (error instanceof ApiError) throw error;
    fail(unavailableCode, 503, 'published manifest is unavailable');
  }
}

async function loadPublicManifest({ dataRoot = path.join(process.cwd(), 'public', 'data') } = {}) {
  const manifest = await readSmallJson(fixedManifestPath(dataRoot), MAX_MANIFEST_BYTES, 'manifest_unavailable', { requireSession: true });
  let copiedAt = null;
  try {
    const build = await readSmallJson(path.join(dataRoot, '_build.json'), MAX_MANIFEST_BYTES, 'build_info_unavailable');
    if (isSafeTimestamp(build.copied_at)) copiedAt = build.copied_at;
  } catch (error) {
    if (!(error instanceof ApiError && error.code === 'build_info_unavailable')) throw error;
  }
  return { manifest, copiedAt };
}

async function loadPublishedManifest({ env = process.env, dataRoot, adapter, fetchImpl } = {}) {
  if (adapter && typeof adapter.readManifest === 'function') return adapter.readManifest();
  const publicationAdapter = createPublicationAdapter(env, fetchImpl);
  if (publicationAdapter) return publicationAdapter.readManifest();
  return (await loadPublicManifest({ dataRoot })).manifest;
}

function assertSafeJsonValue(value, { extraForbiddenKeys = new Set(), allowedPathKeys = new Set(), dataset } = {}) {
  const stack = [{ value, depth: 0, allowedPathKeys, allowBareFilename: false, pathBearing: false, allowRelativePath: false }];
  let nodes = 0;
  while (stack.length > 0) {
    const current = stack.pop();
    nodes += 1;
    if (nodes > MAX_JSON_NODES) fail('invalid_content', 422, 'dataset content is too complex');
    const item = current.value;
    if (current.depth > MAX_JSON_DEPTH) fail('invalid_content', 422, 'dataset content is too deeply nested');
    if (item === null || typeof item === 'boolean') continue;
    if (typeof item === 'number') {
      if (!Number.isFinite(item) || (Number.isInteger(item) && !Number.isSafeInteger(item))) {
        fail('invalid_content', 422, 'dataset content contains a number that cannot be represented safely');
      }
      continue;
    }
    if (typeof item === 'string') {
      if (Buffer.byteLength(item, 'utf8') > MAX_JSON_STRING_BYTES) fail('dataset_too_large', 413, 'dataset content is too large');
      if (looksLikeFilesystemPath(item, { allowBareFilename: current.allowBareFilename, pathBearing: current.pathBearing, allowRelativePath: current.allowRelativePath }) || looksLikeBinary(item) || /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/.test(item)) fail('client_path_not_allowed', 422, 'filesystem paths or binary payloads are not accepted');
      continue;
    }
    if (Array.isArray(item)) {
      for (const child of item) stack.push({ value: child, depth: current.depth + 1, allowedPathKeys: current.allowedPathKeys, allowBareFilename: current.allowBareFilename, pathBearing: current.pathBearing, allowRelativePath: current.allowRelativePath });
      continue;
    }
    if (!isRecord(item)) fail('invalid_content', 422, 'dataset content is not valid JSON');
    for (const key of Object.keys(item)) {
      if (key === '__proto__' || key === 'constructor' || key === 'prototype') fail('invalid_content', 422, 'dataset content contains an unsafe key');
      const keyLower = key.trim().toLowerCase();
      const allowBareFilename = SAFE_FILENAME_KEYS.has(keyLower);
      const moduleMapKey = DATASET_MODULE_MAPS.has(dataset) && isSafeModuleName(key);
      const allowed = allowedPathKeys.has(key) || allowedPathKeys.has(keyLower);
      const pathKey = !moduleMapKey && (FORBIDDEN_PATH_KEYS.has(key) || FORBIDDEN_PATH_KEYS.has(keyLower)
        || /^(?:path|paths|file|files|filename|filenames|file_path|filepath|directory|dir|destination|target|target_path|output_path|storage_path|repo_path|source_path|root)$/.test(keyLower)
        || looksLikeFilesystemPath(key, { pathBearing: true }));
      if ((pathKey || extraForbiddenKeys.has(key) || extraForbiddenKeys.has(keyLower)) && !allowed) fail('client_path_not_allowed', 422, 'filesystem paths or unsafe keys are not accepted');
      if (/[\u0000-\u001f\u007f]/.test(key)) fail('client_path_not_allowed', 422, 'filesystem paths or unsafe keys are not accepted');
      const filenameValue = typeof item[key] === 'string' && isSafeModuleName(item[key]);
      const rootPatternsModules = dataset === 'patterns' && current.depth === 0 && keyLower === 'modules' && Array.isArray(item[key]);
      const patternModuleValue = dataset === 'patterns' && (keyLower === 'module' || keyLower === 'module_name') && filenameValue;
      const scopedBareFilename = allowBareFilename && (dataset === 'manifest' || patternModuleValue || (rootPatternsModules && item[key].every((entry) => typeof entry === 'string' && isSafeModuleName(entry))));
      const pathBearing = !moduleMapKey && (pathKey || (dataset === 'patterns' && keyLower === 'resolve'));
      const allowRelativePath = allowed;
      stack.push({ value: item[key], depth: current.depth + 1, allowedPathKeys: current.allowedPathKeys, allowBareFilename: scopedBareFilename, pathBearing, allowRelativePath });
    }
  }
}

const DATASET_MODULE_MAPS = new Set(['offsets', 'buttons', 'protobufs', 'schemas']);
const DATASET_NUMERIC_MAPS = new Set(['buttons']);

const DATASET_ROOT_KEYS = Object.freeze({
  patterns: ['patterns'],
  entities: ['entities'],
  weapons: ['weapons'],
  engine_structs: ['structs'],
  verified_features: ['features'],
  convars: ['convars', 'commands'],
  gameevents: ['events'],
  comparison: ['features', 'feature_pairs', 'categories'],
});

const DATASET_BUILD_FIELDS = Object.freeze({
  entities: 'build_number',
  weapons: 'build_number',
  engine_structs: 'build_number',
  verified_features: 'cs2_build',
  convars: 'build_number',
  gameevents: 'build_number',
});

const DATASET_COUNT_FIELDS = Object.freeze({
  patterns: new Set(['total_scanned', 'found', 'missing']),
  entities: new Set(['class_count', 'entity_count']),
  weapons: new Set(['weapon_count']),
  engine_structs: new Set(['struct_count']),
  verified_features: new Set(['feature_count']),
  convars: new Set(['command_count', 'convar_count']),
  gameevents: new Set(['event_count']),
});

const DATASET_ROOT_ALLOWLIST = Object.freeze({
  patterns: new Set(['total_scanned', 'found', 'missing', 'modules', 'missing_names', 'patterns', 'build_number', 'generated_at', 'session_id']),
  entities: new Set(['build_number', 'generated_at', 'session_id', 'by_class', 'class_count', 'entities', 'entity_count', 'note']),
  weapons: new Set(['build_number', 'generated_at', 'session_id', 'note', 'weapon_count', 'weapons']),
  engine_structs: new Set(['build_number', 'generated_at', 'session_id', 'note', 'struct_count', 'structs']),
  verified_features: new Set(['cs2_build', 'generated_at', 'session_id', 'feature_count', 'features']),
  convars: new Set(['build_number', 'generated_at', 'session_id', 'command_count', 'commands', 'convar_count', 'convars']),
  gameevents: new Set(['build_number', 'generated_at', 'session_id', 'event_count', 'events']),
  buttons: null,
  offsets: null,
  protobufs: null,
  manifest: null,
});

const DATASET_ARRAY_REQUIREMENTS = Object.freeze({
  patterns: { key: 'patterns', itemKeys: ['name', 'module', 'resolve'] },
  entities: { key: 'entities', itemKeys: ['classname', 'index'] },
  weapons: { key: 'weapons', itemKeys: ['name'] },
  engine_structs: { key: 'structs', itemKeys: ['name'] },
  verified_features: { key: 'features', itemKeys: ['name'] },
  convars: { key: 'convars', itemKeys: ['name'] },
  gameevents: { key: 'events', itemKeys: ['name'] },
});

function requireDatasetArray(value, requirement, dataset) {
  if (!Array.isArray(value)) fail('invalid_content', 422, `${dataset} content has an invalid ${requirement.key}`);
  for (const item of value) {
    if (!isRecord(item) || requirement.itemKeys.some((key) => !hasOwn(item, key))) fail('invalid_content', 422, `${dataset} content has an invalid ${requirement.key}`);
    const stringKeys = requirement.itemKeys.filter((key) => !(dataset === 'entities' && key === 'index'));
    if (stringKeys.some((key) => typeof item[key] !== 'string' || item[key].length === 0)) fail('invalid_content', 422, `${dataset} content has an invalid ${requirement.key}`);
    const nameKey = stringKeys.find((key) => key === 'name' || key === 'classname');
    if (nameKey && !(dataset === 'verified_features' ? isSafeDisplayName(item[nameKey]) : isSafeName(item[nameKey]))) fail('invalid_content', 422, `${dataset} content has an invalid ${requirement.key}`);
    if (dataset === 'patterns' && (!isSafeModuleName(item.module) || !PATTERN_RESOLVE_VALUES.has(item.resolve) || Object.keys(item).some((key) => !PATTERN_ITEM_KEYS.has(key)))) fail('invalid_content', 422, `${dataset} content has an invalid ${requirement.key}`);
    if (dataset === 'entities' && (!Number.isSafeInteger(item.index) || item.index < 0)) fail('invalid_content', 422, `${dataset} content has an invalid ${requirement.key}`);
  }
}

function validateDatasetShape(dataset, content) {
  if (!isRecord(content)) fail('invalid_content', 422, 'dataset content must be a JSON object');
  const keys = Object.keys(content);
  if (keys.length === 0) fail('invalid_content', 422, 'dataset content is empty');
  const required = DATASET_ROOT_KEYS[dataset];
  for (const [key, value] of Object.entries(content)) {
    if (DATASET_COUNT_FIELDS[dataset]?.has(key) && !isSafeNonNegativeInteger(value)) fail('invalid_content', 422, `dataset content has an invalid ${key}`);
  }
  if (required) {
    if (!required.some((key) => hasOwn(content, key))) fail('invalid_content', 422, 'dataset content has an invalid root shape');
    for (const key of required) if (hasOwn(content, key) && !Array.isArray(content[key])) fail('invalid_content', 422, 'dataset content has an invalid root shape');
  }
  const rootAllowlist = DATASET_ROOT_ALLOWLIST[dataset];
  if (rootAllowlist && keys.some((key) => !rootAllowlist.has(key))) fail('invalid_content', 422, 'dataset content contains an unsupported field');
  const arrayRequirement = DATASET_ARRAY_REQUIREMENTS[dataset];
  let arrayKey;
  if (arrayRequirement) {
    arrayKey = dataset === 'convars' && !hasOwn(content, 'convars') && hasOwn(content, 'commands') ? 'commands' : arrayRequirement.key;
    requireDatasetArray(content[arrayKey], arrayRequirement, dataset);
  }
  if (dataset === 'patterns') {
    if (hasOwn(content, 'modules') && (!Array.isArray(content.modules) || content.modules.length > 256 || content.modules.some((item) => !isSafeModuleName(item)))) fail('invalid_content', 422, 'patterns content has invalid modules');
    if (hasOwn(content, 'missing_names') && (!Array.isArray(content.missing_names) || content.missing_names.length > 100000 || content.missing_names.some((item) => !isSafeName(item)))) fail('invalid_content', 422, 'patterns content has invalid missing_names');
  }
  if (dataset === 'gameevents') {
    for (const event of content.events) {
      if (hasOwn(event, 'id') && !isSafeNonNegativeInteger(event.id)) fail('invalid_content', 422, 'gameevents content has an invalid event id');
      if (hasOwn(event, 'local') && typeof event.local !== 'boolean') fail('invalid_content', 422, 'gameevents content has an invalid local flag');
      if (hasOwn(event, 'fields') && (!Array.isArray(event.fields) || event.fields.length > 256 || event.fields.some((field) => !isRecord(field) || !isSafeName(field.name) || typeof field.type !== 'string' || typeof field.description !== 'string'))) fail('invalid_content', 422, 'gameevents content has invalid fields');
    }
  }
  if (dataset === 'convars') {
    for (const convar of content[arrayKey]) {
      if (hasOwn(convar, 'type_id') && !isSafeNonNegativeInteger(convar.type_id)) fail('invalid_content', 422, 'convars content has an invalid type_id');
      if (hasOwn(convar, 'flag_names') && (!Array.isArray(convar.flag_names) || convar.flag_names.some((item) => typeof item !== 'string' || item.length === 0))) fail('invalid_content', 422, 'convars content has invalid flag_names');
    }
  }
  if (DATASET_MODULE_MAPS.has(dataset)) {
    if (!keys.every((key) => /^[A-Za-z0-9][A-Za-z0-9_.-]*\.dll$/i.test(key) && !key.includes('..'))) fail('invalid_content', 422, 'dataset content has an invalid module map');
    if (!keys.every((key) => isRecord(content[key]))) fail('invalid_content', 422, 'dataset content has an invalid module map');
    if (DATASET_NUMERIC_MAPS.has(dataset)) {
      for (const value of Object.values(content)) {
        for (const item of Object.values(value)) {
          if (typeof item !== 'number' || !Number.isSafeInteger(item) || item < 0) fail('invalid_content', 422, 'dataset content has an invalid module map');
        }
      }
    }
  }
  const buildField = DATASET_BUILD_FIELDS[dataset];
  if (buildField && !hasOwn(content, buildField)) fail('invalid_content', 422, 'dataset content is missing build metadata');
}

function validateManifestContent(content, manifest) {
  if (!isRecord(content) || !isSafeBuildNumber(content.build_number) || !(isSafeSessionId(content.session_id) || isSafeTimestamp(content.generated_at))) {
    fail('invalid_manifest', 422, 'manifest content is invalid');
  }
  for (const key of Object.keys(content)) {
    if (!MANIFEST_KEYS.has(key)) fail('invalid_manifest', 422, 'manifest content contains an unsupported field');
  }
  if (hasOwn(content, 'session_id') && !isSafeSessionId(content.session_id)) fail('invalid_manifest', 422, 'manifest content session is invalid');
  if (hasOwn(content, 'generated_at') && !isSafeTimestamp(content.generated_at)) fail('invalid_manifest', 422, 'manifest content timestamp is invalid');
  if (hasOwn(content, 'process') && (typeof content.process !== 'string' || content.process.length > 128 || /[\u0000-\u001f\u007f/\\]/.test(content.process))) fail('invalid_manifest', 422, 'manifest process is invalid');
  if (hasOwn(content, 'modules')) {
    if (!Array.isArray(content.modules) || content.modules.length > 256 || content.modules.some((item) => !isSafeModuleName(item)) || new Set(content.modules).size !== content.modules.length) {
      fail('invalid_manifest', 422, 'manifest modules are invalid');
    }
  }
  for (const key of ['offsets_ok', 'signatures_ok']) {
    if (hasOwn(content, key) && typeof content[key] !== 'boolean') fail('invalid_manifest', 422, `manifest ${key} is invalid`);
  }
  if (hasOwn(content, 'signature_counts')) {
    if (!isRecord(content.signature_counts) || Object.keys(content.signature_counts).some((key) => !['found', 'total'].includes(key)) || !['found', 'total'].every((key) => !hasOwn(content.signature_counts, key) || isSafeNonNegativeInteger(content.signature_counts[key]))) {
      fail('invalid_manifest', 422, 'manifest signature counts are invalid');
    }
  }
  for (const key of ['snapshot_schema_version', 'snapshot_symbols', 'snapshot_relations']) {
    if (hasOwn(content, key) && !isSafeNonNegativeInteger(content[key])) fail('invalid_manifest', 422, `manifest ${key} is invalid`);
  }
  if (hasOwn(content, 'stages')) {
    if (!Array.isArray(content.stages) || content.stages.length > 128) fail('invalid_manifest', 422, 'manifest stages are invalid');
    for (const stage of content.stages) {
      if (!isRecord(stage) || Object.keys(stage).some((key) => !MANIFEST_STAGE_KEYS.has(key)) || (hasOwn(stage, 'name') && !isSafeName(stage.name)) || (hasOwn(stage, 'status') && (typeof stage.status !== 'string' || stage.status.length > 64 || /[\u0000-\u001f\u007f/\\]/.test(stage.status))) || (hasOwn(stage, 'counts') && !isRecord(stage.counts))) {
        fail('invalid_manifest', 422, 'manifest stages are invalid');
      }
      if (isRecord(stage.counts) && Object.entries(stage.counts).some(([key, value]) => !MANIFEST_STAGE_COUNT_KEYS.has(key) || !isSafeNonNegativeInteger(value))) fail('invalid_manifest', 422, 'manifest stage counts are invalid');
    }
  }
  const normalized = safeManifest(content);
  const contentSession = hasOwn(content, 'session_id') ? content.session_id : content.generated_at;
  if (contentSession !== manifest.session_id || normalized.build_number !== manifest.build_number) fail('session_mismatch', 409, 'manifest content does not match its envelope');
  if ((content.generated_at === undefined) !== (manifest.generated_at === undefined) || content.generated_at !== manifest.generated_at) {
    fail('session_mismatch', 409, 'manifest timestamp does not match its envelope');
  }
  return normalized;
}

function validateIncomingManifest(value, currentManifest, { allowBuildChange = false } = {}) {
  if (!isRecord(value)) fail('invalid_manifest', 400, 'manifest must be an object');
  for (const key of Object.keys(value)) {
    if (FORBIDDEN_PATH_KEYS.has(key)) fail('client_path_not_allowed', 400, 'filesystem paths are not accepted');
    if (!MANIFEST_KEYS.has(key)) fail('invalid_manifest', 400, 'manifest contains an unsupported field');
  }
  if (!isSafeBuildNumber(value.build_number)) fail('invalid_manifest', 400, 'manifest build_number is invalid');
  if (hasOwn(value, 'session_id') && !isSafeSessionId(value.session_id)) fail('invalid_manifest', 400, 'manifest session_id is invalid');
  if (hasOwn(value, 'generated_at') && !isSafeTimestamp(value.generated_at)) fail('invalid_manifest', 400, 'manifest generated_at is invalid');
  if (hasOwn(value, 'modules') && (!Array.isArray(value.modules) || value.modules.length > 256 || value.modules.some((item) => !isSafeModuleName(item)) || new Set(value.modules).size !== value.modules.length)) fail('invalid_manifest', 400, 'manifest modules are invalid');
  if (hasOwn(value, 'process') && (typeof value.process !== 'string' || value.process.length > 128 || /[\u0000-\u001f\u007f/\\]/.test(value.process))) fail('invalid_manifest', 400, 'manifest process is invalid');
  for (const key of ['offsets_ok', 'signatures_ok']) {
    if (hasOwn(value, key) && typeof value[key] !== 'boolean') fail('invalid_manifest', 400, `manifest ${key} is invalid`);
  }
  for (const key of ['snapshot_schema_version', 'snapshot_symbols', 'snapshot_relations']) {
    if (hasOwn(value, key) && !isSafeNonNegativeInteger(value[key])) fail('invalid_manifest', 400, `manifest ${key} is invalid`);
  }
  assertSafeJsonValue(value, { dataset: 'manifest' });
  const sessionId = hasOwn(value, 'session_id') ? value.session_id : value.generated_at;
  if (!sessionId) fail('invalid_manifest', 400, 'manifest session_id is invalid');
  if (isRecord(currentManifest) && !allowBuildChange) {
    if (value.build_number !== currentManifest.build_number) fail('build_mismatch', 409, 'manifest build does not match the published build');
    const currentSession = sessionIdFromManifest(currentManifest);
    if (currentSession && currentSession !== sessionId) fail('session_mismatch', 409, 'manifest session does not match the published session');
    if (value.generated_at !== undefined && currentManifest.generated_at !== undefined && value.generated_at !== currentManifest.generated_at) {
      fail('session_mismatch', 409, 'manifest session does not match the published session');
    }
  }
  return { build_number: value.build_number, session_id: sessionId, generated_at: value.generated_at };
}

export function validateIngestEnvelope(value, currentManifest = undefined) {
  if (!isRecord(value)) fail('invalid_envelope', 400, 'request body must be a JSON object');
  for (const key of Object.keys(value)) {
    if (FORBIDDEN_PATH_KEYS.has(key)) fail('client_path_not_allowed', 400, 'filesystem paths are not accepted');
    if (!ENVELOPE_KEYS.has(key)) fail('invalid_envelope', 400, 'request envelope contains an unsupported field');
  }
  if (!hasOwn(value, 'manifest') || !hasOwn(value, 'dataset') || !hasOwn(value, 'content')) {
    fail('invalid_envelope', 400, 'manifest, dataset, and content are required');
  }
  if (typeof value.dataset !== 'string' || !/^[a-z][a-z0-9_]{0,63}$/.test(value.dataset) || value.dataset.includes('..')) {
    fail('unsafe_dataset', 422, 'dataset name is invalid');
  }
  if (!hasOwn(DATASET_DEFINITIONS, value.dataset)) fail('unsupported_dataset', 422, 'dataset is not supported');
  const manifest = validateIncomingManifest(value.manifest, currentManifest, { allowBuildChange: value.dataset === 'manifest' });
  if (hasOwn(value, 'build_number') && value.build_number !== manifest.build_number) {
    fail('build_mismatch', 409, 'envelope build does not match its manifest');
  }
  if (hasOwn(value, 'session_id') && value.session_id !== manifest.session_id) {
    fail('session_mismatch', 409, 'envelope session does not match its manifest');
  }
  if (hasOwn(value, 'generated_at') && value.generated_at !== manifest.generated_at) {
    fail('session_mismatch', 409, 'envelope session does not match its manifest');
  }
  if (value.content === null || value.content === undefined || typeof value.content === 'string' || typeof value.content === 'number' || typeof value.content === 'boolean') {
    fail('invalid_content', 422, 'dataset content must be a JSON object');
  }
  if (DEFERRED_DATASETS.has(value.dataset)) fail('dataset_not_ingestible', 422, 'dataset requires a future chunked publication path');
  if (isRecord(value.content) && hasOwn(value.content, 'build_number') && value.content.build_number !== manifest.build_number) {
    fail('build_mismatch', 409, 'dataset content build does not match its manifest');
  }
  if (isRecord(value.content) && hasOwn(value.content, 'session_id') && value.content.session_id !== manifest.session_id) {
    fail('session_mismatch', 409, 'dataset content session does not match its manifest');
  }
  assertSafeJsonValue(value.content, {
    extraForbiddenKeys: DATASET_EXTRA_PATH_KEYS[value.dataset] || new Set(),
    allowedPathKeys: value.dataset === 'protobufs' ? PROTOBUF_DOMAIN_PATH_KEYS : new Set(),
    dataset: value.dataset,
  });
  let content = value.content;
  if (value.dataset === 'manifest') {
    content = validateManifestContent(content, manifest);
  } else {
    validateDatasetShape(value.dataset, content);
    const buildField = DATASET_BUILD_FIELDS[value.dataset];
    if (buildField && hasOwn(content, buildField) && content[buildField] !== manifest.build_number) {
      fail('build_mismatch', 409, 'dataset content build does not match its manifest');
    }
    if (hasOwn(content, 'generated_at')) {
      if (!isSafeTimestamp(content.generated_at)) fail('session_mismatch', 409, 'dataset content session does not match its manifest');
      if (content.generated_at !== manifest.generated_at) fail('session_mismatch', 409, 'dataset content session does not match its manifest');
    }
  }
  let serialized;
  try {
    serialized = JSON.stringify(content);
  } catch {
    fail('invalid_content', 422, 'dataset content is not valid JSON');
  }
  if (typeof serialized !== 'string' || Buffer.byteLength(serialized, 'utf8') > MAX_DATASET_BYTES) {
    fail('dataset_too_large', 413, 'dataset content is too large');
  }
  return {
    buildNumber: manifest.build_number,
    sessionId: manifest.session_id,
    dataset: value.dataset,
    content,
  };
}

// One validated pattern contribution. Path-like keys/values are rejected before
// any other check so client-supplied filesystem paths can never reach storage.
function validateContributionItem(item) {
  if (!isRecord(item)) fail('invalid_contribution', 422, 'contribution must be a JSON object');
  for (const key of Object.keys(item)) {
    if (key === '__proto__' || key === 'constructor' || key === 'prototype') {
      fail('invalid_contribution', 422, 'contribution contains an unsafe field');
    }
    const keyLower = key.trim().toLowerCase();
    if (FORBIDDEN_PATH_KEYS.has(key) || FORBIDDEN_PATH_KEYS.has(keyLower)) {
      fail('client_path_not_allowed', 422, 'filesystem paths are not accepted');
    }
    if (!CONTRIBUTION_ITEM_KEYS.has(key)) {
      fail('invalid_contribution', 422, 'contribution contains an unsupported field');
    }
  }
  if (!hasOwn(item, 'name') || !hasOwn(item, 'module') || !hasOwn(item, 'pattern')) {
    fail('invalid_contribution', 422, 'contribution requires name, module, and pattern');
  }
  if (typeof item.name !== 'string') fail('invalid_contribution', 422, 'contribution name is invalid');
  if (looksLikeFilesystemPath(item.name, { pathBearing: true })) {
    fail('client_path_not_allowed', 422, 'filesystem paths are not accepted');
  }
  if (!/^[A-Za-z0-9_.-]{1,64}$/.test(item.name)) {
    fail('invalid_contribution', 422, 'contribution name is invalid');
  }
  if (typeof item.module !== 'string') fail('invalid_contribution', 422, 'contribution module is invalid');
  if (looksLikeFilesystemPath(item.module, { pathBearing: true, allowBareFilename: true })) {
    fail('client_path_not_allowed', 422, 'filesystem paths are not accepted');
  }
  if (!isSafeModuleName(item.module)) fail('invalid_contribution', 422, 'contribution module is invalid');
  if (typeof item.pattern !== 'string') fail('invalid_contribution', 422, 'contribution pattern is invalid');
  const pattern = item.pattern.trim();
  if (!pattern || Buffer.byteLength(pattern, 'utf8') > MAX_CONTRIBUTION_PATTERN_CHARS
    || /[\u0000-\u001f\u007f]/.test(pattern)) {
    fail('invalid_contribution', 422, 'contribution pattern is invalid');
  }
  if (looksLikeFilesystemPath(pattern, { pathBearing: true })) {
    fail('client_path_not_allowed', 422, 'filesystem paths are not accepted');
  }
  // IDA needle grammar (mirrors src/patterns/mod.rs parse_ida):
  // whitespace-separated tokens of "?", "??", or exactly two hex digits.
  for (const token of pattern.split(/\s+/)) {
    if (token === '?' || token === '??') continue;
    if (/^[A-Fa-f0-9]{2}$/.test(token)) continue;
    fail('invalid_contribution', 422, 'contribution pattern is invalid');
  }
  if (hasOwn(item, 'resolve') && !PATTERN_RESOLVE_VALUES.has(item.resolve)) {
    fail('invalid_contribution', 422, 'contribution resolve is invalid');
  }
  return {
    name: item.name,
    module: item.module,
    pattern,
    resolve: hasOwn(item, 'resolve') ? item.resolve : 'raw',
  };
}

// Validate the /api/contributions request body; returns normalized contributions.
export function validateContributionsPayload(value) {
  if (!isRecord(value)) fail('invalid_envelope', 400, 'request body must be a JSON object');
  for (const key of Object.keys(value)) {
    if (key === '__proto__' || key === 'constructor' || key === 'prototype') {
      fail('invalid_envelope', 400, 'request envelope contains an unsafe field');
    }
    const keyLower = key.trim().toLowerCase();
    if (FORBIDDEN_PATH_KEYS.has(key) || FORBIDDEN_PATH_KEYS.has(keyLower)) {
      fail('client_path_not_allowed', 400, 'filesystem paths are not accepted');
    }
    if (!CONTRIBUTION_ENVELOPE_KEYS.has(key)) {
      fail('invalid_envelope', 400, 'request envelope contains an unsupported field');
    }
  }
  if (!hasOwn(value, 'contributions')) fail('invalid_envelope', 400, 'contributions is required');
  const list = value.contributions;
  if (!Array.isArray(list)) fail('invalid_envelope', 400, 'contributions must be an array');
  if (list.length === 0) fail('invalid_envelope', 400, 'contributions must not be empty');
  if (list.length > MAX_CONTRIBUTIONS_PER_REQUEST) {
    fail('contributions_too_large', 413, 'too many contributions in one request');
  }
  const items = list.map((item) => validateContributionItem(item));
  const serialized = JSON.stringify(items);
  if (typeof serialized !== 'string' || Buffer.byteLength(serialized, 'utf8') > MAX_CONTRIBUTION_BYTES) {
    fail('contributions_too_large', 413, 'contribution payload is too large');
  }
  return items;
}

function parseJsonContentType(request) {
  const raw = request.headers.get('content-type');
  if (!raw) fail('unsupported_media_type', 415, 'Content-Type must be application/json');
  const parts = raw.split(';').map((part) => part.trim().toLowerCase());
  if (parts[0] !== 'application/json') fail('unsupported_media_type', 415, 'Content-Type must be application/json');
  for (const parameter of parts.slice(1)) {
    if (parameter && !/^charset\s*=\s*(?:"utf-8"|utf-8)$/.test(parameter)) {
      fail('unsupported_media_type', 415, 'unsupported Content-Type parameter');
    }
  }
}

function rejectDuplicateJsonKeys(text) {
  const stack = [];
  for (let index = 0; index < text.length;) {
    const character = text[index];
    if (character === '"') {
      const start = index;
      index += 1;
      let escaped = false;
      while (index < text.length) {
        const current = text[index];
        index += 1;
        if (escaped) {
          escaped = false;
        } else if (current === '\\') {
          escaped = true;
        } else if (current === '"') {
          break;
        }
      }
      const top = stack[stack.length - 1];
      if (top?.type === 'object' && top.expectKey) {
        let key;
        try { key = JSON.parse(text.slice(start, index)); } catch { key = undefined; }
        if (typeof key === 'string') {
          if (top.keys.has(key)) fail('duplicate_json_keys', 400, 'JSON objects contain duplicate keys');
          top.keys.add(key);
          if (top.keys.size > MAX_JSON_NODES) fail('invalid_content', 422, 'dataset content is too complex');
          top.expectKey = false;
        }
      }
      continue;
    }
    if (character === '{') {
      stack.push({ type: 'object', keys: new Set(), expectKey: true });
    } else if (character === '[') {
      stack.push({ type: 'array' });
    } else if (character === '}' || character === ']') {
      stack.pop();
    } else {
      const top = stack[stack.length - 1];
      if (top?.type === 'object' && character === ',') top.expectKey = true;
      if (top?.type === 'object' && character === ':') top.expectKey = false;
    }
    index += 1;
  }
}

export async function readJsonBody(request, maxBytes = MAX_REQUEST_BYTES) {
  const encoding = request.headers.get('content-encoding');
  if (encoding && encoding.toLowerCase() !== 'identity') fail('unsupported_encoding', 415, 'request encoding is not supported');
  parseJsonContentType(request);
  const length = request.headers.get('content-length');
  if (length !== null) {
    if (!/^\d+$/.test(length)) fail('invalid_content_length', 400, 'Content-Length is invalid');
    if (Number(length) > maxBytes) fail('request_too_large', 413, 'request body is too large');
  }
  if (!request.body) fail('empty_body', 400, 'request body is required');
  const reader = request.body.getReader();
  const chunks = [];
  let total = 0;
  try {
    for (;;) {
      const part = await reader.read();
      if (part.done) break;
      if (!(part.value instanceof Uint8Array)) fail('invalid_body', 400, 'request body is invalid');
      total += part.value.byteLength;
      if (total > maxBytes) {
        await reader.cancel();
        fail('request_too_large', 413, 'request body is too large');
      }
      chunks.push(part.value);
    }
  } catch (error) {
    if (error instanceof ApiError) throw error;
    fail('invalid_body', 400, 'request body is invalid');
  } finally {
    try { reader.releaseLock(); } catch { /* stream already closed */ }
  }
  const bytes = new Uint8Array(total);
  let offset = 0;
  for (const chunk of chunks) {
    bytes.set(chunk, offset);
    offset += chunk.byteLength;
  }
  let text;
  try {
    text = new TextDecoder('utf-8', { fatal: true }).decode(bytes);
  } catch {
    fail('invalid_json', 400, 'request body must be valid UTF-8 JSON');
  }
  rejectDuplicateJsonKeys(text);
  let value;
  try {
    value = JSON.parse(text);
  } catch {
    fail('invalid_json', 400, 'request body must be valid JSON');
  }
  return value;
}

function configuredBranch(value) {
  if (value === undefined || value === null || value === '') return 'main';
  return typeof value === 'string'
    && value.length <= 128
    && /^[A-Za-z0-9][A-Za-z0-9._/-]*$/.test(value)
    && !value.includes('..')
    && !value.includes('//')
    ? value
    : undefined;
}

function configuredRepository(value) {
  if (typeof value !== 'string' || value.length > 128 || value.includes('//')) return undefined;
  const parts = value.split('/');
  return parts.length === 2 && parts.every((part) => /^[A-Za-z0-9_.-]+$/.test(part) && part !== '.' && part !== '..' && !part.includes('..')) ? value : undefined;
}

export function getAdapterConfig(env = process.env) {
  const token = typeof env.GITHUB_TOKEN === 'string' && isSafeToken(env.GITHUB_TOKEN.trim()) ? env.GITHUB_TOKEN.trim() : undefined;
  const repository = configuredRepository(typeof env.GITHUB_REPOSITORY === 'string' ? env.GITHUB_REPOSITORY.trim() : undefined);
  const branch = configuredBranch(typeof env.GITHUB_BRANCH === 'string' ? env.GITHUB_BRANCH.trim() : undefined);
  if (!token || !repository || !branch) return undefined;
  return { token, repository, branch };
}

export function getAdapterStatus(env = process.env) {
  return { name: 'github-contents', configured: Boolean(getAdapterConfig(env)) };
}

async function readResponseJson(response, maxBytes = MAX_GITHUB_RESPONSE_BYTES) {
  try {
    const contentLength = response.headers?.get?.('content-length');
    if (contentLength && /^\d+$/.test(contentLength) && Number(contentLength) > maxBytes) {
      fail('adapter_failure', 502, 'publication adapter failed');
    }
    if (!response.body || typeof response.body.getReader !== 'function') fail('adapter_failure', 502, 'publication adapter failed');
    const reader = response.body.getReader();
    const chunks = [];
    let total = 0;
    try {
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        if (!value || typeof value.byteLength !== 'number') fail('adapter_failure', 502, 'publication adapter failed');
        total += value.byteLength;
        if (total > maxBytes) {
          await reader.cancel();
          fail('adapter_failure', 502, 'publication adapter failed');
        }
        chunks.push(Buffer.from(value));
      }
    } catch (error) {
      if (error instanceof ApiError) throw error;
      fail('adapter_failure', 502, 'publication adapter failed');
    }
    let text;
    try {
      text = new TextDecoder('utf-8', { fatal: true }).decode(Buffer.concat(chunks, total));
    } catch {
      fail('adapter_failure', 502, 'publication adapter failed');
    }
    try {
      return JSON.parse(text);
    } catch {
      fail('adapter_failure', 502, 'publication adapter failed');
    }
  } catch (error) {
    if (error instanceof ApiError) throw error;
    fail('adapter_failure', 502, 'publication adapter failed');
  }
}

async function readGitHubFileJson(response, maxBytes = MAX_MANIFEST_BYTES) {
  const metadata = await readResponseJson(response, Math.min(MAX_GITHUB_RESPONSE_BYTES, maxBytes * 2 + 64 * 1024));
  const compactContent = isRecord(metadata) && typeof metadata.content === 'string' ? metadata.content.replace(/\s+/g, '') : '';
  if (!isRecord(metadata) || typeof metadata.content !== 'string' || !/^[A-Za-z0-9+/]*={0,2}$/.test(compactContent) || compactContent.length % 4 !== 0) {
    fail('adapter_failure', 502, 'publication adapter failed');
  }
  let raw;
  try {
    raw = metadata.encoding === 'base64'
      ? Buffer.from(compactContent, 'base64')
      : Buffer.from(metadata.content, 'utf8');
  } catch {
    fail('adapter_failure', 502, 'publication adapter failed');
  }
  if (raw.byteLength === 0 || raw.byteLength > maxBytes) fail('adapter_failure', 502, 'publication adapter failed');
  let text;
  try {
    text = new TextDecoder('utf-8', { fatal: true }).decode(raw);
  } catch {
    fail('adapter_failure', 502, 'publication adapter failed');
  }
  try {
    rejectDuplicateJsonKeys(text);
    return JSON.parse(text);
  } catch (error) {
    if (error instanceof ApiError) fail('adapter_failure', 502, 'publication adapter failed');
    fail('adapter_failure', 502, 'publication adapter failed');
  }
}

function encodeRepositoryPath(filePath) {
  return filePath.split('/').map((part) => encodeURIComponent(part)).join('/');
}

export class GitHubContentsAdapter {
  constructor(config, fetchImpl = globalThis.fetch) {
    this.config = config;
    this.fetchImpl = fetchImpl;
  }

  async request(url, init) {
    if (typeof this.fetchImpl !== 'function') fail('adapter_failure', 502, 'publication adapter failed');
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 10_000);
    try {
      return await this.fetchImpl(url, { ...init, redirect: 'error', signal: controller.signal });
    } catch {
      fail('adapter_failure', 502, 'publication adapter failed');
    } finally {
      clearTimeout(timer);
    }
  }

  async readManifest() {
    const [owner, repository] = this.config.repository.split('/');
    const endpoint = `${GITHUB_API}/repos/${encodeURIComponent(owner)}/${encodeURIComponent(repository)}/contents/site/public/data/manifest.json`;
    const headers = {
      Accept: 'application/vnd.github.object+json',
      Authorization: `Bearer ${this.config.token}`,
      'X-GitHub-Api-Version': '2022-11-28',
      'User-Agent': 'cs2-universal-offsets-ingest',
    };
    const response = await this.request(`${endpoint}?ref=${encodeURIComponent(this.config.branch)}`, { method: 'GET', headers });
    if (!response || response.status !== 200) fail('adapter_failure', 502, 'publication adapter failed');
    const manifest = await readGitHubFileJson(response);
    if (!isUsablePublishedManifest(manifest)) fail('adapter_failure', 502, 'publication adapter failed');
    try {
      const envelope = validateIncomingManifest(manifest, manifest, { allowBuildChange: true });
      validateManifestContent(manifest, envelope);
    } catch {
      fail('adapter_failure', 502, 'publication adapter failed');
    }
    return manifest;
  }

  // Read one dataset JSON file from the published branch (contribution queue).
  // A missing file resolves to undefined; any other failure raises adapter_failure.
  async readDataset(dataset, maxBytes = MAX_DATASET_BYTES) {
    const definition = DATASET_DEFINITIONS[dataset];
    if (!definition) fail('unsupported_dataset', 422, 'dataset is not supported');
    const [owner, repository] = this.config.repository.split('/');
    const endpoint = `${GITHUB_API}/repos/${encodeURIComponent(owner)}/${encodeURIComponent(repository)}/contents/${encodeRepositoryPath(`site/public/data/${definition.file}`)}`;
    const headers = {
      Accept: 'application/vnd.github.object+json',
      Authorization: `Bearer ${this.config.token}`,
      'X-GitHub-Api-Version': '2022-11-28',
      'User-Agent': 'cs2-universal-offsets-ingest',
    };
    const response = await this.request(`${endpoint}?ref=${encodeURIComponent(this.config.branch)}`, { method: 'GET', headers });
    if (!response) fail('adapter_failure', 502, 'publication adapter failed');
    if (response.status === 404) return undefined;
    if (response.status !== 200) fail('adapter_failure', 502, 'publication adapter failed');
    return await readGitHubFileJson(response, maxBytes);
  }

  async publish({ dataset, content, buildNumber, sessionId, targetManifest }) {
    if (!isSafeBuildNumber(buildNumber) || !isSafeSessionId(sessionId)) fail('invalid_manifest', 400, 'publication metadata is invalid');
    if (typeof dataset !== 'string' || !hasOwn(DATASET_DEFINITIONS, dataset)) fail('unsupported_dataset', 422, 'dataset is not supported');
    let serialized;
    try { serialized = JSON.stringify(content); } catch { fail('invalid_content', 422, 'dataset content is not valid JSON'); }
    if (typeof serialized !== 'string' || Buffer.byteLength(serialized, 'utf8') > MAX_DATASET_BYTES) fail('dataset_too_large', 413, 'dataset content is too large');
    const [owner, repository] = this.config.repository.split('/');
    const filePath = `site/public/data/${DATASET_DEFINITIONS[dataset].file}`;
    const encodedPath = encodeRepositoryPath(filePath);
    const endpoint = `${GITHUB_API}/repos/${encodeURIComponent(owner)}/${encodeURIComponent(repository)}/contents/${encodedPath}`;
    const headers = {
      Accept: 'application/vnd.github.object+json',
      Authorization: `Bearer ${this.config.token}`,
      'X-GitHub-Api-Version': '2022-11-28',
      'User-Agent': 'cs2-universal-offsets-ingest',
    };
    if (dataset !== 'manifest') {
      let branchManifest = targetManifest;
      if (!isUsablePublishedManifest(branchManifest)) {
        const manifestEndpoint = `${GITHUB_API}/repos/${encodeURIComponent(owner)}/${encodeURIComponent(repository)}/contents/site/public/data/manifest.json`;
        const response = await this.request(`${manifestEndpoint}?ref=${encodeURIComponent(this.config.branch)}`, { method: 'GET', headers });
        if (!response || response.status !== 200) fail('adapter_failure', 502, 'publication adapter failed');
        branchManifest = await readGitHubFileJson(response);
      }
      let checkedManifest;
      try {
        checkedManifest = validateIncomingManifest(branchManifest, branchManifest, { allowBuildChange: true });
      } catch {
        fail('adapter_failure', 502, 'publication adapter failed');
      }
      if (checkedManifest.build_number !== buildNumber || checkedManifest.session_id !== sessionId) {
        fail('session_mismatch', 409, 'published manifest does not match the requested build and session');
      }
      // Recheck the branch immediately before the dataset write. The Contents API
      // cannot make this cross-file check atomic; this closes the common stale-manifest window.
      const manifestEndpoint = `${GITHUB_API}/repos/${encodeURIComponent(owner)}/${encodeURIComponent(repository)}/contents/site/public/data/manifest.json`;
      const recheckResponse = await this.request(`${manifestEndpoint}?ref=${encodeURIComponent(this.config.branch)}`, { method: 'GET', headers });
      if (!recheckResponse || recheckResponse.status !== 200) fail('adapter_failure', 502, 'publication adapter failed');
      const latestManifest = await readGitHubFileJson(recheckResponse);
      let latestEnvelope;
      try {
        latestEnvelope = validateIncomingManifest(latestManifest, latestManifest, { allowBuildChange: true });
        validateManifestContent(latestManifest, latestEnvelope);
      } catch {
        fail('adapter_failure', 502, 'publication adapter failed');
      }
      if (latestEnvelope.build_number !== buildNumber || latestEnvelope.session_id !== sessionId) {
        fail('session_mismatch', 409, 'published manifest changed during ingestion');
      }
    }
    const current = await this.request(`${endpoint}?ref=${encodeURIComponent(this.config.branch)}`, { method: 'GET', headers });
    if (!current || typeof current.status !== 'number') fail('adapter_failure', 502, 'publication adapter failed');
    let sha;
    if (current.status !== 404) {
      if (current.status < 200 || current.status >= 300) fail('adapter_failure', 502, 'publication adapter failed');
      const currentFile = await readResponseJson(current, Math.min(MAX_GITHUB_RESPONSE_BYTES, MAX_DATASET_BYTES * 2));
      if (!isRecord(currentFile) || typeof currentFile.sha !== 'string' || !/^[A-Za-z0-9._-]{1,128}$/.test(currentFile.sha)) {
        fail('adapter_failure', 502, 'publication adapter failed');
      }
      sha = currentFile.sha;
    }
    const body = {
      message: `publish ${dataset} for build ${buildNumber} session ${sessionId}`,
      content: Buffer.from(serialized, 'utf8').toString('base64'),
      branch: this.config.branch,
    };
    if (sha) body.sha = sha;
    const result = await this.request(endpoint, {
      method: 'PUT',
      headers: { ...headers, 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    if (!result || typeof result.status !== 'number' || result.status < 200 || result.status >= 300) fail('adapter_failure', 502, 'publication adapter failed');
    return { status: 'published' };
  }
}

export function createPublicationAdapter(env = process.env, fetchImpl = globalThis.fetch) {
  const config = getAdapterConfig(env);
  return config ? new GitHubContentsAdapter(config, fetchImpl) : undefined;
}

function hasValidIngestToken(env = process.env) {
  const value = typeof env.INGEST_TOKEN === 'string' ? env.INGEST_TOKEN.trim() : '';
  return Boolean(value && isSafeToken(value));
}

function requireIngestAuth(request, env = process.env) {
  const configured = typeof env.INGEST_TOKEN === 'string' ? env.INGEST_TOKEN.trim() : '';
  if (!configured || !isSafeToken(configured)) fail('ingest_not_configured', 503, 'ingest is not configured');
  const header = request.headers.get('authorization');
  if (!header || header.length > 1024) fail('unauthorized', 401, 'authentication is required');
  const match = /^Bearer[ \t]+([^ \t]+)$/i.exec(header);
  if (!match || !isSafeToken(match[1])) fail('unauthorized', 401, 'authentication is required');
  const expected = Buffer.from(configured, 'utf8');
  const actual = Buffer.from(match[1], 'utf8');
  if (expected.length !== actual.length || !timingSafeEqual(expected, actual)) fail('unauthorized', 401, 'authentication is required');
}

export async function handleHealth(request, { env = process.env, currentManifest, dataRoot, adapter, fetchImpl } = {}) {
  let manifest = currentManifest;
  if (manifest === undefined) {
    try { manifest = await loadPublishedManifest({ env, dataRoot, adapter, fetchImpl }); } catch { manifest = undefined; }
  }
  const safe = isUsablePublishedManifest(manifest) ? safeManifest(manifest) : undefined;
  return jsonResponse({
    status: safe ? 'ok' : 'degraded',
    service: 'pattern-api',
    checks: { api: 'ok', manifest: safe ? 'ok' : 'unavailable' },
    adapter: getAdapterStatus(env),
    ingest: { configured: hasValidIngestToken(env) },
    build: safe ? { build_number: safe.build_number, generated_at: safe.generated_at, session_id: safe.session_id } : null,
  }, 200, request, { env, cors: true, cacheControl: 'no-store' });
}

export async function handleManifest(request, { env = process.env, currentManifest, copiedAt, dataRoot, adapter, fetchImpl } = {}) {
  try {
    const loaded = currentManifest === undefined
      ? { manifest: await loadPublishedManifest({ env, dataRoot, adapter, fetchImpl }) }
      : { manifest: currentManifest, copiedAt };
    if (!isUsablePublishedManifest(loaded.manifest)) fail('manifest_unavailable', 503, 'published manifest is unavailable');
    const safe = safeManifest(loaded.manifest);
    return publicJsonResponse({
      status: 'ok',
      build_number: safe.build_number,
      generated_at: safe.generated_at,
      session_id: safe.session_id,
      manifest: safe,
      copied_at: isSafeTimestamp(loaded.copiedAt) ? loaded.copiedAt : null,
    }, request, env);
  } catch (error) {
    return errorResponse(error, request, { env });
  }
}

async function datasetInfo(dataRoot, name) {
  const definition = DATASET_DEFINITIONS[name];
  const filePath = path.join(dataRoot, ...definition.file.split('/'));
  try {
    const info = await stat(filePath);
    if (info.isFile()) {
      return {
        name,
        path: definition.publicPath,
        content_type: 'application/json',
        available: true,
        bytes: info.size,
        ingestible: !DEFERRED_DATASETS.has(name) && info.size <= MAX_DATASET_BYTES,
        max_bytes: MAX_DATASET_BYTES,
      };
    }
  } catch { /* unavailable is part of the public index */ }
  return { name, path: definition.publicPath, content_type: 'application/json', available: false, bytes: null, ingestible: false, max_bytes: MAX_DATASET_BYTES };
}

export async function handleIndex(request, { env = process.env, currentManifest, dataRoot = path.join(process.cwd(), 'public', 'data'), adapter, fetchImpl } = {}) {
  try {
    const manifest = currentManifest ?? await loadPublishedManifest({ env, dataRoot, adapter, fetchImpl });
    if (!isUsablePublishedManifest(manifest)) fail('manifest_unavailable', 503, 'published manifest is unavailable');
    const safe = safeManifest(manifest);
    const datasets = await Promise.all(Object.keys(DATASET_DEFINITIONS).map((name) => datasetInfo(dataRoot, name)));
    return publicJsonResponse({
      status: 'ok',
      build: { build_number: safe.build_number, generated_at: safe.generated_at, session_id: safe.session_id },
      endpoints: {
        health: '/api/health',
        manifest: '/api/manifest',
        index: '/api/index',
        ingest: '/api/ingest',
        contributions: '/api/contributions',
      },
      datasets,
    }, request, env);
  } catch (error) {
    return errorResponse(error, request, { env });
  }
}

export function handleOptions(request, { env = process.env, methods = ['GET', 'HEAD', 'OPTIONS'], cors = true } = {}) {
  const headers = responseHeaders({ request, env, cors, cacheControl: 'no-store' });
  const origin = request.headers.get('origin');
  if (cors && isOriginAllowed(origin, env)) {
    headers.set('Access-Control-Allow-Methods', methods.join(', '));
    headers.set('Access-Control-Allow-Headers', 'Content-Type, Authorization');
    headers.set('Access-Control-Max-Age', '600');
  }
  headers.set('Allow', methods.join(', '));
  return new Response(null, { status: 204, headers });
}

export async function handleIngest(request, { env = process.env, currentManifest, adapter, fetchImpl, dataRoot } = {}) {
  try {
    requireIngestAuth(request, env);
    const body = await readJsonBody(request);
    const publicationAdapter = adapter ?? createPublicationAdapter(env, fetchImpl);
    if (!publicationAdapter || typeof publicationAdapter.publish !== 'function') fail('adapter_not_configured', 503, 'publication adapter is not configured');
    let manifest = currentManifest;
    let targetManifest;
    const requestedDataset = isRecord(body) && typeof body.dataset === 'string' ? body.dataset : undefined;
    if (requestedDataset !== 'manifest' && typeof publicationAdapter.readManifest === 'function') {
      targetManifest = await publicationAdapter.readManifest();
      manifest = targetManifest;
    } else if (manifest === undefined && requestedDataset !== 'manifest') {
      try {
        manifest = (await loadPublicManifest({ dataRoot })).manifest;
      } catch (error) {
        if (!(error instanceof ApiError) || error.code !== 'manifest_unavailable') throw error;
      }
    }
    const publication = validateIngestEnvelope(body, manifest);
    await publicationAdapter.publish({
      dataset: publication.dataset,
      content: publication.content,
      buildNumber: publication.buildNumber,
      sessionId: publication.sessionId,
      targetManifest,
    });
    return jsonResponse({
      status: 'published',
      dataset: publication.dataset,
      build_number: publication.buildNumber,
      session_id: publication.sessionId,
    }, 201, request, { env, cors: false, cacheControl: 'no-store' });
  } catch (error) {
    return errorResponse(error, request, { env, cors: false });
  }
}

// POST /api/contributions — authenticated pattern-contribution submission.
// Validation runs before any GitHub call so rejected input never touches the adapter.
// Accepted contributions are appended to the fixed contributions dataset via the
// same Contents API adapter as ingest; no client path/filename/destination exists.
export async function handleContributions(request, { env = process.env, currentManifest, adapter, fetchImpl, dataRoot } = {}) {
  try {
    requireIngestAuth(request, env);
    const body = await readJsonBody(request);
    const contributions = validateContributionsPayload(body);
    const publicationAdapter = adapter ?? createPublicationAdapter(env, fetchImpl);
    if (!publicationAdapter || typeof publicationAdapter.publish !== 'function') {
      fail('adapter_not_configured', 503, 'publication adapter is not configured');
    }
    if (typeof publicationAdapter.readDataset !== 'function') {
      fail('adapter_failure', 502, 'publication adapter failed');
    }
    let manifest = currentManifest;
    let targetManifest;
    if (typeof publicationAdapter.readManifest === 'function') {
      targetManifest = await publicationAdapter.readManifest();
      manifest = targetManifest;
    }
    if (manifest === undefined) {
      try {
        manifest = (await loadPublicManifest({ dataRoot })).manifest;
      } catch (error) {
        if (!(error instanceof ApiError) || error.code !== 'manifest_unavailable') throw error;
      }
    }
    if (!isUsablePublishedManifest(manifest)) fail('manifest_unavailable', 503, 'published manifest is unavailable');
    const stored = await publicationAdapter.readDataset('contributions');
    let existing = [];
    if (stored !== undefined) {
      if (!isRecord(stored) || !Array.isArray(stored.contributions)) {
        fail('adapter_failure', 502, 'publication adapter failed');
      }
      existing = stored.contributions.filter((entry) => isRecord(entry));
    }
    const merged = [...existing, ...contributions].slice(-MAX_CONTRIBUTIONS_STORED);
    await publicationAdapter.publish({
      dataset: 'contributions',
      content: { contributions: merged },
      buildNumber: manifest.build_number,
      sessionId: manifest.session_id,
      targetManifest: targetManifest ?? manifest,
    });
    return jsonResponse({
      status: 'accepted',
      accepted: contributions.length,
      stored: merged.length,
      dataset: 'contributions',
      build_number: manifest.build_number,
      session_id: manifest.session_id,
    }, 201, request, { env, cors: true, cacheControl: 'no-store' });
  } catch (error) {
    return errorResponse(error, request, { env, cors: true });
  }
}
