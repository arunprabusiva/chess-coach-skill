"""Turn engine evals into one record per move the player made (shared by the later steps)."""
import statistics as st
import chess
from lib import wp, acc, phase, BLUNDER, MISTAKE

def build_rows(meta, E):
    G = meta["games"]; rows = []; gstats = {}
    for i, g in enumerate(G):
        if i not in E or not g.get("analyse", True):
            continue
        d = E[i]; mw = g["white"]; ev = d["ev"]; b = chess.Board()
        gs = dict(accs=[], bl=0, mi=0, maxwp=50.0, minwp=50.0, first_bl=None)
        for ply, mv in enumerate(g["moves"]):
            mine = (b.turn == chess.WHITE) == mw
            if mine:
                before = wp(ev[ply]) if mw else 100 - wp(ev[ply])
                after = wp(ev[ply + 1]) if mw else 100 - wp(ev[ply + 1])
                prev = ((wp(ev[ply - 1]) if mw else 100 - wp(ev[ply - 1])) if ply > 0 else 50.0)
                drop = max(0.0, before - after)
                clk = g["clk"][ply] if ply < len(g["clk"]) else None
                pclk = g["clk"][ply - 2] if ply >= 2 and ply - 2 < len(g["clk"]) else None
                rows.append(dict(gi=i, ply=ply, ph=phase(b, ply), drop=drop, before=before, after=after, prev=prev,
                                 clk=clk, think=(pclk - clk) if (clk is not None and pclk is not None) else None,
                                 best=d["best"][ply], mv=mv, fen=b.fen(),
                                 reply=d["best"][ply + 1] if ply + 1 < len(d["best"]) else None))
                gs["accs"].append(acc(drop))
                if drop >= BLUNDER:
                    gs["bl"] += 1
                    if gs["first_bl"] is None:
                        gs["first_bl"] = ply
                elif drop >= MISTAKE:
                    gs["mi"] += 1
                gs["maxwp"] = max(gs["maxwp"], after); gs["minwp"] = min(gs["minwp"], after)
            b.push(chess.Move.from_uci(mv))
        gs["acc"] = round(st.mean(gs["accs"]), 1) if gs["accs"] else None
        del gs["accs"]
        gstats[i] = gs
    return rows, gstats
