// Рендерит index.html покадрово в rostok.mp4 и сводит со звуком music.wav.
// Запуск: node render_video.js [fps=60] [scale=2]   (scale=2 → 1080×1920, scale=4 → 2160×3840)
// Кадры считаются параллельно в нескольких вкладках браузера, затем склеиваются.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const path = require('path'), fs = require('fs'), os = require('os');
const FPS = +process.argv[2] || 60, SCALE = +process.argv[3] || 2;
const WORKERS = Math.max(1, Math.min(6, os.cpus().length));
const dir = __dirname, tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'rostok-'));

async function renderPart(browser, idx, from, to) {
  const p = await browser.newPage({ viewport: { width: 540, height: 960 } });
  await p.goto('file://' + path.join(dir, 'index.html') + '?s=' + SCALE, { waitUntil: 'domcontentloaded' });
  const out = path.join(tmp, `part${idx}.mp4`);
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-profile:v', 'high', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = from; i < to; i++) {
    const d = await p.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', .97); }, i / FPS);
    if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if ((i - from) % 300 === 0) console.log(`часть ${idx}: кадр ${i - from}/${to - from}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await p.close();
  return out;
}

(async () => {
  const browser = await chromium.launch();
  const total = Math.round(45 * FPS), per = Math.ceil(total / WORKERS);
  const parts = await Promise.all([...Array(WORKERS)].map((_, k) => renderPart(browser, k, k * per, Math.min(total, (k + 1) * per))));
  await browser.close();
  fs.writeFileSync(path.join(tmp, 'list.txt'), parts.map(p => `file '${p}'`).join('\n'));
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt'),
    '-i', path.join(dir, 'music.wav'), '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', path.join(dir, 'rostok.mp4')], { stdio: 'inherit' });
  fs.rmSync(tmp, { recursive: true });
  console.log('готово: rostok.mp4');
})();
