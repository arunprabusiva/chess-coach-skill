#!/usr/bin/env python3
"""Print a coach's check-in: the last 30 days against the 90 days before, plus the monthly scorecard.

Read this before writing the "note" in narrative.json (the coach's note at the top of the app),
and for weekly check-ins. Run player_stats.py first.

Usage: python checkin.py --out work
"""
import argparse, os
from lib import load, fmtdate

def arrow(new, old, lower_better):
    if new is None or old is None: return ""
    d = new - old
    if abs(d) < 1e-9: return "same"
    good = (d < 0) == lower_better
    return ("better" if good else "worse") + f" ({d:+.2f})"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="work"); a = ap.parse_args()
    S = load(os.path.join(a.out, "stats.json")); c = S["checkin"]; r, b = c["recent"], c["before"]
    if not r:
        raise SystemExit("No analysed games in the last 30 days of the data.")
    print(f"Last 30 days: {r['n']} games ({fmtdate(r['first'])} to {fmtdate(r['lastd'])})")
    if b: print(f"Compared with the 90 days before: {b['n']} games ({fmtdate(b['first'])} to {fmtdate(b['lastd'])})")
    rows = [("Blunders per game", "bl", True), ("Loose pieces given away per game", "free", True),
            ("Opponent blunders punished %", "punish", False), ("Accuracy %", "acc", False), ("Score %", "score", False)]
    for label, k, lower in rows:
        nv = r.get(k); ov = b.get(k) if b else None
        if nv is None: continue
        print(f"  {label:34s} {nv:6.2f}   before {ov if ov is None else round(ov, 2)}   {arrow(nv, ov, lower)}")
    if r.get("elo_end") and b and b.get("elo_end"):
        print(f"  Rating now {r['elo_end']} (end of previous window {b['elo_end']}, {r['elo_end'] - b['elo_end']:+d})")
    print("\nMonthly scorecard (month, games, blunders/game, loose pieces/game, punished %, accuracy, rating):")
    for m in S["months"][-8:]:
        print(f"  {m['m']}  {m['n']:4d}  {m['bl']:.2f}  {m['free']:.2f}  {m['punish'] if m['punish'] is not None else '-':>5}  {m['acc']:.1f}  {m['elo'] or '-'}")
