#!/usr/bin/env python3
"""Download a player's games as one PGN file from chess.com or Lichess public APIs.

Usage:
  python fetch_games.py --site chess.com --user hikaru --out games.pgn [--since 2024-01]
  python fetch_games.py --site lichess   --user DrNykterstein --out games.pgn [--max 2000]

Needs outbound HTTPS to api.chess.com / lichess.org. If that is blocked in your sandbox,
see references/getting-games.md for the browser and manual routes.
"""
import argparse, json, sys, time, urllib.request, urllib.error

UA = {"User-Agent": "grandmind/1.0 (personal game analysis; +https://github.com/arunprabusiva/grandmind)"}

def get(url, accept=None, tries=3):
    hdr = dict(UA)
    if accept:
        hdr["Accept"] = accept
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=120) as r:
                return r.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(10 * (k + 1)); continue
            raise
    raise SystemExit(f"Gave up on {url}")

def chesscom(user, since):
    arch = json.loads(get(f"https://api.chess.com/pub/player/{user.lower()}/games/archives"))["archives"]
    parts = []
    for u in arch:
        ym = u[-7:].replace("/", "-")
        if since and ym < since:
            continue
        pgn = get(u + "/pgn").strip()
        if pgn:
            parts.append(pgn)
        print(f"{ym}: {pgn.count('[Event ')} games", file=sys.stderr)
    return "\n\n".join(parts) + "\n"

def lichess(user, maxn):
    q = "clocks=true&opening=true&evals=false&moves=true&tags=true"
    if maxn:
        q += f"&max={maxn}"
    return get(f"https://lichess.org/api/games/user/{user}?{q}", accept="application/x-chess-pgn")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", choices=["chess.com", "lichess"], required=True)
    ap.add_argument("--user", required=True)
    ap.add_argument("--out", default="games.pgn")
    ap.add_argument("--since", help="chess.com only: first month to include, YYYY-MM")
    ap.add_argument("--max", type=int, help="lichess only: most recent N games")
    a = ap.parse_args()
    txt = chesscom(a.user, a.since) if a.site == "chess.com" else lichess(a.user, a.max)
    open(a.out, "w").write(txt)
    print(f"Saved {txt.count('[Event ')} games to {a.out}")
