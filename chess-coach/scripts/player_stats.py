#!/usr/bin/env python3
"""Step 2: compute the player's profile (strength/weakness statistics) -> work/stats.json

Usage: python player_stats.py --out work/
"""
import argparse, collections, datetime, os, statistics as st
import chess
from lib import load, dump, load_evals, gdt, acc, BLUNDER
from rows import build_rows

def main(out):
    meta = load(os.path.join(out, "meta.json")); E = load_evals(out, meta)
    G = meta["games"]; cat = meta["category"]; base = meta["base"] or 600
    rows, GS = build_rows(meta, E)
    an = [i for i in GS if GS[i]["acc"] is not None]
    if not an:
        raise SystemExit("No analysed games yet: run analyze.py first.")
    catg = [i for i, g in enumerate(G) if g["cat"] == cat]

    def score(l):
        l = list(l); return 100 * (sum(G[i]["result"] == "W" for i in l) + 0.5 * sum(G[i]["result"] == "D" for i in l)) / max(1, len(l))
    def rec(l):
        return dict(W=sum(G[i]["result"] == "W" for i in l), D=sum(G[i]["result"] == "D" for i in l), L=sum(G[i]["result"] == "L" for i in l))
    S = dict(user=meta["user"], category=cat, base=base, inc=meta["inc"], n_all=len(G), n_cat=len(catg), n_an=len(an),
             n_moves=len(rows), first=G[0]["date"], last=G[-1]["date"], an_first=G[min(an)]["date"], sites=sorted({g["site"] for g in G}))

    # rating
    rated = [i for i in catg if G[i]["me_elo"]]
    el = [G[i]["me_elo"] for i in rated]
    if el:
        skip = min(20, len(el) // 20)   # ignore early provisional ratings for peak/low
        rng = range(skip, len(el)) if len(el) - skip >= 2 else range(len(el))
        pk = max(rng, key=lambda k: (el[k], k)); lo = min(rng, key=lambda k: el[k])
        S["rating"] = [[G[i]["date"].replace(".", "-"), G[i]["me_elo"]] for i in rated]
        S["now"] = el[-1]; S["peak"] = [el[pk], G[rated[pk]]["date"], pk]; S["low"] = [el[lo], G[rated[lo]]["date"], lo]
    S["rec"] = dict(all=rec(catg), white=rec([i for i in catg if G[i]["white"]]), black=rec([i for i in catg if not G[i]["white"]]))
    S["ends"] = {r: dict(collections.Counter(G[i]["end"] for i in catg if G[i]["result"] == r)) for r in "WL"}

    # phases
    ph = {}
    for p in ["open", "mid", "end"]:
        rr = [r for r in rows if r["ph"] == p]
        bal = [r for r in rr if 20 <= r["before"] <= 80]
        ph[p] = dict(n=len(rr), bl=100 * sum(r["drop"] >= BLUNDER for r in rr) / max(1, len(rr)),
                     acc=st.mean(acc(r["drop"]) for r in rr) if rr else 0,
                     bal_bl=100 * sum(r["drop"] >= BLUNDER for r in bal) / max(1, len(bal)), bal_n=len(bal))
    S["phases"] = ph
    S["bl_per_game"] = sum(r["drop"] >= BLUNDER for r in rows) / len(an)

    # clock (as a share of the starting time)
    cb = collections.defaultdict(list)
    for r in rows:
        if r["clk"] is None: continue
        f = r["clk"] / base
        k = "over 2/3" if f >= 2 / 3 else "1/3 to 2/3" if f >= 1 / 3 else "10% to 1/3" if f >= 0.1 else "under 10%"
        cb[k].append(r["drop"] >= BLUNDER)
    S["clock"] = {k: [len(v), 100 * sum(v) / len(v)] for k, v in cb.items() if v}
    lastclk = {}
    for r in rows:
        if r["clk"] is not None: lastclk[r["gi"]] = r["clk"]
    losses = [i for i in an if G[i]["result"] == "L" and i in lastclk]
    if losses:
        S["loss_time_left_med"] = st.median(lastclk[i] for i in losses)
        S["loss_much_time_left"] = 100 * sum(lastclk[i] >= base / 2 for i in losses) / len(losses)
    nl = sum(S["ends"]["L"].values()) or 1
    S["loss_on_time_pct"] = 100 * S["ends"]["L"].get("time", 0) / nl

    # opponents' blunders and whether they were punished
    gifts = [r for r in rows if r["before"] - r["prev"] >= 20 and r["before"] >= 60]
    S["gifts"] = [len(gifts), 100 * sum(r["drop"] >= 15 for r in gifts) / max(1, len(gifts)), len(gifts) / len(an)]
    win_pos = [i for i in an if GS[i]["maxwp"] >= 90]
    S["conv"] = [len(win_pos), 100 * sum(G[i]["result"] == "W" for i in win_pos) / max(1, len(win_pos))]
    lost_pos = [i for i in an if GS[i]["minwp"] <= 10]
    S["comeback"] = [len(lost_pos), sum(G[i]["result"] == "W" for i in lost_pos), sum(G[i]["result"] == "D" for i in lost_pos)]

    # blunder types: did the refutation simply capture something?
    bl = [r for r in rows if r["drop"] >= BLUNDER]; bt = collections.Counter()
    for r in bl:
        b = chess.Board(r["fen"]); b.push(chess.Move.from_uci(r["mv"]))
        rep = chess.Move.from_uci(r["reply"]) if r["reply"] else None
        if rep and rep in b.legal_moves and b.is_capture(rep): bt["hung"] += 1
        elif r["before"] - r["prev"] >= 15: bt["missed"] += 1
        else: bt["other"] += 1
    S["btypes"] = {k: 100 * v / max(1, len(bl)) for k, v in bt.items()}
    S["loss_after_bl"] = 100 * sum(1 for i in an if G[i]["result"] == "L" and GS[i]["bl"] > 0) / max(1, sum(G[i]["result"] == "L" for i in an))

    # tilt
    prev = None; aw, al, al2 = [], [], []; streak = 0
    for i in catg:
        g = G[i]
        if prev is not None and (gdt(g) - gdt(G[prev])).total_seconds() < 1800:
            pr = G[prev]["result"]
            if pr == "W": aw.append(i)
            elif pr == "L":
                al.append(i)
                if streak >= 2: al2.append(i)
        streak = streak + 1 if g["result"] == "L" else 0; prev = i
    S["tilt"] = dict(overall=score(catg), after_win=[len(aw), score(aw)], after_loss=[len(al), score(al)], after_2loss=[len(al2), score(al2)])

    # time of day in the player's timezone
    hb = collections.defaultdict(list); tz = datetime.timedelta(hours=meta.get("tz", 0))
    for i in catg:
        h = (gdt(G[i]) + tz).hour
        k = "morning" if 6 <= h < 12 else "afternoon" if 12 <= h < 18 else "evening" if 18 <= h < 22 else "night"
        hb[k].append(i)
    S["hours"] = {k: [len(v), score(v)] for k, v in hb.items()}
    S["tz_known"] = bool(meta.get("tz_given"))

    # openings by family
    op = {}
    for col, name in [(True, "white"), (False, "black")]:
        c = collections.defaultdict(list)
        for i in catg:
            if G[i]["white"] == col: c[G[i]["family"]].append(i)
        op[name] = sorted([[k, len(v), score(v)] for k, v in c.items() if len(v) >= max(8, len(catg) // 100)], key=lambda x: -x[1])
    S["openings"] = op

    # improvement: first quarter vs last quarter of analysed games
    an_sorted = sorted(an, key=lambda i: gdt(G[i])); q = max(1, len(an_sorted) // 4)
    early, late = an_sorted[:q], an_sorted[-q:]
    S["trend"] = dict(early=[G[early[0]]["date"], G[early[-1]]["date"], st.mean(GS[i]["bl"] for i in early), st.mean(GS[i]["acc"] for i in early)],
                      late=[G[late[0]]["date"], G[late[-1]]["date"], st.mean(GS[i]["bl"] for i in late), st.mean(GS[i]["acc"] for i in late)])
    first_end = {}
    for r in rows:
        if r["ph"] == "end" and r["gi"] not in first_end: first_end[r["gi"]] = r["before"]
    eadv = [i for i, v in first_end.items() if v >= 75]
    S["end_conv"] = [len(eadv), 100 * sum(G[i]["result"] == "W" for i in eadv) / max(1, len(eadv))]
    dump(S, os.path.join(out, "stats.json"))
    return S

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="work"); a = ap.parse_args()
    S = main(a.out)
    for k, v in S.items():
        if k != "rating": print(k, v)
