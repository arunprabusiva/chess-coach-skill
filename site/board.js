// The landing page's board. It is a playable puzzle first; as the page scrolls,
// the same 64 squares and pieces act out the story beside it.
import { puzzle, second } from './puzzle.js';
import { createWall } from './wall.js';

const $ = (id) => document.getElementById(id);
const board = $('board'), tiles = $('tiles'), men = $('men'), tally = $('tally');
const say = $('say'), again = $('again');
const names = { p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen', k: 'king' };
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const clamp = (x) => Math.max(0, Math.min(1, x));
const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const mix = (a, b, u) => a + (b - a) * u;
const at = (sq) => [sq.charCodeAt(0) - 97, 8 - Number(sq[1])];     // White's view
const flipped = (sq) => { const [x, y] = at(sq); return [7 - x, 7 - y]; };

function placement(fen) {
  const out = {};
  fen.split(' ')[0].split('/').forEach((row, r) => {
    let f = 0;
    for (const c of row) {
      if (/\d/.test(c)) f += Number(c);
      else out['abcdefgh'[f++] + (8 - r)] = c;
    }
  });
  return out;
}

/* ---------- squares ---------- */
// Where each square goes when the board becomes the chart: rows of small
// squares, one row per kind of mistake. The counts add up to 64.
const counts = [32, 12, 6, 6, 5, 3];
const S = 0.48, ROW = 8 / 6, slots = [];
counts.forEach((n, row) => {
  for (let i = 0; i < n; i++) {
    const across = n > 12 ? 16 : Math.ceil(n / 2);
    slots.push({ x: (i % across) * S, y: row * ROW + 0.36 + Math.floor(i / across) * S, row });
  }
  tally.children[row].style.top = `${(row * ROW) / 8 * 100}%`;
});

const squares = {}, list = [];
for (let r = 0; r < 8; r++) {
  for (let f = 0; f < 8; f++) {
    const name = 'abcdefgh'[f] + (8 - r);
    const b = document.createElement('button');
    b.type = 'button';
    b.dataset.sq = name;
    b.tabIndex = name === 'd5' ? 0 : -1;
    if ((f + r) % 2) b.className = 'dk';
    tiles.append(b);
    squares[name] = b;
    list.push({ b, x: f, y: r, dark: (f + r) % 2 === 1 });
  }
}
// Neighbours on the board stay near each other in the chart.
list.forEach((t, i) => { t.slot = slots[i]; t.delay = ((t.x * 5 + t.y * 3) % 11) / 11; });

/* ---------- pieces ---------- */
function cast(fen, where) {
  return Object.entries(placement(fen)).map(([sq, c], i) => {
    const img = new Image();
    img.src = `pieces/${c === c.toUpperCase() ? 'w' : 'b'}${c.toLowerCase()}.svg`;
    img.alt = '';
    men.append(img);
    const [x, y] = where(sq);
    return { img, sq, home: sq, c, x, y, delay: ((i * 7) % 13) / 13 };
  });
}
const first = cast(puzzle.fen, at);
const later = cast(second.fen, flipped);
const queen = first.find((m) => m.home === 'd5');
const king = first.find((m) => m.home === 'e8');
const queen2 = later.find((m) => m.home === second.from);
queen.img.style.zIndex = queen2.img.style.zIndex = 2;

/* ---------- the puzzle ---------- */
let from = null, over = false, solved = false, timer = 0, touched = false;
const lastMarks = () => ({ [puzzle.last.slice(0, 2)]: 'last', [puzzle.last.slice(2)]: 'last' });

function mark(marks = {}) {
  for (const [name, b] of Object.entries(squares)) {
    b.classList.remove('last', 'sel', 'can', 'full', 'good', 'miss', 'hot', 'shut');
    if (marks[name]) b.classList.add(marks[name]);
  }
}
function labels() {
  const on = Object.fromEntries(first.filter((m) => m.sq).map((m) => [m.sq, m.c]));
  for (const [name, b] of Object.entries(squares)) {
    const c = on[name];
    b.setAttribute('aria-label', c ? `${name}, ${c === c.toUpperCase() ? 'white' : 'black'} ${names[c.toLowerCase()]}` : name);
  }
}
const START = 'Tap a white piece, then the square to move it to.';
function reset(text) {
  clearTimeout(timer);
  for (const m of first) { m.sq = m.home; [m.x, m.y] = at(m.home); }
  from = null; over = false; solved = false;
  mark(lastMarks()); labels(); draw();
  if (text) say.textContent = text;
  again.textContent = 'Show the answer';
}
function select(name) {
  from = name;
  mark({ ...lastMarks(), [name]: 'sel' });
  for (const uci of Object.keys(puzzle.legal)) {
    if (!uci.startsWith(name)) continue;
    const to = uci.slice(2, 4);
    squares[to].classList.add('can');
    if (first.some((m) => m.sq === to)) squares[to].classList.add('full');
  }
}
function verdict(uci) {
  const [san, cp] = puzzle.legal[uci];
  if (uci === puzzle.played) return `${san} is what I played. It’s still winning, but the mate is gone. There’s something better.`;
  if (cp >= 150) return `${san} keeps you winning, but it isn’t mate. Look again.`;
  if (cp > -150) return `${san} gives up most of your advantage. Look again.`;
  return `${san} throws it away. Now Black is winning. Look again.`;
}
function put(a, z) {
  const taken = first.find((m) => m.sq === z);
  if (taken) taken.sq = null;
  const m = first.find((p) => p.sq === a);
  m.sq = z; [m.x, m.y] = at(z);
}
function move(uci) {
  const a = uci.slice(0, 2), z = uci.slice(2, 4);
  touched = true; from = null; over = true; solved = uci === puzzle.answer;
  put(a, z);
  if (uci === 'e1g1') put('h1', 'f1');
  mark({ [a]: solved ? 'good' : 'miss', [z]: solved ? 'good' : 'miss' });
  labels(); draw();
  again.textContent = solved ? 'Play it again' : 'Try again';
  if (solved) say.textContent = 'Queen to f7, checkmate. You saw what I missed. Scroll down for what I did instead.';
  else { say.textContent = verdict(uci); timer = setTimeout(() => reset(), 3500); }
}
tiles.addEventListener('click', (e) => {
  const name = e.target.closest('button')?.dataset.sq;
  if (dragged) { dragged = false; return; }
  if (!name || now > 0.05 || solved) return;
  if (over) reset();
  const uci = from && from + name;
  const man = first.find((m) => m.sq === name);
  if (uci && puzzle.legal[uci]) move(uci);
  else if (man && man.c === man.c.toUpperCase() && name !== from) select(name);
  else { from = null; mark(lastMarks()); }
});
// With a mouse, pieces can also be dragged. Touch keeps tap-tap, so a finger
// on the board still scrolls the page.
let held = null, dragged = false;
tiles.addEventListener('pointerdown', (e) => {
  if (e.pointerType !== 'mouse' || e.button || now > 0.05 || over) return;
  const name = e.target.closest('button')?.dataset.sq;
  const man = first.find((m) => m.sq === name && m.c === m.c.toUpperCase());
  if (man) { held = { man, name, x: e.clientX, y: e.clientY }; dragged = false; }
});
addEventListener('pointermove', (e) => {
  if (!held) return;
  if (!dragged && Math.hypot(e.clientX - held.x, e.clientY - held.y) < 5) return;
  if (!dragged) { dragged = true; select(held.name); board.classList.add('drag'); held.man.img.style.zIndex = 5; }
  const box = board.getBoundingClientRect(), U = box.width / 8;
  held.man.x = (e.clientX - box.left) / U - 0.5; held.man.y = (e.clientY - box.top) / U - 0.5;
  draw();
});
addEventListener('pointerup', (e) => {
  if (!held) return;
  const { man, name } = held; held = null;
  if (!dragged) return;
  board.classList.remove('drag'); man.img.style.zIndex = man === queen ? 2 : '';
  const to = document.elementFromPoint(e.clientX, e.clientY)?.closest('#tiles button')?.dataset.sq;
  [man.x, man.y] = at(name);
  if (to && puzzle.legal[name + to]) move(name + to);
  else { from = null; mark(lastMarks()); draw(); }
});
// One tab stop for the board; arrow keys move between squares.
tiles.addEventListener('keydown', (e) => {
  const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
  const sq = e.target.dataset.sq;
  if (!d || !sq) return;
  e.preventDefault();
  const [x, y] = at(sq), nx = x + d[0], ny = y + d[1];
  if (nx < 0 || nx > 7 || ny < 0 || ny > 7) return;
  const to = squares['abcdefgh'[nx] + (8 - ny)];
  e.target.tabIndex = -1; to.tabIndex = 0; to.focus();
});
again.addEventListener('click', () => {
  if (over) return reset(START);
  reset(); move(puzzle.answer);
  say.textContent = 'Queen to f7, checkmate. The knight on e5 guards the queen, so the king can’t take it.';
});

/* ---------- the story ---------- */
// `now` is the position in the story: 0 is the puzzle, 1 to 5 are the steps,
// and up to 6 while the last step scrolls away. Everything on the board is
// worked out from it, so scrolling back plays the story backwards.
const steps = [...document.querySelectorAll('[data-step]')];
let now = 0, target = 0, frame = 0, scene = -1;

const captions = [
  START,
  '10. Qe6+ is what I played.',
  '10. Qf7# is checkmate. The king has nowhere to go.',
  '',
  '1,935 games, shown as 64 squares.',
  '8…Qg4# was the move. Black to play.',
];
const hero = document.querySelector('.hero'), rays = document.querySelectorAll('#rays line');
const wall = createWall($('wall'), board, () => draw());
const blue = [27, 67, 192], night = [9, 16, 48];
const fall = (x) => { x = clamp(x); return x < 0.6 ? (x / 0.6) ** 2 : 1 - 0.12 * Math.sin((x - 0.6) / 0.4 * Math.PI); };
let born = calm.matches ? 1 : 0;

function measure() {
  // A step's scene is finished by the time its text reaches the reading line:
  // mid-screen beside the board, or a little below the board on a phone.
  const phone = innerWidth <= 860, last = steps.length - 1;
  const under = $('board').parentElement.offsetHeight;
  const line = phone ? under + (innerHeight - under) * 0.45 : innerHeight / 2;
  const marks = steps.map((s) => { const r = s.getBoundingClientRect(); return phone ? r.top : r.top + r.height / 2; });
  if (phone) marks[0] = marks[1] - innerHeight * 0.6;
  let t = 0;
  if (scrollY >= 8) {
    if (line >= marks[last]) t = last + clamp((line - marks[last]) / (innerHeight * 0.4));
    else for (let i = 0; i < last; i++) {
      if (line >= marks[i] && line < marks[i + 1]) { t = i + clamp(((line - marks[i]) / (marks[i + 1] - marks[i]) - 0.2) / 0.6); break; }
    }
  }
  target = calm.matches ? Math.round(t) : t;
  if (!frame) frame = requestAnimationFrame(tick);
}
function tick() {
  frame = 0;
  now = calm.matches || Math.abs(target - now) < 0.002 ? target : mix(now, target, 0.16);
  draw();
  if (now !== target) frame = requestAnimationFrame(tick);
}

function draw() {
  const W = board.clientWidth, U = W / 8, t = now;
  const telling = t > 0.05;
  if (telling && (touched || from || held)) { touched = false; held = null; reset(); }

  // 0-1: my move. 1-2: back, then the mate.
  if (telling) {
    const [ax, ay] = at('d5'), [bx, by] = at('e6'), [cx, cy] = at('f7');
    if (t <= 1) { const u = ease(t); queen.x = mix(ax, bx, u); queen.y = mix(ay, by, u); }
    else if (t <= 1.35) { const u = ease((t - 1) / 0.35); queen.x = mix(bx, ax, u); queen.y = mix(by, ay, u); }
    else { const u = ease((t - 1.38) / 0.32); queen.x = mix(ax, cx, u); queen.y = mix(ay, cy, u); }
  } else if (!over && !held) [queen.x, queen.y] = at('d5');

  const s = t < 0.05 ? 0 : t < 0.5 ? 0.5 : t < 1.2 ? 1 : t < 1.68 ? 1.5 : t < 2.6 ? 2 : t < 3.4 ? 3 : t < 4.3 ? 4 : t < 5.55 ? 5 : 6;
  if (s !== scene) {
    scene = s;
    const m = {};
    if ((s === 0 && !over) || s === 0.5) Object.assign(m, lastMarks());
    if (s === 1) { m.d5 = 'miss'; m.e6 = 'miss'; }
    if (s === 2) Object.assign(m, { d5: 'good', f7: 'good', d7: 'shut', e7: 'shut', f8: 'shut' });
    if (s === 6) for (const q of [second.from, second.to]) { const [x, y] = flipped(q); m['abcdefgh'[x] + (8 - y)] = 'good'; }
    if (s !== 0 || !over) mark(m);
    if (s === 4) list.forEach((q) => q.b.classList.toggle('hot', q.slot.row === 0));
    tiles.inert = s !== 0;
    again.hidden = s !== 0;
    if (!(s === 0 && over)) say.textContent = captions[Math.min(5, s === 0.5 ? 1 : s === 1.5 ? 2 : s)];
    board.setAttribute('aria-label', s === 0 ? 'Chess board, White to move' : 'Chess board following the story');
  }

  // The mate lands: lines from knight to queen to king, a shudder through the
  // squares, and the king goes down.
  rays.forEach((l, i) => {
    const on = clamp((t - 1.7 - i * 0.07) / 0.08) * (1 - clamp((t - 2.1) / 0.08));
    l.style.strokeDashoffset = 1 - on; l.style.opacity = on ? 0.9 : 0;
  });
  const down = fall((t - 1.8) / 0.18);
  const shock = (x, y) => {
    const far = Math.hypot(x - 5, y - 1), w = (t - 1.7) / 0.3 * 12 - far;
    return w > 0 && w < 3 ? Math.sin(w / 3 * Math.PI) * 0.16 * Math.exp(-far / 5) : 0;
  };

  // 2-3: the camera pulls back until this board is one of 1,935.
  const far = ease((t - 2.15) / 0.78), leave = ease((t - 3.08) / 0.4);
  const cam = wall.draw(far, t > 2.12 && t < 3.55 ? Math.min(clamp((t - 2.12) / 0.16), 1 - leave) : 0);
  const pulled = t > 2.12 && t <= 3;
  board.style.transform = pulled ? `translate(${cam.dx}px,${cam.dy}px) scale(${cam.size / W})` : '';
  board.style.opacity = pulled ? clamp((cam.size - 26) / 30) : 1;
  say.style.opacity = t <= 3 ? 1 - clamp((t - 2.08) / 0.07) : clamp((t - 3.45) / 0.1);
  const dark = Math.min(far, 1 - ease((t - 3.2) / 0.5));
  hero.style.setProperty('--ground', `rgb(${blue.map((v, i) => Math.round(mix(v, night[i], dark))).join()})`);

  // 3-4: 64 of those boards become squares and fly into the chart.
  // 4-5: the squares make a board again.
  const packed = t > 3;
  const fly = packed ? (t <= 4 ? (t - 3.14) / 0.72 : 1 - (t - 4.08) / 0.62) : 0;
  const seen = packed && t < 3.4 ? clamp((t - 3.04) / 0.12) : 1;
  for (const [i, q] of list.entries()) {
    const u = ease(fly * 1.5 - q.delay * 0.5), arc = Math.sin(u * Math.PI);
    const home = packed && t < 4 ? cam.spot(i) : [q.x, q.y, 1];
    const x = mix(home[0], q.slot.x, u), y = mix(home[1], q.slot.y, u) - arc * 0.5 - (packed ? 0 : shock(q.x, q.y));
    const k = mix(home[2], 0.44, u) + arc * (t < 4 ? 0.35 : 0);
    const turn = arc * (q.dark ? 1 : -1);
    q.b.style.transform = arc > 0.001
      ? `translate(${x * U}px,${y * U}px) perspective(${W}px) rotateX(${turn * 70}deg) rotateY(${turn * 50}deg) rotateZ(${turn * 26}deg) scale(${k})`
      : `translate(${x * U}px,${y * U}px) scale(${k})`;
    q.b.style.opacity = seen;
  }
  const words = clamp(t <= 4 ? (t - 3.82) / 0.16 : 1 - (t - 4.03) / 0.1);
  tally.style.opacity = words; tally.style.visibility = words ? 'visible' : 'hidden';

  for (const m of first) {
    const drop = telling ? 1 : ease(born * 1.7 - m.delay * 0.7);
    pose(m, U, m.sq === null || packed ? 0 : drop, (1 - drop) * -0.8 - shock(m.x, m.y), m === king ? down : 0);
  }
  const g = ease((t - 5.1) / 0.45);
  const [px, py] = flipped(second.from), [qx, qy] = flipped(second.to);
  queen2.x = mix(px, qx, g); queen2.y = mix(py, qy, g);
  for (const m of later) pose(m, U, ease((t - 4.62) / 0.34 * 1.6 - m.delay * 0.6), 0, 0);
}
function pose(m, U, shown, lift, down) {
  m.img.style.opacity = shown;
  m.img.style.visibility = shown ? 'visible' : 'hidden';
  // A fallen king lies towards the empty square beside him.
  m.img.style.transform = `translate(${(m.x + down * 0.18) * U}px,${(m.y + lift + down * 0.14) * U}px) rotate(${down * 82}deg) scale(${mix(0.4, 1, shown).toFixed(3)})`;
}
function enter(start) {
  const step = (n) => { born = clamp((n - start) / 900); draw(); if (born < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
}

reset();
addEventListener('scroll', measure, { passive: true });
addEventListener('resize', () => { measure(); draw(); });
new ResizeObserver(draw).observe(board);
measure();
if (born < 1) enter(performance.now());
