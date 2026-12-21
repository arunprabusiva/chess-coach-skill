#!/usr/bin/env python3
"""Step 1: parse the PGN and run Stockfish over every position of the chosen games.

Writes into --out:
  meta.json     all of the player's games (headers, moves, clocks) + settings
  evals.jsonl   one line per analysed game: engine eval (White's view, cp) before every ply and best move
  progress.txt  "done/total" while running

Resumable: rerun the same command and finished games are skipped.

Usage:
  python analyze.py --pgn games.pgn --user NAME --out work/ [--category rapid] [--max-games 800]
                    [--nodes 10000] [--workers N] [--tz 5.5] [--engine PATH]
"""
import argparse, collections, json, os, sys, time, multiprocessing as mp
import chess, chess.engine
from lib import read_games, find_engine, score_cp, dump, game_id

_eng = None
def _init(engine_path):
    global _eng
    _eng = chess.engine.SimpleEngine.popen_uci(engine_path)
    _eng.configure({"Threads": 1, "Hash": 32})

def _work(args):
    i, gid, moves, nodes = args
    b = chess.Board(); ev = []; best = []
    lim = chess.engine.Limit(nodes=nodes)
    for u in moves:
        info = _eng.analyse(b, lim)
        ev.append(score_cp(info["score"].white()))
        pv = info.get("pv", [])
        best.append(pv[0].uci() if pv else None)
        b.push(chess.Move.from_uci(u))
    if b.is_checkmate():
        ev.append(-10000 if b.turn == chess.WHITE else 10000)
    elif b.is_game_over():
        ev.append(0)
    else:
        ev.append(score_cp(_eng.analyse(b, lim)["score"].white()))
    return dict(i=i, gid=gid, ev=ev, best=best)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pgn", required=True); ap.add_argument("--user", required=True)
    ap.add_argument("--out", default="work")
    ap.add_argument("--category", help="bullet/blitz/rapid/classical; default: the one played most")
    ap.add_argument("--max-games", type=int, default=0, help="analyse only the most recent N games of that category")
    ap.add_argument("--nodes", type=int, default=10000, help="engine nodes per position (10000 is fine below ~2000 Elo)")
    ap.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 1))
    ap.add_argument("--tz", type=float, default=None, help="player's UTC offset in hours (e.g. 5.5), for time-of-day stats")
    ap.add_argument("--engine")
    ap.add_argument("--estimate", action="store_true", help="only print how long the analysis would take")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    games = read_games(a.pgn, a.user)
    if not games:
        sys.exit(f"No standard games for '{a.user}' in {a.pgn}. Check the username spelling.")
    cats = collections.Counter(g["cat"] for g in games if g["cat"] != "daily")
    cat = a.category or (cats.most_common(1)[0][0] if cats else "daily")
    pool_idx = [k for k, g in enumerate(games) if g["cat"] == cat and g["plies"] >= 2]
    if a.max_games:
        pool_idx = pool_idx[-a.max_games:]
    pool_set = set(pool_idx)
    for k, g in enumerate(games):
        g["analyse"] = k in pool_set
    bases = collections.Counter((g["base"], g["inc"]) for g in games if g["cat"] == cat)
    (base, inc), _ = bases.most_common(1)[0]
    meta = dict(user=games[-1]["me"] or a.user, category=cat, base=base, inc=inc, tz=a.tz or 0.0, tz_given=a.tz is not None, nodes=a.nodes,
                counts=dict(cats), n_games=len(games), games=games)
    dump(meta, os.path.join(a.out, "meta.json"))

    plies = sum(games[k]["plies"] for k in pool_idx)
    est_min = plies * 0.018 * (a.nodes / 10000) / a.workers / 60
    print(f"{len(games)} games for {a.user}; analysing {len(pool_idx)} {cat} games ({plies:,} positions) "
          f"with {a.workers} workers: roughly {est_min:.0f} minutes (varies with CPU).", flush=True)
    if a.estimate:
        sys.exit(0)

    outp = os.path.join(a.out, "evals.jsonl"); done = set()
    if os.path.exists(outp):
        for line in open(outp):
            try: done.add(json.loads(line)["gid"])
            except Exception: pass
    todo = [(k, game_id(games[k]), games[k]["moves"], a.nodes) for k in pool_idx if game_id(games[k]) not in done]
    total = len(pool_idx); n = total - len(todo); start_n = n; t0 = time.time()
    prog = os.path.join(a.out, "progress.txt")
    with open(outp, "a") as fo, mp.Pool(a.workers, initializer=_init, initargs=(find_engine(a.engine),)) as pool:
        for res in pool.imap_unordered(_work, todo, chunksize=1):
            fo.write(json.dumps(res) + "\n"); fo.flush(); n += 1
            if n % 10 == 0 or n == total:
                el = time.time() - t0; rate = (n - start_n) / el if el else 0
                eta = (total - n) / rate / 60 if rate else 0
                open(prog, "w").write(f"{n}/{total} games, about {eta:.0f} min left\n")
    open(prog, "w").write(f"{total}/{total} games, done\n")
    print("analysis complete", flush=True)
