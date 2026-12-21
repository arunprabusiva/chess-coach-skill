#!/usr/bin/env python3
"""Custom drills on request: puzzles from a slice of the player's games -> work/drills.json

Examples:
  python drill.py --out work --name "Caro-Kann as White" --opening caro --color white
  python drill.py --out work --name "Forks I missed" --motif fork --kind missed
  python drill.py --out work --name "Endgames since June" --phase end --since 2026-06
  python drill.py --out work --list            # show existing drills
  python drill.py --out work --remove "Forks I missed"

Then rerun build_app.py: each drill shows up as its own set in the Practice section.
Filters combine. --kind: missed (chances you didn't take), mistakes (your blunders), all.
"""
import argparse, json, os, re, sys
import chess, chess.engine
from lib import load, dump, load_evals, find_engine, gdt
from rows import build_rows
from motifs import motifs_of_move, LABEL
from puzzles import make_puzzle

TASK = {"mate": "Find the checkmate.", "win": "Your opponent just made a mistake. Punish it!",
        "safe": "Find the safe move: something is about to go wrong."}

def slug(s):
    return "custom-" + re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def main(a):
    path = os.path.join(a.out, "drills.json")
    drills = load(path) if os.path.exists(path) else []
    if a.list:
        for d in drills: print(f"{d['theme']['name']}: {len(d['puzzles'])} puzzles ({d['theme']['desc']})")
        return
    if a.remove:
        drills = [d for d in drills if d["theme"]["name"].lower() != a.remove.lower()]
        dump(drills, path); print("removed"); return
    if not a.name:
        sys.exit("--name is required")
    meta = load(os.path.join(a.out, "meta.json")); E = load_evals(a.out, meta); G = meta["games"]
    rows, _ = build_rows(meta, E)
    want_motif = a.motif.lower().rstrip("s") if a.motif else None
    if want_motif == "loose" or want_motif == "free piece": want_motif = "free"
    cands = []
    for r in rows:
        g = G[r["gi"]]
        if a.color and g["white"] != (a.color == "white"): continue
        if a.opening and a.opening.lower() not in (g["opening"] + " " + g["family"]).lower(): continue
        if a.phase and r["ph"] != a.phase: continue
        if a.since and g["date"].replace(".", "-")[:7] < a.since: continue
        if a.until and g["date"].replace(".", "-")[:7] > a.until: continue
        sgn = 1 if g["white"] else -1; ev = E[r["gi"]]["ev"]
        mycp, aftercp = ev[r["ply"]] * sgn, ev[r["ply"] + 1] * sgn
        gift = r["before"] - r["prev"]
        if mycp >= 9994 and aftercp < 9000: rule = "mate"
        elif gift >= 20 and r["before"] >= 70 and r["drop"] >= 15 and mycp < 9000: rule = "win"
        elif r["drop"] >= 20 and 25 <= r["before"] <= 85: rule = "safe"
        else: continue
        if a.kind == "missed" and rule == "safe": continue
        if a.kind == "mistakes" and rule != "safe": continue
        if want_motif:
            b = chess.Board(r["fen"])
            if rule == "safe":
                if not r["reply"]: continue
                b.push(chess.Move.from_uci(r["mv"])); mv = chess.Move.from_uci(r["reply"])
            else:
                if not r["best"]: continue
                mv = chess.Move.from_uci(r["best"])
            tags = motifs_of_move(b, mv) if mv in b.legal_moves else set()
            if want_motif == "mate":
                if not tags & {"mate", "backrank", "smothered"} and rule != "mate": continue
            elif want_motif not in tags: continue
        cands.append((rule, r))
    cands.sort(key=lambda x: gdt(G[x[1]["gi"]]), reverse=True)
    print(f"{len(cands)} candidate positions match", file=sys.stderr, flush=True)
    eng = chess.engine.SimpleEngine.popen_uci(find_engine(a.engine)); eng.configure({"Threads": max(1, os.cpu_count() or 1), "Hash": 128})
    tid = slug(a.name); out, seen = [], set()
    for rule, r in cands[: a.count * 8]:
        if len(out) >= a.count: break
        if r["gi"] in seen: continue
        pz = make_puzzle(eng, G, r, rule, a.depth, tid, TASK[rule])
        if pz:
            pz["id"] = f"{tid}-{r['gi']}-{r['ply']}"; out.append(pz); seen.add(r["gi"])
    eng.quit()
    parts = [a.opening and f"opening contains '{a.opening}'", a.color and f"as {a.color.title()}", a.phase and {"open": "opening", "mid": "middlegame", "end": "endgame"}[a.phase],
             a.motif and LABEL.get(want_motif, a.motif).lower(), a.since and f"since {a.since}", a.until and f"until {a.until}",
             {"missed": "chances you missed", "mistakes": "your blunders", "all": None}[a.kind]]
    desc = "Your custom drill: " + ", ".join(p for p in parts if p) + "." if any(parts) else "Your custom drill."
    drills = [d for d in drills if d["theme"]["id"] != tid] + [dict(theme=dict(id=tid, name=a.name, desc=desc), puzzles=out)]
    dump(drills, path)
    print(f"Drill '{a.name}': {len(out)} puzzles saved. Rerun build_app.py to add it to the app.")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="work"); ap.add_argument("--name")
    ap.add_argument("--opening"); ap.add_argument("--color", choices=["white", "black"])
    ap.add_argument("--phase", choices=["open", "mid", "end"]); ap.add_argument("--motif", help="fork, pin, skewer, discovered, free, mate, backrank")
    ap.add_argument("--since", help="YYYY-MM"); ap.add_argument("--until", help="YYYY-MM")
    ap.add_argument("--kind", choices=["missed", "mistakes", "all"], default="all")
    ap.add_argument("--count", type=int, default=12); ap.add_argument("--depth", type=int, default=12)
    ap.add_argument("--engine"); ap.add_argument("--list", action="store_true"); ap.add_argument("--remove")
    main(ap.parse_args())
