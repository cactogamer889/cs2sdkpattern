#!/usr/bin/env node
/**
 * copy-data.js — Copies dump output from target/release/include/ into site/public/data/
 * Run before `next build` so Vercel serves fresh data.
 */
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const SRC = path.resolve(ROOT, '..', 'target', 'release', 'include');
const DST = path.join(ROOT, 'public', 'data');

// If dump source doesn't exist (e.g. Vercel build), skip — data already in public/data/
if (!fs.existsSync(SRC)) {
  console.log('[copy-data] target/release/include/ not found, using existing public/data/');
  process.exit(0);
}

function copyDir(src, dst) {
  if (!fs.existsSync(src)) return;
  fs.mkdirSync(dst, { recursive: true });
  for (const item of fs.readdirSync(src)) {
    const srcPath = path.join(src, item);
    const dstPath = path.join(dst, item);
    if (fs.statSync(srcPath).isDirectory()) {
      copyDir(srcPath, dstPath);
    } else {
      fs.copyFileSync(srcPath, dstPath);
    }
  }
}

// Clean old data, recreate dir (avoids crash on missing DST)
if (fs.existsSync(DST)) fs.rmSync(DST, { recursive: true });
fs.mkdirSync(DST, { recursive: true });

// Copy all JSON files from root
const jsonFiles = fs.readdirSync(SRC).filter(f => f.endsWith('.json') || f.endsWith('.hpp'));
for (const f of jsonFiles) {
  fs.copyFileSync(path.join(SRC, f), path.join(DST, f));
}

// Copy subdirectories
const dirs = fs.readdirSync(SRC).filter(f => fs.statSync(path.join(SRC, f)).isDirectory());
for (const d of dirs) {
  copyDir(path.join(SRC, d), path.join(DST, d));
}

// Dumper exe → /data/cactousdumper.exe (Download tab card)
const exeSrc = path.resolve(ROOT, '..', 'target', 'release', 'cactousdumper.exe');
if (fs.existsSync(exeSrc)) {
  fs.copyFileSync(exeSrc, path.join(DST, 'cactousdumper.exe'));
  console.log('[copy-data] cactousdumper.exe copied');
}

// Every header + engine structs → ONE zip (the site offers a single total download)
const engDir = path.join(DST, 'engine');
if (fs.existsSync(engDir)) {
  try {
    const { execFileSync } = require('child_process');
    const zipPath = path.join(engDir, 'engine-headers.zip');
    const collect = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap(d => {
      const p = path.join(dir, d.name);
      return d.isDirectory() ? collect(p) : [p];
    });
    const seen = new Set();
    const inputs = [
      ...collect(DST).filter(f => /\.(h|hpp)$/i.test(f)),
      path.join(engDir, 'engine_structs.json'),
    ].filter(f => fs.existsSync(f) && f !== zipPath && !seen.has(f) && seen.add(f));
    if (inputs.length) {
      // Compress-Archive stores leaf names — basenames are unique across the dump (verified)
      execFileSync('powershell', ['-NoProfile', '-Command',
        `Compress-Archive -Force -Path ${inputs.map(f => `'${f}'`).join(',')} -DestinationPath '${zipPath}'`],
        { stdio: 'ignore' });
      console.log(`[copy-data] engine-headers.zip built (${inputs.length} files)`);
    }
  } catch (e) {
    console.log('[copy-data] engine-headers.zip skipped:', e.message);
  }
}

console.log(`[copy-data] ${jsonFiles.length} JSON files + ${dirs.length} dirs copied to public/data/`);

// Also copy the viewer HTML
const viewerSrc = path.resolve(ROOT, '..', 'src', 'site', 'template.html');
const viewerDst = path.join(ROOT, 'public', 'viewer.html');
if (fs.existsSync(viewerSrc)) {
  fs.copyFileSync(viewerSrc, viewerDst);
  console.log('[copy-data] viewer.html copied to public/');
}

// Copy comparison data
const cmpSrc = path.resolve(ROOT, '..', 'src', 'comparison', 'comparison.json');
if (fs.existsSync(cmpSrc)) {
  fs.copyFileSync(cmpSrc, path.join(DST, 'comparison.json'));
  console.log('[copy-data] comparison.json copied');
}

// Build info
const manifestSrc = path.join(SRC, 'manifest.json');
if (fs.existsSync(manifestSrc)) {
  const manifest = JSON.parse(fs.readFileSync(manifestSrc, 'utf8'));
  const buildInfo = {
    build_number: manifest.build_number,
    generated_at: manifest.generated_at,
    copied_at: new Date().toISOString(),
  };
  fs.writeFileSync(path.join(DST, '_build.json'), JSON.stringify(buildInfo, null, 2));
  console.log(`[copy-data] build info: #${manifest.build_number}`);
}
