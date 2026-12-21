#!/usr/bin/env python3
"""Step 4: pick the player's best games, annotate them with praise, and find proud moments.
-> work/best.json, work/moments.json

Best games = wins with many moves played in balanced positions and few mistakes (not just
games where the opponent hung their queen early). Each of the player's moves gets a deeper
2-line check: "great" (only good move), "brill" (a sound sacrifice), "punish" (instantly
exploited an opponent blunder), "mate", or an honest mistake/blunder note with the better move.

Usage: python review.py --out work/ [--games 7] [--moments 9] [--depth 14] [--engine PATH]
"""
import argparse, collections, os, random, statistics as st, sys
import chess, chess.engine
from lib import *
from rows import build_rows

GREAT = ["The only good move in the position, and you found it. Anything else lets the advantage slip.",
         "Precise! The engine's top choice by a long way, and every other move was clearly worse.",
         "This is the kind of move that wins games: the one move that holds everything together.",
         "Excellent calculation. Only this move keeps your edge."]
BRILL = ["You offered your {p}, and it works! The engine confirms it was the only way to keep your advantage. Beautiful.",
         "A real sacrifice: your {p} can be taken, but taking it fails. Brave and correct. Lovely!"]
PUN = ["They slipped with {o}, and you pounced at once. {g}", "No mercy! {o} was a mistake and you punished it straight away. {g}"]
MOM = ["Your {p} could be taken here, but taking it loses. It was the only winning idea, and you saw it.",
       "A bold one: you offered your {p}, and the engine agrees nothing else kept you on top.",
       "{san} looks risky, since the {p} can be captured. But it was the one move that worked. Beautiful calculation."]

def main(out, ngames, nmom, depth, engine):
    meta = load(os.path.join(out, "meta.json")); E = load_evals(out, meta); G = meta["games"]
    rows, GS = build_rows(meta, E)
    eng = chess.engine.SimpleEngine.popen_uci(find_engine(engine)); eng.configure({"Threads": max(1, os.cpu_count() or 1), "Hash": 128})
    rnd = random.Random(7)
    top2 = lambda b: [(i["pv"][0], score_cp(i["score"].relative), i["pv"]) for i in eng.analyse(b, chess.engine.Limit(depth=depth), multipv=2) if "pv" in i]

    def review_game(gi):
        g = G[gi]; e = E[gi]; mw = g["white"]; me = chess.WHITE if mw else chess.BLACK
        b = chess.Board(); fens = [b.fen()]; sans = []; notes = {}; ev = [round(wp(x), 1) for x in e["ev"]]
        cnt = collections.Counter()
        for ply, u in enumerate(g["moves"]):
            mv = chess.Move.from_uci(u); san = b.san(mv)
            if b.turn == me:
                cnt["moves"] += 1
                pov = lambda x: wp(x) if mw else 100 - wp(x)
                before, after = pov(e["ev"][ply]), pov(e["ev"][ply + 1]); prev = pov(e["ev"][ply - 1]) if ply else 50
                drop, gift = before - after, before - prev
                b2 = b.copy(); b2.push(mv)
                best_san = lambda: b.san(chess.Move.from_uci(e["best"][ply]))
                if b2.is_checkmate():
                    notes[ply] = dict(tag="mate", text="A clean finish to a well-played game.")
                elif drop >= 20:
                    notes[ply] = dict(tag="blunder", alt=e["best"][ply], text=f"This one hurt. Better was {best_san()} (green arrow)."); cnt["blunders"] += 1
                elif drop >= 10:
                    notes[ply] = dict(tag="mistake", alt=e["best"][ply], text=f"A small slip. {best_san()} (green arrow) was stronger."); cnt["mistakes"] += 1
                elif gift >= 20 and drop < 3 and ply > 0 and before < 99.5:
                    t = top2(b); pv1 = t[0][2] if t and t[0][0] == mv else [mv]
                    o = line_outcome(b, pv1, me, 10); gw = gain_words(o["gain"])
                    osan = chess.Board(fens[ply - 1]).san(chess.Move.from_uci(g["moves"][ply - 1]))
                    gt = "It leads to mate." if o["mate"] else (f"This {gw}." if gw else "")
                    notes[ply] = dict(tag="punish", text=rnd.choice(PUN).format(o=osan, g=gt).strip()); cnt["punish"] += 1
                elif before < 93 and b.legal_moves.count() > 1:
                    t = top2(b)
                    if len(t) >= 2 and t[0][0] == mv and wp(t[0][1]) - wp(t[1][1]) >= 15 and before > 8:
                        if is_hanging_sac(b, mv):
                            notes[ply] = dict(tag="brill", text=rnd.choice(BRILL).format(p=NAME[b.piece_at(mv.from_square).piece_type])); cnt["brill"] += 1
                        else:
                            notes[ply] = dict(tag="great", text=rnd.choice(GREAT)); cnt["great"] += 1
            sans.append(san); b.push(mv); fens.append(b.fen())
        return dict(fens=fens, sans=sans, ucis=g["moves"], notes={str(k): v for k, v in notes.items()}, ev=ev), cnt

    def summary(gi, c):
        g = G[gi]; gs = GS[gi]
        s = [f"You played {c['moves']} moves at {gs['acc']:.0f}% accuracy"]
        if not c["blunders"] and not c["mistakes"]: s[0] += " without a single mistake."
        elif not c["blunders"]: s[0] += f", with only {c['mistakes']} small slip{'s' if c['mistakes'] > 1 else ''} and no blunders."
        else: s[0] += "."
        hl = []
        if c["brill"]: hl.append(f"{c['brill']} brilliant sacrifice{'s' if c['brill'] > 1 else ''}")
        if c["great"]: hl.append(f"{c['great']} only-move find{'s' if c['great'] > 1 else ''}")
        if c["punish"]: hl.append(f"{c['punish']} instant punishment{'s' if c['punish'] > 1 else ''} of your opponent's errors")
        if hl: s.append("Highlights: " + ", ".join(hl) + ".")
        if gs["minwp"] <= 20:
            s.append(("At one point your winning chances were below 1%" if gs["minwp"] < 1 else f"At one point your winning chances were down to {gs['minwp']:.0f}%") + ", and you fought all the way back. That is real fighting spirit.")
        s.append({"checkmate": "And you finished it with checkmate.", "resignation": "Your opponent had seen enough and resigned.",
                  "time": "They ran out of time in a lost position."}.get(g["end"], ""))
        return " ".join(x for x in s if x)

    # ---- pick best games: strong play while the game was still balanced ----
    bal = collections.defaultdict(list)
    for r in rows:
        if 20 <= r["before"] <= 80: bal[r["gi"]].append(acc(r["drop"]))
    wins = [i for i, s in GS.items() if G[i]["result"] == "W" and G[i]["plies"] >= 36 and s["acc"] is not None
            and G[i]["end"] != "abandoned" and len(bal[i]) >= 10]
    sc = lambda i: st.mean(bal[i]) + 0.25 * GS[i]["acc"] - 6 * GS[i]["bl"] - 2 * GS[i]["mi"] + 0.15 * len(bal[i])
    byacc = sorted(wins, key=lambda i: -sc(i)); picks = []
    def add(i, title):
        if i is not None and i not in [p[0] for p in picks]: picks.append((i, title))
    nxt = lambda l: next((i for i in l if i not in [p[0] for p in picks]), None)
    if byacc:
        first = nxt([i for i in byacc if G[i]["plies"] >= 60])
        add(byacc[0] if first is None else first, "Your most accurate long game")
        add(nxt(sorted([i for i in wins if GS[i]["minwp"] <= 15 and GS[i]["acc"] >= 70], key=lambda i: GS[i]["minwp"] - 0.3 * GS[i]["acc"])), "The great comeback")
        add(nxt([i for i in byacc if G[i]["end"] == "checkmate" and G[i]["plies"] >= 40]), "A mating attack")
        last = gdt(G[-1]); recent = [i for i in byacc if (last - gdt(G[i])).days <= 45]
        add(nxt(recent), "A recent gem")
        add(nxt([i for i in byacc if G[i]["plies"] >= 70]), "A long game, won cleanly")
        for i in byacc:
            if len(picks) >= ngames: break
            add(i, None)
    best = []
    for gi, title in picks[:ngames]:
        rv, c = review_game(gi); g = G[gi]
        if title is None:
            title = f"{c['moves']} moves, zero mistakes" if not c["blunders"] and not c["mistakes"] else "Another strong win"
        end = {"checkmate": "won by checkmate", "resignation": "won by resignation", "time": "won on time"}.get(g["end"], "won")
        best.append(dict(title=title, date=fmtdate(g["date"]), opp=g["opp"], oppElo=g["opp_elo"] or "?", me="w" if g["white"] else "b",
                         res=end, acc=round(GS[gi]["acc"]), link=g["link"], open=g["family"], sum=summary(gi, c), no0=1, first="w", **rv))
        print(f"best: {title} ({g['date']} vs {g['opp']})", file=sys.stderr, flush=True)
    dump(best, os.path.join(out, "best.json"))

    # ---- proud moments: sound sacrifices / only moves across all games ----
    last = gdt(G[-1]); cand = []
    for r in rows:
        if r["mv"] != r["best"] or not (20 <= r["before"] <= 88): continue
        b = chess.Board(r["fen"]); mv = chess.Move.from_uci(r["mv"]); sac = is_hanging_sac(b, mv)
        if sac or r["after"] - r["prev"] >= 25: cand.append((sac, r))
    cand.sort(key=lambda x: (not x[0], (last - gdt(G[x[1]["gi"]])).days))
    moms, seen = [], set()
    for sac, r in cand[:300]:
        if len(moms) >= nmom: break
        if r["gi"] in seen: continue
        b = chess.Board(r["fen"]); mv = chess.Move.from_uci(r["mv"]); t = top2(b)
        if len(t) < 2 or t[0][0] != mv or wp(t[0][1]) - wp(t[1][1]) < (12 if sac else 25): continue
        o = line_outcome(b, t[0][2], b.turn, 12); gw = gain_words(o["gain"]); p = NAME[b.piece_at(mv.from_square).piece_type]
        san = b.san(mv)
        tail = " It leads to mate." if o["mate"] else (f" In the end it {gw}." if gw else "")
        text = (MOM[len(moms) % 3].format(p=p, san=san) if sac else "The only move that kept you on top.") + tail
        g = G[r["gi"]]
        moms.append(dict(fen=r["fen"], mv=r["mv"], san=san, me="w" if b.turn else "b", tag="brill" if sac else "great",
                         text=text, opp=g["opp"], date=fmtdate(g["date"]), link=g["link"]))
        seen.add(r["gi"])
    print(f"moments: {len(moms)}", file=sys.stderr)
    dump(moms, os.path.join(out, "moments.json"))
    eng.quit()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="work"); ap.add_argument("--games", type=int, default=7)
    ap.add_argument("--moments", type=int, default=9); ap.add_argument("--depth", type=int, default=14); ap.add_argument("--engine")
    a = ap.parse_args(); main(a.out, a.games, a.moments, a.depth, a.engine)
