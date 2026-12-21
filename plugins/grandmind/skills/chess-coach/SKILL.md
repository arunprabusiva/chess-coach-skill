---
name: chess-coach
description: Build a personal chess coach from a player's own chess.com or Lichess games and keep coaching them. It covers Stockfish analysis of their whole history, a tactical blind-spot profile (forks, pins, loose pieces, mates they miss or walk into), lessons explained in plain words, a daily spaced-repetition trainer built from their own positions, a monthly habit scorecard, and a review of their best games with praise. A free alternative to paid game-review sites. Use it whenever someone wants their chess games analysed or reviewed, asks what they're doing wrong at chess or how to improve their rating, or wants puzzles, drills, a training plan, a progress check or a tutor based on their own games. Also use it when they share a chess.com/Lichess username or a PGN of their games, even if they never say "coach" or "app".
---

# Chess coach (GrandMind)

This skill is part of the GrandMind plugin ("Train your mind like a grandmaster"). Most game-review tools stop at a report. This skill runs the whole coaching loop, in four parts:
1. **Diagnose.** Analyse the player's entire history, find what loses them games, and profile their tactical blind spots: which tactics they walk into and which they miss.
2. **Train.** Build a daily 10 from positions in their own games, with spaced repetition so missed puzzles return. Add lessons on their most expensive mistakes, explained in plain words.
3. **Re-measure.** Track a monthly habit scorecard (blunders, loose pieces, punished mistakes, accuracy) and write a coach's note on what changed.
4. **Talk.** Answer follow-up questions from their data, and build custom drills on request.

Everything comes from Stockfish and their own games, so every claim has a number behind it. Be honest about weaknesses and generous with praise: people keep training when they feel seen, not judged.

The app (`coach.html`, one self-contained file) has these sections:
- Overview, with the coach's note
- Your game: strengths, weaknesses, tactical blind spots, phases, clock and openings
- Lessons
- Training plan
- Practice: Today's 10, theme sets, tactic filters and custom drills
- Progress: the monthly scorecard
- Best games, plus a gallery of proud moments

## What you need from the person
Ask only for what's missing:
- **Their games:** a chess.com or Lichess username, or a PGN they attach.
- **Their first name** (optional), for the app's title.
- **Their timezone.** Use the session's timezone if you know it and pass `--tz 5.5`. Without it, the time-of-day insight is skipped.

## Setup
```bash
pip install chess            # python-chess (add --break-system-packages where needed)
which stockfish || apt-get install -y stockfish     # macOS: brew install stockfish
```
Run the scripts from `scripts/`. They all share one working folder (`work/` below). If you can't install Stockfish this way, pass `--engine /path/to/stockfish` to the engine scripts.

## Build the coach

Set up a task list, because step 1 takes a while.

**0. Get the games.**
```bash
python fetch_games.py --site chess.com --user USERNAME --out work/games.pgn
python fetch_games.py --site lichess   --user USERNAME --out work/games.pgn
```
If the sandbox blocks these sites, read `references/getting-games.md` for the browser and manual routes. Don't keep retrying from the shell.

**1. Engine analysis.** This is the slow step, so estimate first, then run it in the background:
```bash
python analyze.py --pgn work/games.pgn --user USERNAME --out work --tz 5.5 --estimate
nohup python analyze.py --pgn work/games.pgn --user USERNAME --out work --tz 5.5 [--max-games N] > work/analyze.log 2>&1 &
cat work/progress.txt
```
- It analyses the time control they play most; `--category` overrides that.
- If the estimate is over about 30 minutes, use `--max-games 800` and tell the person the scope.
- The run resumes where it stopped, and a later run with a fresh PGN analyses only the new games.

**2–5. Profile, puzzles, lessons, best games.**
```bash
python player_stats.py --out work     # stats, blind spots, monthly scorecard, check-in (seconds)
python puzzles.py --out work          # 5 themes x 20 puzzles, tactic-tagged (3-8 min)
python lessons.py --out work          # most instructive moments + engine facts (1-2 min)
python review.py --out work           # best games and proud moments (1-3 min)
python build_app.py --out work --name Arun   # writes narrative.json + coach.html
```

**6. Write the coach's voice.** This step matters most. Rules drafted `work/narrative.json`; now make it read like a coach who knows this player:
- **Check the cards.** Every number must match `stats.json`. Soften claims from small samples (under about 100 games). Don't say "climbed" if the rating is falling. Make sure opening advice suits their level.
- **Lessons.** Read `work/lessons.json`. For each lesson, write a title and 2–3 sentences into `narrative.json` under `"lessons": {"<id>": {"title": ..., "text": ...}}`. Explain the idea a club player would recognise, such as "your queen left the f7 pawn without a defender, so Ng5 hit it twice". Use **only** the moves, lines and evaluations in that lesson's facts. Never invent variations or tactics the engine line doesn't show. If a line is unclear, describe the outcome, such as "you lose the knight", instead of guessing why.
- **Coach's note.** Run `python checkin.py --out work` and rewrite `narrative.json` → `note.text` in 3–4 sentences: what improved, what didn't, and one focus for this week. Praise real progress first.

Then rerun `python build_app.py --out work` without `--regen`; an existing narrative is kept. `references/method.md` defines every metric.

**7. Deliver.**
- If you can create artifacts (hosted pages), publish `work/coach.html` as a single-page artifact.
- Otherwise, save it where the person can open it in a browser; it works offline.

Your reply should name their standout strength and their costliest blind spot, with numbers from the data. Describe the app in a sentence, and mention Today's 10. Then offer the two coaching follow-ups below.

## Keep coaching

**Follow-up questions.** Questions like "why do I lose with Black?", "what goes wrong in my Caro-Kann games?" or "am I better in the morning?" can be answered from `work/meta.json`, `work/stats.json` and the engine data. Load them with the helpers in `lib.py` and `rows.py`; `build_rows(meta, evals)` gives one record per move with phase, drop in winning chances, clock and FEN. Answer with numbers, then offer a drill.

**Custom drills.** When the person asks for practice on something specific, build a drill set. It appears as its own set in Practice after `build_app.py`:
```bash
python drill.py --out work --name "Caro-Kann as White" --opening caro --color white
python drill.py --out work --name "Forks I missed" --motif fork --kind missed
python drill.py --out work --name "Endgames since June" --phase end --since 2026-06
```

**Weekly check-ins.** Offer to set this up once the app is delivered. If the session can create scheduled tasks, make a weekly one whose prompt says to:
- use this skill to refresh the coach for USERNAME;
- fetch the games again, and analyse the most recent ~600 games if no earlier work folder is available (a fresh session starts empty);
- rebuild the app, rewrite the coach's note from `checkin.py`, and update the same artifact, or save over the same file;
- send the person a 3-sentence summary.

If scheduling isn't available, tell them to ask "refresh my chess coach" every week or two.

## Notes
- Practice progress and the spaced-repetition schedule live in the viewer's browser (localStorage), keyed by username.
- Daily and correspondence games, variants and games from custom start positions are skipped.
- You can analyse someone else's public games, for example a coach preparing for a student. Write the text for whoever will use the app.
