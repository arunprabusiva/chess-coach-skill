#!/usr/bin/env python3
"""Pick the most instructive moments for "Lessons from your games" -> work/lessons.json

One example for each tactic the player most often walks into, and for each they most often
miss, taken from recent games in positions that were still playable. Every lesson carries
engine facts (the move played, the refutation line, the better move and its line, evals) and a
plain default text. Claude then rewrites each lesson's text in narrative.json, using only these
facts (see SKILL.md, step 5).

Usage: python lessons.py --out work [--allowed 3] [--missed 2] [--depth 16]
"""
import argparse, collections, os, sys
import chess, chess.engine
from lib import *
from rows import build_rows
from motifs import motifs_of_move, motifs_of_line, LABEL, SINGULAR, primary

def main(a):
    meta = load(os.path.join(a.out, "meta.json")); E = load_evals(a.out, meta); G = meta["games"]
    S = load(os.path.join(a.out, "stats.json"))
    rows, _ = build_rows(meta, E)
    eng = chess.engine.SimpleEngine.popen_uci(find_engine(a.engine)); eng.configure({"Threads": max(1, os.cpu_count() or 1), "Hash": 128})
    allowed = [k for k in S["blindspots"]["allowed"] if k != "promotion"][: a.allowed]
    missed = [k for k in S["blindspots"]["missed"] if k != "promotion"][: a.missed]
    recent = sorted(rows, key=lambda r: gdt(G[r["gi"]]), reverse=True)
    lessons, used = [], set()

    def facts(r, kind, motif):
        g = G[r["gi"]]; b = chess.Board(r["fen"]); me = b.turn
        best = eng.analyse(b, chess.engine.Limit(depth=a.depth))
        bpv = best.get("pv", []); bcp = score_cp(best["score"].relative)
        pm = chess.Move.from_uci(r["mv"]); b2 = b.copy(); b2.push(pm)
        ref = eng.analyse(b2, chess.engine.Limit(depth=a.depth)); rpv = ref.get("pv", []); rcp = -score_cp(ref["score"].relative)
        if not bpv or not rpv: return None
        o_ref = line_outcome(b2, rpv, me, 8); o_best = line_outcome(b, bpv, me, 10)
        res = "you get mated" if o_ref["matedme"] or rcp <= -9000 else (f"you {loss_words(o_ref['gain'])}" if loss_words(o_ref["gain"]) else "your position falls apart")
        gain = "it forces mate" if o_best["mate"] else (f"it {gain_words(o_best['gain'])}" if gain_words(o_best["gain"]) else "it keeps you on top")
        cnt = S["blindspots"][kind].get(motif, 0)
        lid = f"{kind}-{motif}"
        played_san = b.san(pm); best_san = b.san(bpv[0])
        if kind == "allowed":
            title = f"{LABEL[motif]}: walked into {cnt} times"
            text = (f"You played {played_san}, which allowed {SINGULAR[motif]}. After {san_line(b2, rpv, 4)}, {res}. "
                    f"{best_san} was the move ({fmt_cp(bcp)}).")
        else:
            title = f"{LABEL[motif]}: missed {cnt} times"
            text = (f"Your opponent's last move left {SINGULAR[motif]} on the board. {san_line(b, bpv, 4)}: {gain}. "
                    f"In the game you played {played_san} ({fmt_cp(rcp)}).")
        return dict(id=lid, kind=kind, motif=motif, label=LABEL[motif], count=cnt, title=title, text=text,
                    fen=r["fen"], me="w" if me else "b", last=g["moves"][r["ply"] - 1] if r["ply"] else None,
                    played=r["mv"], played_san=played_san, best=bpv[0].uci(), best_san=best_san, best_line=san_line(b, bpv, 6),
                    eval_best=fmt_cp(bcp), eval_played=fmt_cp(rcp), fen_after=b2.fen(), reply=rpv[0].uci(),
                    reply_line=san_line(b2, rpv, 6), outcome=res, gain=gain,
                    g=dict(opp=g["opp"], date=fmtdate(g["date"]), no=b.fullmove_number, link=g["link"]))

    for kind, motifs in (("allowed", allowed), ("missed", missed)):
        for motif in motifs:
            for r in recent:
                if r["gi"] in used: continue
                if kind == "allowed":
                    if not (r["drop"] >= 25 and 35 <= r["before"] <= 85 and r["reply"]): continue
                    b = chess.Board(r["fen"]); b.push(chess.Move.from_uci(r["mv"])); mv = chess.Move.from_uci(r["reply"])
                    tags = motifs_of_move(b, mv) if mv in b.legal_moves else set()
                    sgn = 1 if G[r["gi"]]["white"] else -1
                    if E[r["gi"]]["ev"][r["ply"] + 1] * sgn <= -9000: tags.add("mate")
                else:
                    if not (r["before"] - r["prev"] >= 20 and r["before"] >= 70 and r["drop"] >= 15 and r["best"]): continue
                    b = chess.Board(r["fen"]); mv = chess.Move.from_uci(r["best"])
                    tags = motifs_of_move(b, mv) if mv in b.legal_moves else set()
                # a clean example: the motif is present, and (unless it IS the lesson) no plain loose-piece grab muddies it
                if motif not in tags or (motif != "free" and "free" in tags): continue
                f = facts(r, kind, motif)
                if f:
                    lessons.append(f); used.add(r["gi"]); print(f"lesson: {f['title']} ({f['g']['date']})", file=sys.stderr, flush=True); break
    eng.quit()
    dump(lessons, os.path.join(a.out, "lessons.json"))
    print(f"{len(lessons)} lessons saved to lessons.json")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="work"); ap.add_argument("--allowed", type=int, default=3)
    ap.add_argument("--missed", type=int, default=2); ap.add_argument("--depth", type=int, default=16); ap.add_argument("--engine")
    main(ap.parse_args())
