---
name: chess-coach
description: Build a personal chess coach web app from a player's own chess.com or Lichess games. It covers Stockfish analysis of every move, strengths and weaknesses backed by numbers, a weekly training plan, practice puzzles from positions in their own games, and a replay of their best games with praise for their best moves. A free alternative to paid game-review sites. Use it whenever someone wants their chess games analysed or reviewed, asks what they're doing wrong at chess or how to improve their rating, or wants puzzles, a training plan or a tutor based on their own games. Also use it when they share a chess.com/Lichess username or a PGN of their games, even if they never say "coach" or "app".
---

# Chess coach

Turn a player's game history into a coaching app they'll come back to. Everything is computed from their own games by Stockfish, so every claim the app makes can be backed by a number.

The finished app (`coach.html`, one self-contained file) has five parts:
1. **Overview**: a one-line diagnosis as the headline, rating over time, record as White and Black.
2. **Your game**: strengths and weaknesses as cards with numbers, blunders by game phase and by clock, and opening scores.
3. **Training plan**: seven short sessions a week plus three habits, each tied to a weakness that was found.
4. **Practice**: puzzles from positions in their own games (missed mates, missed punishments, their own blunders, opening slips, endgames). Every legal move has a stored engine score, so any wrong move gets honest feedback.
5. **Best games**: their best wins replayed move by move, with notes praising only-moves, sacrifices and punishments, plus a "moments to be proud of" gallery.

Tone matters: be honest about weaknesses and generous with praise. People keep training when they feel seen, not judged.

## What you need from the person

Ask only for what's missing:
- **Where the games are.** This is a chess.com or Lichess username, or a PGN file they attach.
- **Their first name** (optional), for the title "<Name>'s chess coach".
- **Their timezone**, for the time-of-day stats. Use the session's known timezone if you have one and pass it as `--tz 5.5`. Without it, the time-of-day card is skipped.

## Setup

```bash
pip install chess            # python-chess (add --break-system-packages where needed)
which stockfish || apt-get install -y stockfish     # macOS: brew install stockfish
```
All scripts are in `scripts/`; run them from that folder. They share one working folder, here called `work/`. If `apt` isn't available, download Stockfish from stockfishchess.org and pass `--engine /path/to/stockfish` to `analyze.py`, `puzzles.py` and `review.py`.

## Workflow

Set up a task list. Step 1 can take a while, and the person should see progress.

### 0. Get the games
```bash
python fetch_games.py --site chess.com --user USERNAME --out work/games.pgn
python fetch_games.py --site lichess   --user USERNAME --out work/games.pgn
```
Sandboxes often block these hosts. If the download fails, don't retry other ways from the shell. Read `references/getting-games.md` for the browser route and the manual route. If the person also wanted a backup of their games, save the PGN where they asked.

### 1. Engine analysis (the slow step)
```bash
python analyze.py --pgn work/games.pgn --user USERNAME --out work --tz 5.5 --estimate
```
`--estimate` prints the number of games and roughly how long the analysis will take. By default it analyses the time control they play most (`--category` overrides this). Ratings, records and openings always use every game in that category. Engine stats use the analysed games.

- If the estimate is over about 30 minutes, add `--max-games 800` (the most recent games). Recent games describe their current level best. Tell the person the scope in one line.
- Run it in the background and check on it, since a foreground call may time out:
  ```bash
  nohup python analyze.py --pgn work/games.pgn --user USERNAME --out work --tz 5.5 [--max-games N] > work/analyze.log 2>&1 &
  cat work/progress.txt        # "812/1939 games, about 9 min left"
  ```
- The analysis can be resumed: rerun the same command after an interruption, or later with a fresh PGN, and only new games are analysed.
- `--nodes 10000` is plenty for players below about 2000. Use `--nodes 30000` for stronger players, which takes about 3x longer.

### 2–4. Profile, puzzles, best games
```bash
python player_stats.py --out work          # seconds   -> work/stats.json
python puzzles.py --out work --per-theme 14   # 2-5 min  -> work/puzzles.json
python review.py --out work               # 1-3 min   -> work/best.json, work/moments.json
```
`puzzles.py` only keeps a position when few moves solve it, so some themes may come back with fewer puzzles. That's expected for small game sets.

### 5. Build the app and check the text
```bash
python build_app.py --out work --name Arun   # -> work/narrative.json + work/coach.html
```
Rules in `build_app.py` turn `stats.json` into `narrative.json`. That file holds the headline, summary, KPIs, strength and weakness cards, plan and habits. **Read it before delivering.** It's the coach's voice, and rules can't judge context. Check that:
- every number matches `stats.json`, and nothing overclaims from a small sample (under ~100 analysed games, soften "always" and "most");
- the headline fits: don't say "climbed" if their rating is falling;
- opening advice is sensible for their level (see `REMEDY_*` in `build_app.py`);
- strengths are specific and warm, and weaknesses are concrete, with a fix.

Edit `narrative.json` directly, then rerun `build_app.py` without `--regen` (an existing narrative is reused). Use `--regen` only to start the text over. `references/method.md` explains each metric and threshold, which helps when you rewrite a card.

### 6. Deliver
- **If you can create hosted pages or artifacts** (for example in claude.ai), publish `work/coach.html` as a single-page artifact. It needs no other files.
- **Otherwise**, save `coach.html` where the person can open it (next to their games if they gave a folder) and tell them to open it in a browser. It works offline. Only the fonts load from the web.

Finish with a short summary. Name their standout strength and the one weakness worth the most points, as numbers from the data, then describe what's in the app in a sentence. Offer to refresh it with new games later. A refresh is steps 0–5 again with the same `work/` folder, and only new games get analysed.

## Notes
- Practice progress is stored in the viewer's browser (localStorage), keyed by username.
- The scripts read standard PGN headers from chess.com and Lichess, and other PGNs work if the player's name is in White/Black. Variants and games from custom positions are skipped.
- To analyse someone else's public games (a coach preparing for a student, say), that's fine, but write the text in the second person only if the app is for that player.
