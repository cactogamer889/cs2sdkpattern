'use strict';

const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

const siteRoot = path.resolve(__dirname, '..');
const repoRoot = path.resolve(siteRoot, '..');
const templatePath = path.join(repoRoot, 'src', 'site', 'template.html');
const viewerPath = path.join(siteRoot, 'public', 'viewer.html');
const dataRoot = path.join(siteRoot, 'public', 'data');
const errors = [];

function check(condition, message) {
  if (!condition) errors.push(message);
}

if (!fs.existsSync(templatePath)) {
  console.error(`check-downloads: template not found: ${templatePath}`);
  process.exit(1);
}

const source = fs.readFileSync(templatePath, 'utf8');
if (fs.existsSync(viewerPath)) {
  check(source === fs.readFileSync(viewerPath, 'utf8'), 'src/site/template.html and site/public/viewer.html differ');
} else {
  errors.push('site/public/viewer.html is missing');
}

const sectionStart = source.indexOf('/* ---------- download ---------- */');
const sectionEnd = source.indexOf('function countOffsetEntries', sectionStart);
check(sectionStart >= 0 && sectionEnd > sectionStart, 'Download section markers not found');

const section = sectionStart >= 0 && sectionEnd > sectionStart
  ? source.slice(sectionStart, sectionEnd)
  : '';
const urls = new Set();
for (const match of section.matchAll(/(['"])(\/data\/[^'"`?#]+)\1/g)) urls.add(match[2]);

check(urls.size > 0, 'No /data/ download URLs found');
check(!/data\/Patterns/.test(source), 'Legacy data/Patterns path remains');
check(!/file\s*:\s*['"]data\//.test(section), 'Relative data/ download path remains');
check(!/href\s*=\s*['"]data\//.test(section), 'Relative data/ href remains');
check(source.includes('new URL(rel, document.baseURI).href'), 'dataUrl must resolve canonical paths against document.baseURI (subpath-safe)');
check(source.includes('if (f.available === false)'), 'Unavailable downloads must not render as links');
check(source.includes("method: 'HEAD', cache: 'no-store'") && source.includes('if (response.status === 200 && target.isConnected)'), 'Unverified downloads must be enabled only after a successful HEAD request');
check(section.includes('available: f.probe ? false : (!f.dataKey || DATA[f.dataKey] != null)'), 'Optional JSON downloads must follow fetched-data availability');
check(!/name: 'Interfaces', file: '\/data\/interfaces\/vtables\.json',[^\n]*probe: true/.test(section), 'vTables must stay immediately available instead of issuing a 32 MB HEAD request');
check(section.includes('].map(f => ({ ...f, available: false }));') && section.includes('[...files, ...headers].forEach'), 'Header and probe-only downloads must start unavailable and be verified');
check(section.includes("const snapshotFile = '/data/snapshot.json';") && section.includes('id="snapshot-download"') && section.includes('aria-disabled="true"'), 'Full-dump download must start unavailable');
check(section.includes('revealDownload($body.querySelector(\'#snapshot-download\'), snapshotFile, snapshotHtml)') && section.includes('download="cs2-sdk-snapshot.json"'), 'Served full-dump snapshot download is missing');

const trackedOutput = execFileSync(
  'git',
  ['ls-files', '-z', '--', 'site/public/data'],
  { cwd: repoRoot, encoding: 'utf8' },
);
const trackedFiles = new Set(trackedOutput.split('\0').filter(Boolean));

for (const url of urls) {
  if (!url.startsWith('/data/')) {
    errors.push(`Download URL is not rooted at /data/: ${url}`);
    continue;
  }
  if (/[?#%\\]/.test(url)) {
    errors.push(`Download URL must be a plain canonical path: ${url}`);
    continue;
  }

  const segments = url.split('/').filter(Boolean);
  if (url !== url.toLowerCase()) {
    errors.push(`Download URL is not lowercase: ${url}`);
    continue;
  }
  if (url.includes('..') || path.posix.normalize(url) !== url) {
    errors.push(`Download URL is not normalized: ${url}`);
    continue;
  }

  const repoPath = path.posix.join('site/public/data', ...segments.slice(1));
  if (!trackedFiles.has(repoPath)) {
    errors.push(`Download URL has no exact-case checked-in file: ${url}`);
    continue;
  }

  const filePath = path.join(dataRoot, ...segments.slice(1));
  if (!fs.existsSync(filePath) || !fs.statSync(filePath).isFile()) {
    errors.push(`Download URL has no local file: ${url}`);
  }
}

if (errors.length) {
  console.error('check-downloads: FAILED');
  for (const error of errors) console.error(`  - ${error}`);
  process.exit(1);
}

console.log(`check-downloads: ${urls.size} canonical download URLs verified; source/public viewer match`);
