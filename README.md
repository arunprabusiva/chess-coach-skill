# ♞ Chess Coach: a free Claude skill

Turn your own chess.com or Lichess games into a personal chess coach, without paying for a game-review subscription.

Give Claude your username. It downloads your games, runs the **Stockfish** engine over every move you've played, and builds a coaching app made entirely from *your* games.

![Overview of the coach app](docs/overview.jpg)

**Contents:** [What you get](#what-you-get) · [Quick start](#quick-start) · [Install](#install) · [How to use it](#how-to-use-it) · [Using your coach app](#using-your-coach-app) · [Tips](#tips-for-the-best-results) · [Troubleshooting](#troubleshooting) · [FAQ](#faq) · [How it works](#how-it-works) · [Example](#example-my-own-games)

---

## What you get

One self-contained web page (`coach.html`) with five sections:

| Section | What's in it |
|---|---|
| **Overview** | A one-line diagnosis of what's holding you back, your rating curve with low and peak, and your record as White and Black |
| **Your game** | Strengths and weaknesses, each backed by a number: how often you leave pieces hanging, where in the game you blunder, how you use your clock, which openings score well or badly for you |
| **Training plan** | Seven short sessions a week plus three habits for every game, each tied to a weakness found in your games |
| **Practice** | Puzzles from positions in your own games: mates you missed, opponent blunders you didn't punish, your own blunders, opening slips and endgames you let go. Every legal move is pre-scored, so a wrong move gets a real explanation |
| **Best games** | Your best wins replayed move by move, with praise for the only-moves, sacrifices and punishments you found, plus a "moments to be proud of" gallery |

| Practice from your own games | Best games, annotated |
|---|---|
| ![Practice](docs/practice.jpg) | ![Best games](docs/best-games.jpg) |

---

## Quick start

1. **Install the skill** in Claude (see [Install](#install)).
2. **Ask Claude:** *"Analyse my chess.com games and build me a chess coach. My username is `your_name`."*
3. **Wait a few minutes** while Stockfish works through your games, then open your coach.

---

## Install

### Claude apps (claude.ai on web or desktop)

1. Download **[`chess-coach.zip`](chess-coach.zip)**. It contains the same skill as [`chess-coach.skill`](chess-coach.skill).
2. In Claude, open the **Plugins** page (claude.ai/plugins), choose **Add › Upload plugin**, and select the zip.
3. Make sure Claude can run code. The skill runs Python and Stockfish in Claude's workspace.

Notes:
- On a Team or Enterprise plan, an owner may need to allow skills and code execution for your organization.
- The Android app has no Plugins page, so install from the web or desktop. The skill then works in all your chats.
- If you've been sent the `.skill` file directly in a chat, you can save it from its file card.

### Claude Code

```bash
git clone https://github.com/arunprabusiva/chess-coach-skill
cp -r chess-coach-skill/chess-coach ~/.claude/skills/
```
Then ask in plain words, or type `/chess-coach`. You need Python 3 and Stockfish on your machine (`brew install stockfish`, `sudo apt install stockfish`, or download it from [stockfishchess.org](https://stockfishchess.org)). Claude will install `python-chess` if it's missing.

### Other agent tools

The skill is a standard `SKILL.md` folder with plain Python scripts. Any agent that supports this skill format and can run Python should be able to use it. You can also run the scripts yourself (see [How it works](#how-it-works)).

---

## How to use it

### 1. Ask in your own words
The skill starts on its own whenever you ask about analysing your chess games. For example:

> Analyse my chess.com games and build me a coach. My username is `magnus_fan_99`.

> Here's my Lichess username: `knightrider`. What am I doing wrong and how should I train?

> I've attached my games as a PGN. Make me puzzles from my own blunders.

> Back up my chess.com games and tell me my biggest weakness.

If you mention your first name and timezone, the app uses your name in the title and adds a "best time of day to play" insight.

### 2. What Claude does
| Step | What happens | Typical time |
|---|---|---|
| Get your games | Downloads them from the chess.com or Lichess public API, or uses the PGN you attached | seconds |
| Estimate | Counts your games and tells you how long the analysis will take | seconds |
| Engine analysis | Stockfish evaluates the position before every move you played, in parallel and resumable | ~2 min per 200 games* |
| Profile | Blunders by phase and clock, openings, conversion, comebacks, tilt, time of day | seconds |
| Puzzles | Finds positions from your games and scores every legal move in each | 2–5 min |
| Best games | Picks your best wins and annotates your best moves | 1–3 min |
| Coaching text | Writes the diagnosis, cards and plan, then **Claude checks every claim against the numbers** | a minute |

\* On 2 CPU cores. 2,000 games take about 20 minutes. If you have thousands of games, Claude will suggest analysing your most recent ones (say the last 800), because they reflect your current level best. Ratings, results and openings still use all your games.

### 3. Open your coach
- **In Claude (web or desktop):** the coach usually appears as a page right in the chat, with a link you can reopen any time.
- **In Claude Code or other tools:** open `work/coach.html` in your browser. It works offline.

### 4. Refresh it later
Just ask *"Update my chess coach with my new games."* Claude re-downloads your games. If the earlier analysis is still around (same chat, or the same folder in Claude Code), it analyses **only the new games**; otherwise it starts over.

---

## Using your coach app

**Practice**
- Tap one of your pieces, then the square to move it to. Legal destinations are shown as dots.
- Got it right? You'll see why it works, the engine line, and what you actually played in the game.
- Wrong move? You'll see what that move would lead to (e.g. "after it the position is −3.2 for you"), then the board resets so you can try again.
- **Hint** marks the piece to move, and **Show answer** draws the move as an arrow.
- Use the theme chips to focus on one type: *Blunder check*, *Punish the blunder*, *Finish them*, *Opening alarm*, *Endgame technique*.
- The Training plan links straight to the matching puzzle set for each day.
- Progress (solved, solved on the first try) is saved in your browser.

**Best games**
- Pick a game from the cards, then step through with the buttons, the move list, the evaluation graph, or your keyboard's ← → keys.
- Notes explain each marked move: **!!** brilliant sacrifice, **!** only move, **#** checkmate, **?**/**??** slips, with the better move shown as a green arrow.
- The bar beside the board shows who was better at that moment.

---

## Tips for the best results

- **Include clock data.** Both the chess.com and Lichess downloads do this by default. Without clocks, the time-management insights are skipped.
- **Stick to one time control.** The skill analyses the one you play most (rapid, blitz, etc.). Ask for another one if you prefer, for example *"analyse my blitz games instead"*.
- **More games, better insights.** With fewer than about 100 games, Claude softens its conclusions. Several hundred games give a solid picture.
- **Use the plan for a few weeks, then refresh** and see whether your blunders per game go down. The overview tracks it.
- **Push back.** If a strength or weakness doesn't sound like you, tell Claude. The coaching text is stored in an editable file and can be rewritten.

---

## Troubleshooting

| Problem | What to do |
|---|---|
| "Can't reach chess.com / Lichess" | Some Claude workspaces block these sites. Claude will try fetching through a browser instead, or ask you to attach a PGN. Download links are in [`getting-games.md`](chess-coach/references/getting-games.md). On a paid individual plan you can also allow `api.chess.com` or `lichess.org` in Claude's settings under Capabilities; on Team or Enterprise plans, an admin does this. |
| "No games found for this username" | Check the spelling. Matching ignores upper and lower case, but the name must be exactly your account name. |
| "Stockfish not found" | Claude normally installs it. On your own machine, install it with `brew`, `apt`, or from stockfishchess.org, and point the scripts at it with `--engine /path/to/stockfish`. |
| The analysis is taking too long | Ask Claude to limit it to your most recent games. If it was interrupted, just ask it to continue: finished games are kept. |
| Few puzzles in one theme | Puzzles are kept only when few moves solve them, so small game sets give fewer. Play more games and refresh. |
| My practice progress disappeared | Progress lives in one browser on one device. Another browser or a private window starts fresh. |

---

## FAQ

**Is it really free?** Yes. The skill is MIT-licensed, Stockfish and python-chess are free, and your games come from public APIs. It runs within your normal Claude usage.

**Is my data sent anywhere?** Your games are public on chess.com and Lichess anyway. The analysis runs in your Claude workspace or on your machine, and the app is a single file. Practice progress stays in your browser.

**How accurate is the engine?** It uses Stockfish at 10,000 nodes per position, which is far stronger than any club player and plenty to catch blunders below roughly 2000 Elo. Stronger players can ask for deeper analysis, which is about 3× slower.

**Why are my accuracy numbers different from chess.com's?** The skill uses Lichess's published win-chance and accuracy formulas. chess.com's CAPS score is computed differently, so the two aren't comparable one-to-one.

**Can a coach run it for a student?** Yes, with the student's public username. Just tell Claude who the app is for.

**Does it work for daily/correspondence games?** It skips them by default and focuses on live time controls, where blunder patterns matter most.

---

## How it works

```
fetch_games.py   chess.com / Lichess public API  ->  games.pgn
analyze.py       Stockfish eval before every move (parallel, resumable)
player_stats.py  phases, clock, openings, conversion, comebacks, tilt, time of day
puzzles.py       positions from your games, every legal move scored (MultiPV)
review.py        best games picked by play in balanced positions; only-moves and sacrifices
build_app.py     coaching text (editable narrative.json) + app  ->  coach.html
```

- Winning chances and accuracy follow the [Lichess formulas](https://lichess.org/page/accuracy). A **blunder** is a move that drops your winning chances by 20 points or more.
- Puzzles are kept only if few moves solve them, and only if the move you played in the game fails.
- "Best games" are ranked by how well you played while the game was still balanced, so games your opponent simply gave away don't count.
- The generated coaching text is checked by Claude against the stats before you see it.

To run it without an agent (Python 3 and Stockfish required, scripts run from `chess-coach/scripts/`):
```bash
pip install chess
python fetch_games.py --site chess.com --user YOUR_NAME --out work/games.pgn
python analyze.py --pgn work/games.pgn --user YOUR_NAME --out work --tz 5.5
python player_stats.py --out work
python puzzles.py --out work
python review.py --out work
python build_app.py --out work --name "Your Name"     # -> work/coach.html
```

Every metric and threshold is documented in [`method.md`](chess-coach/references/method.md).

---

## Example: my own games

I ran it on my own account ([arunprabusiva on chess.com](https://www.chess.com/member/arunprabusiva)): 1,964 games, 1,939 of them 10-minute rapid, from Jan 2021 to Dec 2026.

- **What it found:** I climbed from 472 to a peak of 898, and I win a lot by checkmate (376 wins) and by never giving up (201 wins from lost positions). But 51% of my blunders are pieces left hanging, mostly in level middlegames.
- **Full numbers:** [`example/README.md`](example/README.md)
- **The app itself:** download [`example/coach.html`](example/coach.html) and open it in your browser.

---

## Repo layout

```
chess-coach/          the skill (SKILL.md, scripts/, assets/, references/)
chess-coach.zip       the skill, zipped for upload in Claude
chess-coach.skill     the same skill in Claude's .skill format
example/              my own coach app and stats, as a reference
docs/                 screenshots
```

## Credits

- [Stockfish](https://stockfishchess.org) (GPL-3.0) for the engine analysis
- [python-chess](https://github.com/niklasf/python-chess) (GPL-3.0) for move generation and PGN parsing
- [Lichess](https://lichess.org/page/accuracy) for the win-chance and accuracy formulas
- Built together with Claude

Issues and pull requests are welcome.

## License

MIT, see [LICENSE](LICENSE). Stockfish and python-chess are installed separately under their own licenses.
