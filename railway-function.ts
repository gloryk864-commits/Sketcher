// Railway Function: serves the Sketcher one-page site (HTML copied from public/index.html)
const HTML = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Sketcher — draw an idea in seconds</title>
  <meta name="description" content="Sketcher is a tiny, distraction-free sketchpad that runs right in your browser." />
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>✏️</text></svg>" />
  <style>
    :root {
      --paper: #fbf8f1;
      --ink: #1f1d1a;
      --muted: #6b665d;
      --line: #e4ddcd;
      --accent: #e2553a;
      --card: #ffffff;
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle, var(--line) 1px, transparent 1px) 0 0 / 22px 22px,
        var(--paper);
      line-height: 1.55;
    }
    a { color: inherit; }
    .wrap { max-width: 1080px; margin: 0 auto; padding: 0 24px; }

    header {
      position: sticky; top: 0; z-index: 10;
      background: color-mix(in srgb, var(--paper) 88%, transparent);
      backdrop-filter: blur(6px);
      border-bottom: 1px solid var(--line);
    }
    header .wrap { display: flex; align-items: center; justify-content: space-between; height: 64px; }
    .logo { font-weight: 800; font-size: 1.25rem; text-decoration: none; letter-spacing: -0.02em; }
    .logo span { color: var(--accent); }
    nav a { margin-left: 22px; text-decoration: none; color: var(--muted); font-size: .95rem; }
    nav a:hover { color: var(--ink); }

    .hero { padding: 88px 0 56px; text-align: center; }
    .hero h1 {
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(2.4rem, 6vw, 4.2rem);
      line-height: 1.05; margin: 0 0 18px; letter-spacing: -0.02em;
    }
    .hero h1 em { font-style: italic; color: var(--accent); }
    .hero p { font-size: 1.15rem; color: var(--muted); max-width: 560px; margin: 0 auto 30px; }
    .btn {
      display: inline-block; padding: 13px 24px; border-radius: 999px;
      background: var(--ink); color: var(--paper); text-decoration: none; font-weight: 600;
      border: 2px solid var(--ink); transition: transform .15s ease;
    }
    .btn:hover { transform: translateY(-2px); }
    .btn.ghost { background: transparent; color: var(--ink); margin-left: 8px; }

    section { padding: 56px 0; }
    h2 { font-family: Georgia, serif; font-size: 2rem; margin: 0 0 8px; letter-spacing: -0.01em; }
    .lead { color: var(--muted); margin: 0 0 28px; }

    .pad {
      background: var(--card); border: 1px solid var(--line); border-radius: 16px;
      box-shadow: 0 20px 40px -24px rgba(31, 29, 26, .35); overflow: hidden;
    }
    .toolbar {
      display: flex; flex-wrap: wrap; gap: 14px; align-items: center;
      padding: 12px 16px; border-bottom: 1px solid var(--line); background: #fdfcf8;
    }
    .swatch {
      width: 26px; height: 26px; border-radius: 50%; border: 2px solid #fff;
      box-shadow: 0 0 0 1px var(--line); cursor: pointer; padding: 0;
    }
    .swatch[aria-pressed="true"] { box-shadow: 0 0 0 2px var(--ink); }
    .toolbar label { font-size: .9rem; color: var(--muted); display: flex; align-items: center; gap: 8px; }
    .toolbar .spacer { flex: 1; }
    .tool {
      font: inherit; font-size: .9rem; padding: 6px 14px; border-radius: 8px;
      border: 1px solid var(--line); background: #fff; cursor: pointer;
    }
    .tool:hover { border-color: var(--ink); }
    canvas { display: block; width: 100%; height: 420px; touch-action: none; cursor: crosshair; }

    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 20px; }
    .card {
      background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 24px;
    }
    .card .icon { font-size: 1.6rem; }
    .card h3 { margin: 10px 0 6px; font-size: 1.1rem; }
    .card p { margin: 0; color: var(--muted); font-size: .96rem; }

    .cta {
      text-align: center; background: var(--ink); color: var(--paper);
      border-radius: 20px; padding: 56px 24px; margin: 24px 0 64px;
    }
    .cta h2 { color: var(--paper); }
    .cta p { color: #c9c3b6; margin: 0 0 24px; }
    .cta .btn { background: var(--accent); border-color: var(--accent); color: #fff; }

    footer { border-top: 1px solid var(--line); padding: 28px 0; color: var(--muted); font-size: .9rem; }
    footer .wrap { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; }

    @media (max-width: 600px) {
      nav a:not(:last-child) { display: none; }
      canvas { height: 320px; }
      .btn.ghost { margin: 10px 0 0; }
    }
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <a class="logo" href="#">Sketch<span>er</span></a>
      <nav>
        <a href="#try">Try it</a>
        <a href="#features">Features</a>
        <a href="#start">Get started</a>
      </nav>
    </div>
  </header>

  <main>
    <section class="hero">
      <div class="wrap">
        <h1>Draw an idea<br /><em>before it fades.</em></h1>
        <p>Sketcher is a tiny, distraction-free sketchpad that lives in your browser. No sign-up, no clutter — just you and a blank page.</p>
        <a class="btn" href="#try">Start sketching</a>
        <a class="btn ghost" href="#features">Learn more</a>
      </div>
    </section>

    <section id="try">
      <div class="wrap">
        <h2>Try it right here</h2>
        <p class="lead">Click and drag (or use your finger) to draw. Save your sketch as a PNG when you're done.</p>
        <div class="pad">
          <div class="toolbar">
            <div id="colors" style="display:flex; gap:8px" role="group" aria-label="Colors"></div>
            <label>Size <input id="size" type="range" min="1" max="30" value="4" /></label>
            <span class="spacer"></span>
            <button class="tool" id="eraser" aria-pressed="false">Eraser</button>
            <button class="tool" id="undo">Undo</button>
            <button class="tool" id="clear">Clear</button>
            <button class="tool" id="save">Save PNG</button>
          </div>
          <canvas id="canvas" aria-label="Drawing canvas"></canvas>
        </div>
      </div>
    </section>

    <section id="features">
      <div class="wrap">
        <h2>Small tool, big ideas</h2>
        <p class="lead">Everything you need to get a thought out of your head, nothing you don't.</p>
        <div class="grid">
          <div class="card"><div class="icon">⚡</div><h3>Instant</h3><p>Opens in a blink. No accounts, no loading screens, no waiting.</p></div>
          <div class="card"><div class="icon">📱</div><h3>Works everywhere</h3><p>Mouse, trackpad, touch or stylus — on desktop, tablet and phone.</p></div>
          <div class="card"><div class="icon">🔒</div><h3>Private by default</h3><p>Your drawings never leave your device unless you choose to save them.</p></div>
          <div class="card"><div class="icon">💾</div><h3>One-click export</h3><p>Download your sketch as a crisp PNG and drop it anywhere.</p></div>
        </div>
      </div>
    </section>

    <section id="start">
      <div class="wrap">
        <div class="cta">
          <h2>Your next idea starts with a line.</h2>
          <p>Grab a color and make your mark.</p>
          <a class="btn" href="#try">Open the sketchpad</a>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <span>© <span id="year"></span> Sketcher</span>
      <span>Made with ✏️ and a blank page.</span>
    </div>
  </footer>

  <script>
    document.getElementById("year").textContent = new Date().getFullYear();

    const canvas = document.getElementById("canvas");
    const ctx = canvas.getContext("2d");
    const sizeInput = document.getElementById("size");
    const eraserBtn = document.getElementById("eraser");
    const palette = ["#1f1d1a", "#e2553a", "#f2a541", "#3a9d5d", "#2f6fdb", "#8a4fd8"];
    let color = palette[0];
    let erasing = false;
    let drawing = false;
    let last = null;
    const history = [];

    const colorsEl = document.getElementById("colors");
    palette.forEach((c, i) => {
      const b = document.createElement("button");
      b.className = "swatch";
      b.style.background = c;
      b.setAttribute("aria-label", "Color " + c);
      b.setAttribute("aria-pressed", i === 0 ? "true" : "false");
      b.onclick = () => {
        color = c;
        erasing = false;
        eraserBtn.setAttribute("aria-pressed", "false");
        colorsEl.querySelectorAll(".swatch").forEach(s => s.setAttribute("aria-pressed", "false"));
        b.setAttribute("aria-pressed", "true");
      };
      colorsEl.appendChild(b);
    });

    function resize() {
      const snapshot = canvas.width ? canvas.toDataURL() : null;
      const dpr = window.devicePixelRatio || 1;
      const rect = canvas.getBoundingClientRect();
      canvas.width = Math.round(rect.width * dpr);
      canvas.height = Math.round(rect.height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.fillStyle = "#fff";
      ctx.fillRect(0, 0, rect.width, rect.height);
      if (snapshot) {
        const img = new Image();
        img.onload = () => ctx.drawImage(img, 0, 0, rect.width, rect.height);
        img.src = snapshot;
      }
    }
    window.addEventListener("resize", resize);
    resize();

    function pos(e) {
      const r = canvas.getBoundingClientRect();
      return { x: e.clientX - r.left, y: e.clientY - r.top };
    }
    function pushHistory() {
      history.push(canvas.toDataURL());
      if (history.length > 30) history.shift();
    }

    canvas.addEventListener("pointerdown", e => {
      pushHistory();
      drawing = true;
      last = pos(e);
      canvas.setPointerCapture(e.pointerId);
      ctx.beginPath();
      ctx.arc(last.x, last.y, sizeInput.value / 2, 0, Math.PI * 2);
      ctx.fillStyle = erasing ? "#fff" : color;
      ctx.fill();
    });
    canvas.addEventListener("pointermove", e => {
      if (!drawing) return;
      const p = pos(e);
      ctx.strokeStyle = erasing ? "#fff" : color;
      ctx.lineWidth = sizeInput.value;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath();
      ctx.moveTo(last.x, last.y);
      ctx.lineTo(p.x, p.y);
      ctx.stroke();
      last = p;
    });
    ["pointerup", "pointercancel", "pointerleave"].forEach(ev =>
      canvas.addEventListener(ev, () => { drawing = false; })
    );

    eraserBtn.onclick = () => {
      erasing = !erasing;
      eraserBtn.setAttribute("aria-pressed", String(erasing));
      eraserBtn.style.borderColor = erasing ? "#1f1d1a" : "";
    };
    document.getElementById("undo").onclick = () => {
      const prev = history.pop();
      if (!prev) return;
      const img = new Image();
      const r = canvas.getBoundingClientRect();
      img.onload = () => {
        ctx.fillStyle = "#fff";
        ctx.fillRect(0, 0, r.width, r.height);
        ctx.drawImage(img, 0, 0, r.width, r.height);
      };
      img.src = prev;
    };
    document.getElementById("clear").onclick = () => {
      pushHistory();
      const r = canvas.getBoundingClientRect();
      ctx.fillStyle = "#fff";
      ctx.fillRect(0, 0, r.width, r.height);
    };
    document.getElementById("save").onclick = () => {
      const a = document.createElement("a");
      a.download = "sketch.png";
      a.href = canvas.toDataURL("image/png");
      a.click();
    };
  </script>
</body>
</html>
`;

Bun.serve({
  port: Number(Bun.env.PORT) || 3000,
  hostname: "0.0.0.0",
  fetch(req) {
    const { pathname } = new URL(req.url);
    if (pathname === "/health") return new Response("ok");
    return new Response(HTML, { headers: { "Content-Type": "text/html; charset=utf-8" } });
  },
});
console.log("Sketcher listening");
