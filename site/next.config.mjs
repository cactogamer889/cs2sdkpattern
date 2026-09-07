import fs from 'fs';
import path from 'path';

/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'export',  // Static export for Vercel
  distDir: 'dist',
  images: { unoptimized: true },
};

// Generate build metadata at build time
function generateBuildInfo() {
  const buildInfoPath = path.join(process.cwd(), 'public', 'data', '_build.json');
  if (fs.existsSync(buildInfoPath)) {
    const buildInfo = JSON.parse(fs.readFileSync(buildInfoPath, 'utf8'));
    // Write to .next/build-info.json for the app to read
    const outDir = path.join(process.cwd(), '.next');
    fs.mkdirSync(outDir, { recursive: true });
    fs.writeFileSync(path.join(outDir, 'build-info.json'), JSON.stringify(buildInfo, null, 2));
  }
}

generateBuildInfo();

export default nextConfig;
