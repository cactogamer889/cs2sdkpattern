import fs from 'fs';
import path from 'path';

export default function Home() {
  let viewerHtml = '';
  try {
    const p = path.join(process.cwd(), 'public', 'viewer.html');
    if (fs.existsSync(p)) viewerHtml = fs.readFileSync(p, 'utf8');
  } catch {}

  // Replace __DATA__ placeholder with null (viewer will fetch from /data/ endpoints)
  viewerHtml = viewerHtml.replace('const EMBEDDED = __DATA__;', 'const EMBEDDED = null;');

  return (
    <iframe
      srcDoc={viewerHtml}
      style={{ width: '100vw', height: '100vh', border: 'none' }}
      title="CS2 SDK Viewer"
    />
  );
}
