import fs from 'fs';
import path from 'path';

function getViewerHTML() {
  try {
    const viewerPath = path.join(process.cwd(), 'public', 'viewer.html');
    if (fs.existsSync(viewerPath)) return fs.readFileSync(viewerPath, 'utf8');
  } catch {}
  return '<div style="color:#fff;padding:40px;text-align:center;font-family:sans-serif">Viewer not found</div>';
}

function getBuildInfo() {
  try {
    const buildPath = path.join(process.cwd(), 'public', 'data', '_build.json');
    if (fs.existsSync(buildPath)) return JSON.parse(fs.readFileSync(buildPath, 'utf8'));
  } catch {}
  return null;
}

export default function Home() {
  const html = getViewerHTML();
  const build = getBuildInfo();

  return (
    <div style={{ width: '100vw', height: '100vh', position: 'relative' }}>
      <div dangerouslySetInnerHTML={{ __html: html }} style={{ width: '100%', height: '100%' }} />
      {build && (
        <div style={{
          position: 'fixed', bottom: 8, right: 12, zIndex: 9999,
          fontSize: 10, color: '#64748b', fontFamily: 'monospace',
          background: 'rgba(10,14,23,.8)', padding: '3px 8px', borderRadius: 4,
        }}>
          build #{build.build_number} · {new Date(build.generated_at * 1000).toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })}
        </div>
      )}
    </div>
  );
}
