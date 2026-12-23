import { puzzle } from './puzzle.js';

const board = document.getElementById('board');
const say = document.getElementById('say');
const again = document.getElementById('again');
const names = { p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen', k: 'king' };
const start = {};
puzzle.fen.split(' ')[0].split('/').forEach((row, r) => {
  let f = 0;
  for (const c of row) {
    if (/\d/.test(c)) f += Number(c);
    else start['abcdefgh'[f++] + (8 - r)] = c;
  }
});

const squares = {};
for (let r = 8; r >= 1; r--) {
  for (let f = 0; f < 8; f++) {
    const name = 'abcdefgh'[f] + r;
    const b = document.createElement('button');
    b.type = 'button';
    if ((f + r) % 2) b.className = 'dk';
    b.dataset.sq = name;
    board.append(b);
    squares[name] = b;
  }
}

let pos, from = null, over = false, timer = 0;

function paint(marks = {}) {
  for (const [name, b] of Object.entries(squares)) {
    const c = pos[name];
    b.classList.remove('last', 'sel', 'can', 'full', 'good', 'miss');
    b.replaceChildren();
    if (c) {
      const img = new Image();
      const white = c === c.toUpperCase();
      img.src = `pieces/${white ? 'w' : 'b'}${c.toLowerCase()}.svg`;
      img.alt = '';
      b.append(img);
      b.setAttribute('aria-label', `${name}, ${white ? 'white' : 'black'} ${names[c.toLowerCase()]}`);
    } else b.setAttribute('aria-label', name);
    if (marks[name]) b.classList.add(marks[name]);
  }
}

const lastMarks = () => ({ [puzzle.last.slice(0, 2)]: 'last', [puzzle.last.slice(2)]: 'last' });

function reset(text) {
  clearTimeout(timer);
  pos = { ...start };
  from = null;
  over = false;
  paint(lastMarks());
  if (text) say.textContent = text;
  again.textContent = 'Show the answer';
}

function select(name) {
  from = name;
  paint(lastMarks());
  squares[name].classList.add('sel');
  for (const uci of Object.keys(puzzle.legal)) {
    if (uci.startsWith(name)) {
      const to = squares[uci.slice(2, 4)];
      to.classList.add('can');
      if (pos[uci.slice(2, 4)]) to.classList.add('full');
    }
  }
}

function verdict(uci) {
  const [san, cp] = puzzle.legal[uci];
  if (uci === puzzle.played) return `${san} is what I played. It’s still winning, but the game goes on and the mate is gone. There’s something better.`;
  if (cp >= 150) return `${san} keeps you winning, but it isn’t mate. Look again.`;
  if (cp > -150) return `${san} gives up most of your advantage. Look again.`;
  return `${san} throws it away. Now Black is winning. Look again.`;
}

function move(uci) {
  const a = uci.slice(0, 2), z = uci.slice(2, 4);
  const right = uci === puzzle.answer;
  pos[z] = pos[a];
  delete pos[a];
  if (uci === 'e1g1') { pos.f1 = pos.h1; delete pos.h1; }
  from = null;
  over = true;
  paint({ [a]: right ? 'good' : 'miss', [z]: right ? 'good' : 'miss' });
  again.textContent = right ? 'Play it again' : 'Try again';
  if (!right) {
    say.textContent = verdict(uci);
    timer = setTimeout(() => { if (over) reset(); }, 3500);
  }
}

board.addEventListener('click', (e) => {
  const name = e.target.closest('button')?.dataset.sq;
  if (!name) return;
  if (over) {
    if (again.textContent === 'Play it again') return;
    reset();
  }
  const uci = from && from + name;
  if (uci && puzzle.legal[uci]) {
    move(uci);
    if (uci === puzzle.answer) say.textContent = 'Queen to f7, checkmate. The knight on e5 guards the queen, so the king can’t take it. You saw what I missed.';
  } else if (pos[name] && pos[name] === pos[name].toUpperCase() && name !== from) select(name);
  else { from = null; paint(lastMarks()); }
});

again.addEventListener('click', () => {
  if (over) return reset('Tap a white piece, then the square to move it to.');
  reset();
  move(puzzle.answer);
  say.textContent = 'Queen to f7, checkmate. The knight on e5 guards the queen, so the king can’t take it.';
});

reset();

const copy = document.getElementById('copy');
copy.addEventListener('click', async () => {
  const text = document.getElementById('prompt');
  try {
    await navigator.clipboard.writeText(text.textContent);
    copy.textContent = 'Copied';
    setTimeout(() => { copy.textContent = 'Copy'; }, 2000);
  } catch {
    getSelection().selectAllChildren(text);
  }
});
