#!/usr/bin/env node
/**
 * check_viewer.mjs — guard rails for the single-file viewer.
 *
 *   1. src/site/template.html and site/public/viewer.html must be identical
 *      (copy-data.js promotes the template; a divergence means the site serves
 *      a stale viewer).
 *   2. every inline <script> block must compile (`new Function`) — catches
 *      syntax errors without executing any of the viewer.
 *   3. the TABS array must still carry the expected ids.
 *   4. the download-section markers that site/scripts/check-downloads.js
 *      relies on must exist.
 *
 * Usage: node tools/check_viewer.mjs
 */
import { readFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const repo = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const templatePath = resolve(repo, 'src/site/template.html');
const viewerPath = resolve(repo, 'site/public/viewer.html');

const errors = [];
const warnings = [];

const template = readFileSync(templatePath, 'utf8');
let viewer = null;
try {
  viewer = readFileSync(viewerPath, 'utf8');
} catch {
  errors.push('site/public/viewer.html is missing');
}
if (viewer !== null && viewer !== template) {
  errors.push('src/site/template.html and site/public/viewer.html differ — copy the template over');
}

const source = template;

// --- compile every inline script -------------------------------------------
const blocks = [...source.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)];
if (blocks.length === 0) errors.push('no inline <script> blocks found');
blocks.forEach((m, i) => {
  try {
    // eslint-disable-next-line no-new-func
    new Function(m[1]);
  } catch (e) {
    errors.push(`inline script #${i} does not compile: ${e.message}`);
  }
});

// --- TABS -------------------------------------------------------------------
const tabBlock = source.match(/const TABS\s*=\s*\[([\s\S]*?)\];/);
if (!tabBlock) {
  errors.push('TABS array not found');
} else {
  const ids = [...tabBlock[1].matchAll(/id:\s*'([a-z0-9_]+)'/g)].map((m) => m[1]);
  const expected = ['overview', 'signatures', 'offsets', 'buttons', 'vtables', 'classes',
    'convars', 'netmessages', 'vtsec', 'weapons', 'gameevents', 'entities', 'engine',
    'comparison', 'download'];
  for (const id of expected) {
    if (!ids.includes(id)) errors.push(`TABS is missing the '${id}' tab`);
  }
  // every declared tab needs a renderer reachable from renderMain's dispatch
  const renderers = [...source.matchAll(/function (render[A-Za-z0-9_]+)\s*\(/g)].map((m) => m[1]);
  for (const id of ids) {
    const camel = id.charAt(0).toUpperCase() + id.slice(1);
    const alt = { vtsec: 'VTablesSection', vtables: 'Vtables', signatures: 'Signatures',
      netmessages: 'NetMessages', gameevents: 'GameEvents', download: 'Download',
      comparison: 'Comparison', classes: 'Classes', convars: 'ConVars',
      offsets: 'Offsets', buttons: 'Buttons', overview: 'Overview', weapons: 'Weapons',
      entities: 'Entities', engine: 'Engine' }[id] ?? camel;
    if (!renderers.includes(`render${alt}`)) {
      warnings.push(`tab '${id}' has no render${alt}() function`);
    }
  }
}

// --- markers that check-downloads.js pins ----------------------------------
const markers = [
  ['/* ---------- download ---------- */', 'download section start marker'],
  ['function countOffsetEntries', 'countOffsetEntries after download section'],
  ['new URL(rel, document.baseURI).href', 'dataUrl baseURI resolution (subpath-safe)'],
  ['method: \'HEAD\', cache: \'no-store\'', 'HEAD probe for unverified downloads'],
  ['if (f.available === false)', 'unavailable downloads must not render as links'],
];
for (const [needle, why] of markers) {
  if (!source.includes(needle)) errors.push(`missing ${why}: ${needle}`);
}
if (/data\/Patterns/.test(source)) errors.push('legacy data/Patterns path remains');

// --- report -----------------------------------------------------------------
for (const w of warnings) console.warn(`  warn: ${w}`);
if (errors.length) {
  console.error('check_viewer: FAILED');
  for (const e of errors) console.error(`  - ${e}`);
  process.exit(1);
}
console.log(`check_viewer: OK (${blocks.length} script blocks compiled, template == viewer, ${warnings.length} warnings)`);
