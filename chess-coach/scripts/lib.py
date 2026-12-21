"""Shared helpers for the chess-coach scripts (python-chess based)."""
import chess, chess.pgn, math, json, os, re, shutil, datetime

# ---------- engine ----------
def find_engine(path=None):
    for p in [path, shutil.which("stockfish"), "/usr/games/stockfish", "/usr/local/bin/stockfish",
              "/opt/homebrew/bin/stockfish", "/usr/bin/stockfish"]:
        if p and os.path.exists(p):
            return p
    raise SystemExit("Stockfish not found. Install it (apt-get install -y stockfish, brew install stockfish) "
                     "or pass --engine /path/to/stockfish")

# ---------- scoring ----------
def wp(cp):
    """Winning chances 0..100 for the side the cp is from (Lichess formula)."""
    cp = max(-1500, min(1500, cp))
    return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)

def acc(drop):
    """Move accuracy 0..100 from a drop in winning chances (Lichess formula)."""
    return max(0.0, min(100.0, 103.1668 * math.exp(-0.04354 * drop) - 3.1669))

def score_cp(pov_score):
    """python-chess PovScore -> int centipawns, mates encoded as +-(10000 - plies)."""
    if pov_score.is_mate():
        m = pov_score.mate()
        if m == 0:
            return -10000
        return (10000 - abs(m)) * (1 if m > 0 else -1)
    return pov_score.score()

def fmt_cp(cp):
    if cp is None:
        return ""
    if abs(cp) >= 9000:
        n = 10000 - abs(cp)
        if cp > 0:
            return f"mate in {(n + 1) // 2}" if n else "checkmate"
        return f"you get mated in {(n + 1) // 2}" if n else "mated"
    return f"{cp / 100:+.1f}"

BLUNDER, MISTAKE, INACC = 20, 10, 5   # drops in winning chances (percentage points)

# ---------- material ----------
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}
NAME = {chess.PAWN: "pawn", chess.KNIGHT: "knight", chess.BISHOP: "bishop", chess.ROOK: "rook",
        chess.QUEEN: "queen", chess.KING: "king"}

def mat(b, color):
    return sum(VAL[p.piece_type] for p in b.piece_map().values() if p.color == color)

def phase(b, ply):
    pieces = sum(1 for p in b.piece_map().values() if p.piece_type not in (chess.PAWN, chess.KING))
    if pieces <= 6:
        return "end"
    return "open" if ply < 20 else "mid"

def line_outcome(board, pv, color, maxply=12):
    """Follow a PV and report material gain / mate for `color`."""
    b = board.copy(); start = mat(b, color) - mat(b, not color)
    for k, mv in enumerate(pv[:maxply]):
        if mv not in b.legal_moves:
            break
        b.push(mv)
        if b.is_checkmate():
            return dict(gain=0, mate=(not b.turn) == color, matedme=(not b.turn) != color, plies=k + 1)
    return dict(gain=(mat(b, color) - mat(b, not color)) - start, mate=False, matedme=False, plies=len(pv[:maxply]))

def gain_words(g):
    if g >= 8: return "wins the queen"
    if g >= 5: return "wins a rook"
    if g >= 3: return "wins a piece"
    if g >= 2: return "wins two pawns"
    if g >= 1: return "wins a pawn"
    return None

def loss_words(g):
    if g <= -8: return "lose your queen"
    if g <= -5: return "lose a rook"
    if g <= -3: return "lose a piece"
    if g <= -2: return "lose two pawns"
    if g <= -1: return "lose a pawn"
    return None

def san_line(board, pv, n=6):
    b = board.copy(); out = []
    for mv in pv[:n]:
        if mv not in b.legal_moves:
            break
        num = (f"{b.fullmove_number}. ") if b.turn == chess.WHITE else (f"{b.fullmove_number}... " if not out else "")
        out.append(num + b.san(mv)); b.push(mv)
    return " ".join(out)

def is_hanging_sac(b_before, mv):
    """Moved piece (value >= 3) lands where the opponent can take it for profit."""
    p = b_before.piece_at(mv.from_square)
    if not p or VAL[p.piece_type] < 3:
        return False
    cap = b_before.piece_at(mv.to_square); capv = VAL[cap.piece_type] if cap else 0
    b = b_before.copy(); b.push(mv)
    att = b.attackers(not p.color, mv.to_square)
    if not att:
        return False
    minatt = min(VAL[b.piece_at(s).piece_type] or 100 for s in att)
    defended = bool(b.attackers(p.color, mv.to_square))
    if VAL[p.piece_type] - capv < 2:
        return False
    return (not defended) or minatt < VAL[p.piece_type]

# ---------- PGN headers ----------
def parse_tc(tc):
    """'600', '600+5', '180+2', '1/86400', '-' -> (base_seconds, increment, category)"""
    if not tc or tc in ("-", "?") or "/" in tc:
        return None, 0, "daily"
    m = re.match(r"(\d+)(?:\+(\d+))?", tc)
    if not m:
        return None, 0, "daily"
    base, inc = int(m[1]), int(m[2] or 0)
    est = base + 40 * inc
    cat = "bullet" if est < 180 else "blitz" if est < 600 else "rapid" if est < 1800 else "classical"
    return base, inc, cat

def tc_label(base, inc):
    if base is None:
        return "daily"
    mins = base / 60
    s = f"{mins:g}-minute" if inc == 0 else f"{mins:g}+{inc}"
    return s

def opening_name(h):
    if h.get("Opening") and h["Opening"] != "?":
        return h["Opening"]
    url = h.get("ECOUrl", "")
    if "/openings/" in url:
        slug = url.split("/openings/")[-1]
        return slug.replace("-", " ")
    return h.get("ECO", "Unknown")

def opening_family(name):
    if ":" in name:
        name = name.split(":")[0]
    out = []
    for w in re.split(r"[\s]+", name.strip()):
        if re.match(r"^\d", w) or w.startswith("..."):
            break
        out.append(w)
        if w in ("Opening", "Defense", "Defence", "Game", "Gambit", "Attack", "System"):
            break
    n = " ".join(out) or name
    for a, b in [("Kings ", "King's "), ("Queens ", "Queen's "), ("Alekhines", "Alekhine's"), ("Van t ", "Van't "),
                 ("Caro Kann", "Caro-Kann"), ("Reti", "Réti")]:
        n = n.replace(a, b)
    return n

def end_kind(h, final_board, result):
    t = (h.get("Termination") or "").lower()
    if result == "D":
        return "draw"
    if final_board.is_checkmate():
        return "checkmate"
    if "abandon" in t:
        return "abandoned"
    if "time" in t:
        return "time"
    return "resignation"

def read_games(pgn_path, user):
    """Read a PGN and return a list of game dicts (standard chess only) from `user`'s point of view."""
    user_l = user.lower(); games = []
    with open(pgn_path, encoding="utf-8", errors="replace") as f:
        while True:
            g = chess.pgn.read_game(f)
            if g is None:
                break
            h = g.headers
            if h.get("Variant", "Standard").lower() not in ("standard", "") or h.get("SetUp") == "1" or "FEN" in h:
                continue
            w, b = h.get("White", "").lower(), h.get("Black", "").lower()
            if user_l not in (w, b):
                continue
            white = (w == user_l)
            moves, clocks = [], []
            node = g; board = g.board()
            for node in g.mainline():
                moves.append(node.move.uci())
                c = node.clock(); clocks.append(round(c, 1) if c is not None else None)
                board.push(node.move)
            res = h.get("Result", "*")
            if res == "*":
                continue
            r = "D" if res == "1/2-1/2" else ("W" if (res == "1-0") == white else "L")
            base, inc, cat = parse_tc(h.get("TimeControl"))
            date = (h.get("UTCDate") or h.get("Date") or "0000.00.00").replace("-", ".")
            tm = h.get("UTCTime") or h.get("StartTime") or "00:00:00"
            def elo(k):
                try: return int(h.get(k, ""))
                except ValueError: return None
            site = "lichess" if "lichess" in h.get("Site", "").lower() else "chess.com" if "chess.com" in h.get("Site", "").lower() else "other"
            link = h.get("Link") or (h.get("Site") if h.get("Site", "").startswith("http") else "")
            games.append(dict(me=h.get("White" if white else "Black"), date=date, time=tm, white=white, tc=h.get("TimeControl", "-"), base=base, inc=inc, cat=cat,
                              me_elo=elo("WhiteElo" if white else "BlackElo"), opp_elo=elo("BlackElo" if white else "WhiteElo"),
                              opp=h.get("Black" if white else "White", "?"), result=r, end=end_kind(h, board, r),
                              opening=opening_name(h), family=opening_family(opening_name(h)), plies=len(moves),
                              link=link, site=site, moves=moves, clk=clocks))
    games.sort(key=lambda g: (g["date"], g["time"]))
    return games

def gdt(g):
    try:
        return datetime.datetime.strptime(g["date"] + " " + g["time"], "%Y.%m.%d %H:%M:%S")
    except ValueError:
        return datetime.datetime(1970, 1, 1)

def fmtdate(d):
    try:
        t = datetime.datetime.strptime(d, "%Y.%m.%d"); return f"{t.day} {t.strftime('%b %Y')}"
    except ValueError:
        return d

def load(path):
    with open(path) as f:
        return json.load(f)

def dump(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))

def game_id(g):
    return g["link"] or f"{g['date']} {g['time']} {g['opp']}"

def load_evals(out, meta=None):
    """Engine results keyed by the game's index in meta['games'] (matched by stable game id)."""
    if meta is None:
        meta = load(os.path.join(out, "meta.json"))
    idx = {game_id(g): k for k, g in enumerate(meta["games"])}
    E = {}
    p = os.path.join(out, "evals.jsonl")
    if os.path.exists(p):
        for line in open(p):
            try:
                d = json.loads(line)
            except Exception:
                continue
            k = idx.get(d.get("gid"))
            if k is not None and len(d["ev"]) == len(meta["games"][k]["moves"]) + 1:
                E[k] = d
    return E
