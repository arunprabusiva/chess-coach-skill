#!/usr/bin/env python3
"""Step 3: build practice puzzles from positions in the player's own games -> work/puzzles.json

Five themes (recent games first, one puzzle per game per theme):
  safety   middlegame blunders: find a move that keeps everything safe
  punish   opponent just blundered and the player missed it
  mate     a forced mate the player missed
  opening  blunders in the first 10 moves
  endgame  winning endgames the player let slip
Every legal move in each puzzle is evaluated (MultiPV) so any move gets honest feedback,
and a puzzle is kept only if few moves solve it.

Usage: python puzzles.py --out work/ [--per-theme 14] [--depth 12] [--engine PATH]
"""
import argparse, os, sys
import chess, chess.engine
from lib import *
from rows import build_rows
from motifs import motifs_of_line, primary

TASK = {"mate": "Find the checkmate.", "punish": "Your opponent just made a mistake. Punish it!",
        "safety": "Blunder check: what is your opponent threatening? Find a safe move.",
        "opening": "Opening alarm: something is about to go wrong. Find the safe move.",
        "endgame": "Endgame. Find the winning move."}


RULE = {"mate": "mate", "punish": "win", "endgame": "win", "safety": "safe", "opening": "safe"}

def all_moves(eng, b, depth):
    infos = eng.analyse(b, chess.engine.Limit(depth=depth), multipv=b.legal_moves.count())
    return {inf["pv"][0].uci(): (score_cp(inf["score"].relative), inf["pv"]) for inf in infos if "pv" in inf}

def make_puzzle(eng, G, r, rule, depth, th, task):
    """Build one puzzle from a player move record, or None if it isn't a clean puzzle.
    rule: 'mate' (find mate), 'win' (convert a winning chance), 'safe' (find a move that holds)."""
    g = G[r["gi"]]; b = chess.Board(r["fen"]); me = b.turn
    A = all_moves(eng, b, depth)
    if not A: return None
    ranked = sorted(A.items(), key=lambda kv: -kv[1][0])
    best_u, (best_cp, best_pv) = ranked[0]; bwp = wp(best_cp); n = len(ranked)
    if rule == "mate":
        if best_cp < 9990: return None
        okm = [u for u, (c, _) in ranked if c >= 9990]
    elif rule == "win":
        if bwp < 75: return None
        okm = [u for u, (c, _) in ranked if wp(c) >= max(bwp - 6, 72)]
    else:
        if not (25 <= bwp <= 88): return None
        okm = [u for u, (c, _) in ranked if wp(c) >= bwp - 8]
    if r["mv"] in okm: return None
    if rule in ("mate", "win") and len(okm) > 2: return None
    if rule == "safe" and len(okm) > max(3, n * 0.15): return None
    o = line_outcome(b, best_pv, me, 12)
    if o["mate"]:
        why = "It's checkmate right away!" if o["plies"] == 1 else f"It forces checkmate in {(o['plies'] + 1) // 2} moves."
    else:
        gw = gain_words(o["gain"])
        if rule == "safe":
            why = "It keeps your position safe" + (f" and even {gw}." if gw and o["gain"] >= 3 else ".") + f" Engine: {fmt_cp(best_cp)}."
        else:
            why = (gw[0].upper() + gw[1:] + "." if gw and o["gain"] >= 3 else "It wins material or keeps a winning position.") + f" Engine: {fmt_cp(best_cp)}."
    gm = chess.Move.from_uci(r["mv"]); gsan = b.san(gm); gcp = A.get(r["mv"], (None, None))[0]
    b2 = b.copy(); b2.push(gm)
    rpv = eng.analyse(b2, chess.engine.Limit(depth=depth)).get("pv", [])
    o2 = line_outcome(b2, rpv, me, 8); evt = f" ({fmt_cp(gcp)})" if gcp is not None else ""
    mated = o2["matedme"] or (gcp is not None and gcp <= -9000)
    if rule in ("mate", "win") and not mated:
        played = f"In the game you played {gsan} instead{evt}, and the chance was gone."
    else:
        cons = "which allowed checkmate" if mated else (f"and after {b2.san(rpv[0])} you {loss_words(o2['gain'])}" if o2["gain"] <= -3 and rpv else "and the position turned against you")
        played = f"In the game you played {gsan}, {cons}{evt}."
    # tactic tags: what the solution uses (win/mate) or what the game move allowed (safe)
    tags = motifs_of_line(b, best_pv, 5) if rule in ("mate", "win") else motifs_of_line(b2, rpv, 3)
    fm = chess.Move.from_uci(best_u)
    return dict(
        id=f"{th}-{r['gi']}-{r['ply']}", th=th, fen=r["fen"], me="w" if me else "b",
        last=g["moves"][r["ply"] - 1] if r["ply"] > 0 else None,
        legal={u: [b.san(chess.Move.from_uci(u)), c] for u, (c, _) in ranked}, ok=okm, sol=[best_u],
        line=san_line(b, best_pv, 6), tags=sorted(tags), tag=primary(tags),
        cont=[m.uci() for m in best_pv[1:4]] if rule in ("mate", "win") else [m.uci() for m in best_pv[1:2]],
        task=task, why=why, hint=f"Look at your {NAME[b.piece_at(fm.from_square).piece_type]} on {chess.square_name(fm.from_square)}.",
        g=dict(opp=g["opp"], date=fmtdate(g["date"]), no=b.fullmove_number, link=g["link"], played=played, ply=r["ply"], gi=r["gi"]))

def main(out, per, depth, engine):
    meta = load(os.path.join(out, "meta.json")); E = load_evals(out, meta); G = meta["games"]
    rows, _ = build_rows(meta, E)
    eng = chess.engine.SimpleEngine.popen_uci(find_engine(engine))
    eng.configure({"Threads": max(1, os.cpu_count() or 1), "Hash": 128})

    def cands(theme):
        out_ = []
        for r in rows:
            g = G[r["gi"]]; ev = E[r["gi"]]["ev"]; sgn = 1 if g["white"] else -1
            mycp, aftercp = ev[r["ply"]] * sgn, ev[r["ply"] + 1] * sgn
            gift = r["before"] - r["prev"]
            ok = {"mate": mycp >= 9994 and aftercp < 9000,
                  "punish": gift >= 20 and r["drop"] >= 15 and r["before"] >= 70 and mycp < 9000 and r["ph"] != "end",
                  "safety": r["drop"] >= 25 and 30 <= r["before"] <= 80 and r["ph"] == "mid",
                  "opening": r["ply"] < 20 and r["drop"] >= 25 and 30 <= r["before"] <= 85,
                  "endgame": r["ph"] == "end" and r["drop"] >= 15 and r["before"] >= 60 and mycp < 9000}[theme]
            if ok: out_.append(r)
        out_.sort(key=lambda r: gdt(G[r["gi"]]), reverse=True)
        seen, res = set(), []
        for r in out_:
            if r["gi"] not in seen: seen.add(r["gi"]); res.append(r)
        return res

    puzzles, used = [], set()
    for th in ["safety", "punish", "mate", "opening", "endgame"]:
        got = 0
        for r in cands(th)[: per * 6]:
            if got >= per: break
            if (r["gi"], r["ply"]) in used: continue
            pz = make_puzzle(eng, G, r, RULE[th], depth, th, TASK[th])
            if pz is None: continue
            puzzles.append(pz); used.add((r["gi"], r["ply"])); got += 1
        print(f"{th}: {got} puzzles", file=sys.stderr, flush=True)
    eng.quit()
    dump(puzzles, os.path.join(out, "puzzles.json"))
    return puzzles

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="work"); ap.add_argument("--per-theme", type=int, default=20)
    ap.add_argument("--depth", type=int, default=12); ap.add_argument("--engine")
    a = ap.parse_args()
    print(len(main(a.out, a.per_theme, a.depth, a.engine)), "puzzles saved")
