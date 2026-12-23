// The landing page's board. It is a playable puzzle first; as the page scrolls,
// the same 64 squares and pieces act out the story beside it.
import { puzzle, second } from './puzzle.js';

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
const queen2 = later.find((m) => m.home === second.from);
queen.img.style.zIndex = queen2.img.style.zIndex = 2;

/* ---------- the puzzle ---------- */
let from = null, over = false, solved = false, timer = 0, touched = false;
const lastMarks = () => ({ [puzzle.last.slice(0, 2)]: 'last', [puzzle.last.slice(2)]: 'last' });

function mark(marks = {}) {
  for (const [name, b] of Object.entries(squares)) {
    b.classList.remove('last', 'sel', 'can', 'full', 'good', 'miss', 'hot');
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
  if (!name || now > 0.05 || solved) return;
  if (over) reset();
  const uci = from && from + name;
  const man = first.find((m) => m.sq === name);
  if (uci && puzzle.legal[uci]) move(uci);
  else if (man && man.c === man.c.toUpperCase() && name !== from) select(name);
  else { from = null; mark(lastMarks()); }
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
// `now` is the position in the story: 0 is the puzzle, 1 to 4 are the steps,
// and up to 5 while the last step scrolls away.
const steps = [...document.querySelectorAll('[data-step]')];
let now = 0, target = 0, frame = 0, scene = -1;

const captions = [
  START,
  '10. Qe6+ is what I played.',
  '10. Qf7# is checkmate.',
  '1,935 games, shown as 64 squares.',
  '8…Qg4# was the move. Black to play.',
];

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
  const U = board.clientWidth / 8;
  const t = now;
  const telling = t > 0.05;
  if (telling && (touched || from)) { touched = false; reset(); }

  // 0-1: my move. 1-2: back, then the mate. The rest of the time she waits.
  if (telling) {
    const [ax, ay] = at('d5'), [bx, by] = at('e6'), [cx, cy] = at('f7');
    if (t <= 1) { const u = ease(t); queen.x = mix(ax, bx, u); queen.y = mix(ay, by, u); }
    else if (t <= 1.45) { const u = ease((t - 1) / 0.45); queen.x = mix(bx, ax, u); queen.y = mix(by, ay, u); }
    else { const u = ease((t - 1.5) / 0.45); queen.x = mix(ax, cx, u); queen.y = mix(ay, cy, u); }
  } else if (!over) [queen.x, queen.y] = at('d5');

  // Scenes change the colours, the caption and what is clickable.
  const s = t < 0.05 ? 0 : t < 0.5 ? 0.5 : t < 1.2 ? 1 : t < 1.75 ? 1.5 : t < 2.1 ? 2 : t < 2.55 ? 2.5 : t < 3.3 ? 3 : t < 4.55 ? 4 : 5;
  if (s !== scene) {
    scene = s;
    const m = {};
    if (s === 0 && !over) Object.assign(m, lastMarks());
    if (s === 0.5) Object.assign(m, lastMarks());
    if (s === 1) { m.d5 = 'miss'; m.e6 = 'miss'; }
    if (s === 2) { m.d5 = 'good'; m.f7 = 'good'; }
    if (s === 5) for (const q of [second.from, second.to]) { const [x, y] = flipped(q); m['abcdefgh'[x] + (8 - y)] = 'good'; }
    if (s !== 0 || !over) mark(m);
    if (s === 3) list.forEach((q) => q.b.classList.toggle('hot', q.slot.row === 0));
    tiles.inert = s !== 0;
    again.hidden = s !== 0;
    if (!(s === 0 && over)) say.textContent = captions[Math.min(4, Math.round(s === 0.5 ? 1 : s === 1.5 ? 2 : s))];
    board.setAttribute('aria-label', s === 0 ? 'Chess board, White to move' : 'Chess board following the story');
  }

  // 2-3: pieces leave and the squares fly into the chart. 3-4: they come back.
  const apart = t <= 3 ? (t - 2.12) / 0.8 : 1 - (t - 3.08) / 0.62;
  for (const q of list) {
    const u = ease(apart * 1.6 - q.delay * 0.6);
    const x = mix(q.x, q.slot.x, u), y = mix(q.y, q.slot.y, u), k = mix(1, 0.44 / 1.0016, u);
    const lift = Math.sin(u * Math.PI) * 0.5;
    q.b.style.transform = `translate(${x * U}px,${(y - lift) * U}px) rotate(${(Math.sin(u * Math.PI) * (q.dark ? 26 : -26)).toFixed(2)}deg) scale(${k.toFixed(4)})`;
  }
  const words = clamp(t <= 3 ? (t - 2.8) / 0.18 : 1 - (t - 3.03) / 0.12);
  tally.style.opacity = words; tally.style.visibility = words ? 'visible' : 'hidden';

  for (const m of first) {
    const gone = ease((t - 2.05) / 0.35 * 1.6 - m.delay * 0.6);
    pose(m, U, m.sq === null ? 0 : 1 - gone);
  }
  const g = ease((t - 4.1) / 0.45);
  const [px, py] = flipped(second.from), [qx, qy] = flipped(second.to);
  queen2.x = mix(px, qx, g); queen2.y = mix(py, qy, g);
  for (const m of later) pose(m, U, ease((t - 3.62) / 0.34 * 1.6 - m.delay * 0.6));
}
function pose(m, U, shown) {
  m.img.style.opacity = shown;
  m.img.style.visibility = shown ? 'visible' : 'hidden';
  m.img.style.transform = `translate(${m.x * U}px,${m.y * U}px) scale(${mix(0.4, 1, shown).toFixed(3)})`;
}

reset();
addEventListener('scroll', measure, { passive: true });
addEventListener('resize', () => { measure(); draw(); });
new ResizeObserver(draw).observe(board);
measure();
