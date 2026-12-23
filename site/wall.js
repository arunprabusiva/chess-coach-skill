// The wall of games: one canvas holding every board, and a camera that starts
// on the page's own board and pulls back until they all fit.
const LIGHT = '#ecd9b9', DARK = '#a9805d', GAP = 1.16;
const kinds = ['wp', 'wn', 'wb', 'wr', 'wq', 'wk', 'bp', 'bn', 'bb', 'br', 'bq', 'bk'];
const mix = (a, b, u) => a + (b - a) * u;

export function createWall(canvas, board, changed) {
  const ctx = canvas.getContext('2d');
  const stage = canvas.parentElement;
  let games = null, total = 1, sprites = [], blank = null, sheets = [], filled = 0, area = null;

  const sheet = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
  const COLS = 44;

  // Load the positions and pieces once the page itself has settled.
  async function load() {
    const [{ packed, count }, ...pieces] = await Promise.all([
      import('./boards.js'),
      ...kinds.map((k) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = `pieces/${k}.svg`; })),
    ]);
    const raw = Uint8Array.from(atob(packed), (c) => c.charCodeAt(0));
    sprites = pieces.map((img) => { const s = sheet(96, 96); s.getContext('2d').drawImage(img, 4, 4, 88, 88); return s; });
    blank = sheet(512, 512);
    const b = blank.getContext('2d');
    for (let i = 0; i < 64; i++) { b.fillStyle = ((i & 7) + (i >> 3)) % 2 ? DARK : LIGHT; b.fillRect((i & 7) * 64, (i >> 3) * 64, 64, 64); }
    total = count;
    // Small copies of every board, at three sizes, filled in a few at a time.
    const px = innerWidth <= 860 ? 56 : 64, rows = Math.ceil(count / COLS);
    sheets = [1, 2, 4].map((d) => ({ px: px / d, c: sheet(COLS * px / d, rows * px / d) }));
    games = raw;
    const big = sheets[0].c.getContext('2d');
    big.imageSmoothingQuality = 'high';
    await new Promise((done) => {
      const some = () => {
        const until = performance.now() + 6;
        while (filled < count && performance.now() < until) { paint(big, filled, (filled % COLS) * px, Math.floor(filled / COLS) * px, px); filled++; }
        if (filled < count) requestAnimationFrame(some); else done();
      };
      some();
    });
    for (let i = 1; i < 3; i++) {
      const g = sheets[i].c.getContext('2d'); g.imageSmoothingQuality = 'high';
      g.drawImage(sheets[i - 1].c, 0, 0, sheets[i].c.width, sheets[i].c.height);
    }
    changed();
  }
  const ready = () => load().catch(() => { games = null; });
  if (document.readyState === 'complete') ready(); else addEventListener('load', ready, { once: true });

  function paint(g, n, x, y, size) {
    g.drawImage(blank, x, y, size, size);
    const q = size / 8;
    for (let i = 0; i < 64; i++) {
      const v = games[n * 32 + (i >> 1)], p = i & 1 ? v & 15 : v >> 4;
      if (p) g.drawImage(sprites[p - 1], x + (i & 7) * q, y + (i >> 3) * q, q, q);
    }
  }

  // Where the wall sits: right of the text on a wide screen, the whole stage on a phone.
  function layout() {
    const s = stage.getBoundingClientRect(), vw = document.documentElement.clientWidth;
    const phone = innerWidth <= 860;
    const w = phone ? s.width : vw, h = stage.offsetHeight, dpr = Math.min(devicePixelRatio || 1, 2);
    const key = [w, h, dpr, s.left, board.offsetLeft, board.offsetTop, board.clientWidth].join();
    if (area && area.key === key) return area;
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    canvas.style.width = `${w}px`; canvas.style.left = `${phone ? 0 : -s.left}px`;
    const x0 = phone ? 0 : s.left - 36, rw = w - x0;
    canvas.style.maskImage = canvas.style.webkitMaskImage = phone ? '' : `linear-gradient(to right, transparent ${x0 - 40}px, #000 ${x0 + 50}px)`;
    // 1,935 is 43 x 45, so the wall is a full rectangle. Let the gaps stretch a
    // little to fill the space; past that, centre it.
    const n = 1935, wide = rw > h, cols = wide ? 45 : 43, rows = wide ? 43 : 45;
    const fit = Math.min(rw / cols, h / rows), sx = Math.min(rw / cols, fit * 1.2), sy = Math.min(h / rows, fit * 1.2);
    const left = x0 + (rw - cols * sx) / 2, top = (h - rows * sy) / 2;
    const mc = Math.floor(cols * 0.5), mr = Math.floor(rows * 0.45);
    // Board 0 (the page's own) sits near the middle; the others fill in around it.
    const cell = new Int32Array(n * 2);
    let k = 1;
    for (let i = 0; i < n; i++) {
      const c = i % cols, r = Math.floor(i / cols), at = c === mc && r === mr ? 0 : k++;
      if (at < n) { cell[at * 2] = c; cell[at * 2 + 1] = r; }
    }
    const W = board.clientWidth, bx = (phone ? 0 : s.left) + board.offsetLeft, by = board.offsetTop;
    area = { key, w, h, dpr, sx, sy, cols, rows, left, top, mc, mr, cell, W, bx, by, cx: bx + W / 2, cy: by + W / 2, small: fit / GAP };
    return area;
  }

  // far: 0 is the page's board at full size, 1 is the whole wall.
  function draw(far, alpha) {
    const a = layout();
    const size = a.W * (a.small / a.W) ** far;
    const share = (a.W - size) / (a.W - a.small || 1);
    const gx = size * mix(GAP, a.sx / a.small, share), gy = size * mix(GAP, a.sy / a.small, share);
    const px = mix(a.cx, a.left + (a.mc + 0.5) * a.sx, share), py = mix(a.cy, a.top + (a.mr + 0.5) * a.sy, share);
    const cam = {
      size, dx: px - a.cx, dy: py - a.cy,
      // Starting places for the 64 squares, in board units: small boards spread over the wall.
      spot: (i) => {
        const c = Math.floor(((i * 37) % 64 + 0.5) / 64 * a.cols), r = Math.floor(((i * 23 + 11) % 64 + 0.5) / 64 * a.rows), U = a.W / 8;
        return [(a.left + (c + 0.5) * a.sx - a.small / 2 - a.bx) / U, (a.top + (r + 0.5) * a.sy - a.small / 2 - a.by) / U, a.small / U];
      },
    };
    if (alpha <= 0 || !games) { canvas.style.visibility = 'hidden'; return cam; }
    canvas.style.visibility = 'visible';
    canvas.style.opacity = alpha;
    ctx.setTransform(a.dpr, 0, 0, a.dpr, 0, 0);
    ctx.clearRect(0, 0, a.w, a.h);
    const real = size * a.dpr, close = (a.w * a.h) / (gx * gy) < 80;   // few enough to draw piece by piece
    const from = [...sheets].reverse().find((s) => s.px >= real) || sheets[0];
    ctx.imageSmoothingQuality = close ? 'high' : 'medium';
    const count = Math.min(total, filled);
    for (let n = 0; n < count; n++) {
      const x = px + (a.cell[n * 2] - a.mc) * gx - size / 2, y = py + (a.cell[n * 2 + 1] - a.mr) * gy - size / 2;
      if (x > a.w || y > a.h || x + size < 0 || y + size < 0) continue;
      if (n === 0 && size > 56) continue;      // the real board is still in front
      if (close) paint(ctx, n, x, y, size);
      else ctx.drawImage(from.c, (n % COLS) * from.px, Math.floor(n / COLS) * from.px, from.px, from.px, x, y, size, size);
    }
    if (size < 56) {                            // keep the page's own game findable
      ctx.strokeStyle = '#fff'; ctx.lineWidth = Math.max(1.5, size * 0.1);
      ctx.strokeRect(px - size / 2 - 1, py - size / 2 - 1, size + 2, size + 2);
    }
    return cam;
  }
  addEventListener('resize', () => { area = null; });
  return { draw };
}
