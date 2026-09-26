import assert from 'node:assert/strict';
import { Buffer } from 'node:buffer';
import { readFile } from 'node:fs/promises';
import {
  DATASET_DEFINITIONS,
  MAX_REQUEST_BYTES,
  handleContributions,
  handleHealth,
  handleIngest,
  readJsonBody,
  validateIngestEnvelope,
} from '../lib/api.mjs';

const manifest = { build_number: 42, session_id: 'session-1' };
const payload = {
  manifest,
  dataset: 'patterns',
  content: { patterns: [] },
};

assert.equal(validateIngestEnvelope(payload, manifest).dataset, 'patterns');
assert.equal(DATASET_DEFINITIONS.patterns.file, 'patterns/patterns.json');
assert.throws(() => validateIngestEnvelope({ ...payload, path: '../secret' }, manifest), (error) => error.code === 'client_path_not_allowed');
assert.throws(() => validateIngestEnvelope({ ...payload, dataset: 'unknown' }, manifest), (error) => error.code === 'unsupported_dataset');
assert.throws(() => validateIngestEnvelope({ ...payload, manifest: { ...manifest, build_number: 41 } }, manifest), (error) => error.code === 'build_mismatch');
assert.throws(() => validateIngestEnvelope({ ...payload, manifest: { ...manifest, session_id: 'other-session' } }, manifest), (error) => error.code === 'session_mismatch');
assert.throws(() => validateIngestEnvelope({ ...payload, content: { patterns: [], unexpected: 'payload.exe' } }, manifest), (error) => error.code === 'invalid_content' || error.code === 'client_path_not_allowed');

const badPattern = (content) => () => validateIngestEnvelope({ ...payload, content }, manifest);
assert.throws(badPattern({ patterns: [{ name: 'a/b', module: 'client.dll' }] }), (error) => error.code === 'invalid_content' || error.code === 'client_path_not_allowed');
assert.throws(badPattern({ patterns: [{ name: `a${String.fromCharCode(0)}b`, module: 'client.dll' }] }), (error) => error.code === 'invalid_content' || error.code === 'client_path_not_allowed');
assert.throws(badPattern({ patterns: [{ name: 'A', module: 'not-a-dll' }] }), (error) => error.code === 'invalid_content' || error.code === 'client_path_not_allowed');
assert.throws(badPattern({ patterns: [], found: 'not-a-count' }), (error) => error.code === 'invalid_content');
assert.throws(badPattern({ patterns: [], modules: ['../client.dll'] }), (error) => error.code === 'invalid_content' || error.code === 'client_path_not_allowed');
assert.throws(badPattern({ patterns: [{ name: 'A', module: 'client.dll', unexpected: 'MZ' }] }), (error) => error.code === 'invalid_content' || error.code === 'client_path_not_allowed');
const validPattern = (overrides = {}) => ({ name: 'A', module: 'client.dll', resolve: 'raw', ...overrides });
for (const value of ['C:secret', 'foo\\bar', 'foo/bar', 'config/secrets.json']) {
  assert.throws(() => validateIngestEnvelope({ ...payload, content: { patterns: [validPattern({ resolve: value })] } }, manifest), (error) => error.code === 'client_path_not_allowed' || error.code === 'invalid_content');
}
for (const value of ['payload.exe', 'config/secrets.json', 'foo\\bar']) {
  assert.throws(() => validateIngestEnvelope({ ...payload, content: { patterns: [validPattern({ process: value })] } }, manifest), (error) => error.code === 'client_path_not_allowed' || error.code === 'invalid_content');
  assert.throws(() => validateIngestEnvelope({ ...payload, content: { patterns: [validPattern({ module_name: value })] } }, manifest), (error) => error.code === 'client_path_not_allowed' || error.code === 'invalid_content');
  assert.throws(() => validateIngestEnvelope({ ...payload, content: { patterns: [validPattern({ modules: [value] })] } }, manifest), (error) => error.code === 'client_path_not_allowed' || error.code === 'invalid_content');
}
assert.doesNotThrow(() => validateIngestEnvelope({ ...payload, dataset: 'convars', content: { build_number: manifest.build_number, convars: [{ name: 'url_value', value: 'http://localhost:8080' }] } }, manifest));

const duplicateModules = { ...manifest, modules: ['client.dll', 'client.dll'] };
assert.throws(() => validateIngestEnvelope({ manifest: duplicateModules, dataset: 'manifest', content: duplicateModules }, undefined), (error) => error.code === 'invalid_manifest');
const badStage = { ...manifest, stages: [{ name: 'a/b', status: 'passed', counts: {} }] };
assert.throws(() => validateIngestEnvelope({ manifest: badStage, dataset: 'manifest', content: badStage }, undefined), (error) => error.code === 'invalid_manifest');

const canonicalManifest = JSON.parse(await readFile(new URL('../public/data/manifest.json', import.meta.url), 'utf8'));
assert.doesNotThrow(() => validateIngestEnvelope({ manifest: canonicalManifest, dataset: 'manifest', content: canonicalManifest }, undefined));
assert.doesNotThrow(() => validateIngestEnvelope({ manifest, dataset: 'convars', content: { build_number: manifest.build_number, convars: [{ name: 'sv_test' }] } }, manifest));
for (const dataset of ['offsets', 'buttons', 'protobufs']) {
  const content = dataset === 'buttons' ? { 'client.dll': { 0: 1 } } : { 'client.dll': { field: 'value' } };
  assert.doesNotThrow(() => validateIngestEnvelope({ manifest, dataset, content }, manifest), `${dataset} module map should accept client.dll`);
}
assert.doesNotThrow(() => validateIngestEnvelope({ manifest, dataset: 'patterns', content: { build_number: manifest.build_number, patterns: [], modules: ['client.dll'] } }, manifest));
const timestamped = { ...manifest, generated_at: '2026-01-01T10:00:00.000Z' };
assert.throws(() => validateIngestEnvelope({ manifest: timestamped, dataset: 'manifest', content: { ...timestamped, generated_at: '2026-01-01T11:00:00.000Z' } }, undefined), (error) => error.code === 'session_mismatch');
const encodedPayloads = [
  Buffer.from([0x50, 0x4b, 0x03, 0x04, 0, 0]).toString('base64'),
  Buffer.from([0x7f, 0x45, 0x4c, 0x46, 0, 0]).toString('base64'),
  Buffer.from([0x1f, 0x8b, 0, 0]).toString('base64'),
];
for (const payload of encodedPayloads) {
  assert.throws(badPattern({ patterns: [{ name: 'A', module: 'client.dll', resolve: 'raw', blob: payload }] }), (error) => error.code === 'client_path_not_allowed');
}
const generatedAtOnlyManifest = { ...canonicalManifest };
delete generatedAtOnlyManifest.session_id;
assert.doesNotThrow(() => validateIngestEnvelope({ manifest: generatedAtOnlyManifest, dataset: 'manifest', content: generatedAtOnlyManifest }, undefined));
const canonicalPatterns = JSON.parse(await readFile(new URL('../public/data/patterns/patterns.json', import.meta.url), 'utf8'));
assert.throws(() => validateIngestEnvelope({ ...payload, manifest: canonicalManifest, content: canonicalPatterns }, canonicalManifest), (error) => error.code === 'invalid_content');
for (const path of ['../secret', './secret', 'file:///C:/x', 'C:relative', 'C:\\secret', 'data.zip', 'payload.exe', 'MZ\0']) {
  assert.throws(() => validateIngestEnvelope({ ...payload, content: { patterns: [validPattern({ blob: path })] } }, manifest), (error) => error.code === 'client_path_not_allowed' || error.code === 'invalid_content');
}

const oversized = new Request('https://example.test/api/ingest', {
  method: 'POST',
  headers: { 'content-type': 'application/json', 'content-length': String(MAX_REQUEST_BYTES + 1) },
  body: '{}',
});
await assert.rejects(readJsonBody(oversized), (error) => error.code === 'request_too_large');

const wrongType = new Request('https://example.test/api/ingest', {
  method: 'POST',
  headers: { 'content-type': 'text/plain' },
  body: '{}',
});
await assert.rejects(readJsonBody(wrongType), (error) => error.code === 'unsupported_media_type');

const env = {
  INGEST_TOKEN: 'ingest-secret',
  GITHUB_TOKEN: 'github-secret',
  GITHUB_REPOSITORY: 'owner/name',
  GITHUB_BRANCH: 'main',
};
let remoteManifest = manifest;
let remoteContributions = null;
let manifestResponseMode = 'wrapper';
const calls = [];
const fakeFetch = async (url, init) => {
  calls.push({ url, init });
  if (init.method === 'GET') {
    if (url.includes('/manifest.json')) {
      if (manifestResponseMode === 'file') return new Response(JSON.stringify({ sha: 'old-sha' }), { status: 200 });
      const encodedManifest = Buffer.from(JSON.stringify(remoteManifest)).toString('base64');
      const wrappedManifest = encodedManifest.match(/.{1,60}/g)?.join(String.fromCharCode(10)) ?? encodedManifest;
      return new Response(JSON.stringify({ content: wrappedManifest, encoding: 'base64' }), { status: 200 });
    }
    if (url.includes('/contributions/contributions.json')) {
      if (!remoteContributions) return new Response('{"message":"not found"}', { status: 404 });
      const encodedContributions = Buffer.from(JSON.stringify(remoteContributions)).toString('base64');
      const wrappedContributions = encodedContributions.match(/.{1,60}/g)?.join(String.fromCharCode(10)) ?? encodedContributions;
      return new Response(JSON.stringify({ content: wrappedContributions, encoding: 'base64', sha: 'contrib-sha' }), { status: 200 });
    }
    return new Response(JSON.stringify({ sha: 'old-sha' }), { status: 200 });
  }
  if (init.method === 'PUT') {
    const putBody = JSON.parse(init.body);
    if (url.endsWith('/manifest.json')) remoteManifest = JSON.parse(Buffer.from(putBody.content, 'base64').toString('utf8'));
    if (url.endsWith('/contributions/contributions.json')) remoteContributions = JSON.parse(Buffer.from(putBody.content, 'base64').toString('utf8'));
    return new Response('{}', { status: 201 });
  }
  throw new Error('unexpected method');
};
function ingestRequest(value) {
  return new Request('https://example.test/api/ingest', {
    method: 'POST',
    headers: { authorization: 'Bearer ingest-secret', 'content-type': 'application/json' },
    body: JSON.stringify(value),
  });
}
const published = await handleIngest(ingestRequest(payload), { env, currentManifest: manifest, fetchImpl: fakeFetch });
assert.equal(published.status, 201);
assert.equal(calls.length, 4);
assert.match(calls[0].url, /\/contents\/site\/public\/data\/manifest\.json\?ref=main$/);
assert.match(calls[1].url, /\/contents\/site\/public\/data\/manifest\.json\?ref=main$/);
assert.match(calls[2].url, /\/contents\/site\/public\/data\/patterns\/patterns\.json\?ref=main$/);
assert.equal(calls[0].init.headers.Authorization, 'Bearer github-secret');
assert.equal(calls[3].init.method, 'PUT');
const putBody = JSON.parse(calls[3].init.body);
assert.equal(putBody.branch, 'main');
assert.equal(putBody.sha, 'old-sha');
assert.equal(Buffer.from(putBody.content, 'base64').toString('utf8'), JSON.stringify(payload.content));

const nextManifest = { build_number: 43, session_id: 'session-2' };
manifestResponseMode = 'file';
const bootstrap = await handleIngest(ingestRequest({ manifest: nextManifest, dataset: 'manifest', content: nextManifest }), { env, fetchImpl: fakeFetch });
assert.equal(bootstrap.status, 201);
manifestResponseMode = 'wrapper';
const sameSessionPatterns = await handleIngest(ingestRequest({ manifest: nextManifest, dataset: 'patterns', content: { patterns: [] } }), { env, fetchImpl: fakeFetch });
assert.equal(sameSessionPatterns.status, 201, 'a manifest publication must update the authoritative branch manifest');

const unauthorized = await handleIngest(new Request('https://example.test/api/ingest', {
  method: 'POST',
  headers: { 'content-type': 'application/json' },
  body: JSON.stringify(payload),
}), { env, currentManifest: manifest, fetchImpl: fakeFetch });
assert.equal(unauthorized.status, 401);

const corsEnv = { NEXT_PUBLIC_SITE_ORIGIN: 'https://site.example' };
const allowed = await handleHealth(new Request('https://api.example.test/api/health', { headers: { origin: 'https://site.example' } }), { env: corsEnv, currentManifest: manifest });
assert.equal(allowed.headers.get('access-control-allow-origin'), 'https://site.example');
assert.equal(allowed.headers.get('cache-control'), 'no-store');
const denied = await handleHealth(new Request('https://api.example.test/api/health', { headers: { origin: 'https://other.example' } }), { env: corsEnv, currentManifest: manifest });
assert.equal(denied.headers.get('access-control-allow-origin'), null);

const missingRemote = await handleIngest(ingestRequest(payload), { env, fetchImpl: async () => new Response('{"message":"not found"}', { status: 404 }) });
assert.equal(missingRemote.status, 502);
const timeoutRemote = await handleIngest(ingestRequest(payload), { env, fetchImpl: async () => { throw Object.assign(new Error('remote secret detail'), { name: 'AbortError' }); } });
assert.equal(timeoutRemote.status, 502);
assert.equal((await timeoutRemote.text()).includes('remote secret detail'), false);
const badRepository = await handleIngest(ingestRequest(payload), { env: { ...env, GITHUB_REPOSITORY: 'owner/..' }, fetchImpl: async () => { throw new Error('must not be called'); } });
assert.equal(badRepository.status, 503);

// --- contribution endpoint (/api/contributions) ---
const fetchMustNotRun = async () => { throw new Error('fetch must not run before validation'); };
const contribution = {
  name: 'dwEntityList',
  module: 'client.dll',
  pattern: '48 8B 05 ?? ?? ?? ?? 48 8B 0C C1',
  resolve: 'riprel',
};
function contributionRequest(value, auth = 'Bearer ingest-secret') {
  const headers = { 'content-type': 'application/json' };
  if (auth !== null) headers.authorization = auth;
  return new Request('https://example.test/api/contributions', { method: 'POST', headers, body: JSON.stringify(value) });
}
async function assertContributionError(value, expectedCode, expectedStatus, auth = 'Bearer ingest-secret') {
  const response = await handleContributions(contributionRequest(value, auth), { env, fetchImpl: fetchMustNotRun });
  const body = JSON.parse(await response.text());
  assert.equal(response.status, expectedStatus, `expected status ${expectedStatus} for error.code ${expectedCode}`);
  assert.equal(body.error, expectedCode, `expected error.code ${expectedCode}`);
}

// valid contribution accepted and appended through the GitHub adapter
let contributionResponse = await handleContributions(contributionRequest({ contributions: [contribution] }), { env, fetchImpl: fakeFetch });
assert.equal(contributionResponse.status, 201);
let contributionBody = JSON.parse(await contributionResponse.text());
assert.equal(contributionBody.status, 'accepted');
assert.equal(contributionBody.accepted, 1);
assert.equal(contributionBody.dataset, 'contributions');
assert.ok(Array.isArray(remoteContributions.contributions));
assert.equal(remoteContributions.contributions.length, 1);
assert.deepEqual(remoteContributions.contributions[0], contribution);

// a second contribution appends (no overwrite); missing resolve defaults to raw
const secondContribution = { name: 'dwViewMatrix', module: 'client.dll', pattern: 'F3 0F 10 05 ?? ?? ?? ?? F3 0F 11' };
contributionResponse = await handleContributions(contributionRequest({ contributions: [secondContribution] }), { env, fetchImpl: fakeFetch });
assert.equal(contributionResponse.status, 201);
contributionBody = JSON.parse(await contributionResponse.text());
assert.equal(contributionBody.accepted, 1);
assert.equal(contributionBody.stored, 2);
assert.equal(remoteContributions.contributions.length, 2);
assert.equal(remoteContributions.contributions[1].resolve, 'raw');

// bad name rejected
await assertContributionError({ contributions: [{ ...contribution, name: 'bad name!' }] }, 'invalid_contribution', 422);
// bad module rejected
await assertContributionError({ contributions: [{ ...contribution, module: 'not-a-dll' }] }, 'invalid_contribution', 422);
// malformed needle token rejected (e.g. "48 GG")
await assertContributionError({ contributions: [{ ...contribution, pattern: '48 GG' }] }, 'invalid_contribution', 422);
// oversize array rejected
await assertContributionError(
  { contributions: Array.from({ length: 65 }, (_, index) => ({ ...contribution, name: `p${index}` })) },
  'contributions_too_large',
  413,
);
// path-traversal-like payloads rejected (item value and envelope key)
await assertContributionError({ contributions: [{ ...contribution, name: '../../etc/passwd' }] }, 'client_path_not_allowed', 422);
await assertContributionError({ contributions: [contribution], path: '../secrets/token' }, 'client_path_not_allowed', 400);
// unknown envelope field rejected
await assertContributionError({ contributions: [contribution], extra: 'value' }, 'invalid_envelope', 400);
// empty submission rejected
await assertContributionError({ contributions: [] }, 'invalid_envelope', 400);
// missing/incorrect bearer token rejected
await assertContributionError({ contributions: [contribution] }, 'unauthorized', 401, null);
await assertContributionError({ contributions: [contribution] }, 'unauthorized', 401, 'Bearer wrong-token');
// oversize body rejected using MAX_REQUEST_BYTES
const oversizeContributionRequest = new Request('https://example.test/api/contributions', {
  method: 'POST',
  headers: {
    'content-type': 'application/json',
    authorization: 'Bearer ingest-secret',
    'content-length': String(MAX_REQUEST_BYTES + 1),
  },
  body: '{}',
});
contributionResponse = await handleContributions(oversizeContributionRequest, { env, fetchImpl: fetchMustNotRun });
assert.equal(contributionResponse.status, 413);
assert.equal((JSON.parse(await contributionResponse.text())).error, 'request_too_large');
// non-JSON content type rejected
contributionResponse = await handleContributions(
  new Request('https://example.test/api/contributions', {
    method: 'POST',
    headers: { 'content-type': 'text/plain', authorization: 'Bearer ingest-secret' },
    body: 'not json',
  }),
  { env, fetchImpl: fetchMustNotRun },
);
assert.equal(contributionResponse.status, 415);
assert.equal((JSON.parse(await contributionResponse.text())).error, 'unsupported_media_type');
// unconfigured GitHub publication rejected
contributionResponse = await handleContributions(
  contributionRequest({ contributions: [contribution] }),
  { env: { INGEST_TOKEN: 'ingest-secret' }, fetchImpl: fetchMustNotRun },
);
assert.equal(contributionResponse.status, 503);
assert.equal((JSON.parse(await contributionResponse.text())).error, 'adapter_not_configured');

console.log('API self-check passed');
