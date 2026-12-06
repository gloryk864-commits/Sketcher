// Сборка «Искорки»: события сцены → саундтрек → покадровый 3D-рендер (параллельно) → iskorka.mp4
// Запуск: node render_video.js [fps=30] [q=1]   (q=1 → 1080×1920)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), os = require('os');
const { spawn, execFileSync } = require('child_process');
const FPS = +process.argv[2] || 30, Q = +process.argv[3] || 1, DUR = 50;
const WORKERS = Math.max(1, Math.min(4, os.cpus().length));
const dir = __dirname, tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'iskorka-'));
const types = { '.html': 'text/html', '.js': 'text/javascript', '.wav': 'audio/wav', '.json': 'application/json' };
const srv = http.createServer((q, r) => {
  const f = path.join(dir, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(dir)) { r.writeHead(403); r.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
});
const launch = () => chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });

async function openPage(browser, port) {
  const p = await browser.newPage();
  await p.goto(`http://localhost:${port}/index.html?q=${Q}`);
  await p.waitForFunction(() => window.READY, null, { timeout: 180000 });
  return p;
}
async function renderPart(port, idx, from, to) {
  const browser = await launch(), p = await openPage(browser, port);
  const out = path.join(tmp, `part${idx}.mp4`);
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-profile:v', 'high', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = from; i < to; i++) {
    const d = await p.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', .96); }, i / FPS);
    if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if ((i - from) % 100 === 0) console.log(`часть ${idx}: ${i - from}/${to - from}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await browser.close();
  return out;
}

srv.listen(0, async () => {
  const port = srv.address().port;
  // 1. события → музыка
  { const b = await launch(), p = await openPage(b, port);
    fs.writeFileSync(path.join(dir, 'events.json'), JSON.stringify(await p.evaluate(() => collectEvents())));
    await b.close(); }
  execFileSync('python3', ['make_music.py'], { cwd: dir, stdio: 'inherit' });
  // 2. кадры
  const total = Math.round(DUR * FPS), per = Math.ceil(total / WORKERS);
  const parts = await Promise.all([...Array(WORKERS)].map((_, k) => renderPart(port, k, k * per, Math.min(total, (k + 1) * per))));
  srv.close();
  // 3. склейка + звук
  fs.writeFileSync(path.join(tmp, 'list.txt'), parts.map(p => `file '${p}'`).join('\n'));
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt'),
    '-i', path.join(dir, 'music.wav'), '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', path.join(dir, 'iskorka.mp4')], { stdio: 'inherit' });
  fs.rmSync(tmp, { recursive: true });
  console.log('готово: iskorka.mp4');
});
