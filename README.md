<p align="center"><img src="docs/grandmind-icon.png" width="128" alt="GrandMind icon"></p>

# GrandMind: a free chess coach for Claude, built from your whole game history

[![tests](https://github.com/arunprabusiva/grandmind/actions/workflows/tests.yml/badge.svg)](https://github.com/arunprabusiva/grandmind/actions/workflows/tests.yml)

***Train your mind like a grandmaster.*** GrandMind is a free, open-source Claude plugin. Its `chess-coach` skill turns your own games into a personal coach.

Most chess tools give you a **report**. This one runs the **coaching loop**: it diagnoses your games, trains you on your own positions, re-measures whether your habits improve, and answers your questions. All of it happens inside your own Claude, free and open source.

Give Claude your chess.com or Lichess username. It runs **Stockfish** over every move of your history and builds you a personal coach, then keeps coaching.

> **Why GrandMind?** Your whole history, not one game a day · Puzzles from your own games that come back until you've learned them · Knows which tactics you walk into and which you miss · A coach you can ask, inside the Claude you already use · Free, open source, no extra sign-up. [See how it compares →](#how-it-compares)

**Website:** [grandmind.sharpzeal.com](https://grandmind.sharpzeal.com) · **One-click install:** [GrandMind Lite in Claude's plugin directory](https://claude.ai/plugins/id/04010361-1326-4962-b117-5ee9c1b809d5%40anthropic-plugin-directory?via=directory), a lighter edition without the ready-made coach page

### ▶ [Try the live demo](https://arunprabusiva.github.io/grandmind/example/coach.html)
A real coach built from my own games. Nothing to install, and it works on a phone.

[![Overview of the coach app](docs/overview.jpg)](https://arunprabusiva.github.io/grandmind/example/coach.html)

**Contents:** [Why it's different](#why-its-different) · [See it on real games](#see-it-on-real-games) · [How it compares](#how-it-compares) · [Before you start](#before-you-start) · [Quick start](#quick-start) · [Install](#install) · [How to use it](#how-to-use-it) · [Using the app](#using-the-app) · [Troubleshooting](#troubleshooting) · [FAQ](#faq) · [How it works](#how-it-works)

---

## Why it's different

### 1. Diagnose: your whole history, down to the tactic
- It analyses **every game you've played** in your main time control, not just a sample.
- It finds what loses you games: the game phase, the state of your clock, your openings, how often you convert winning positions, comebacks, tilt, and time of day.
- **Tactical blind-spot profile.** Every blunder is traced to the tactic your opponent used to punish it, and every missed chance to the tactic you didn't see: loose pieces, forks, pins, skewers, discovered attacks, back-rank and smothered mates.

![Tactical blind spots](docs/blind-spots.jpg)

### 2. Train: your own positions, on a schedule that sticks
- **Today's 10:** a daily session built from positions *in your own games*. Puzzles you miss come back tomorrow, and ones you solve come back after 2, 4, 8, 16 and 32 days (spaced repetition). There's a streak to keep it a habit.
- **Every legal move is pre-scored by the engine.** A wrong answer is never just "wrong": you see what it would actually lead to.
- **Train one tactic:** filter the puzzles to forks, pins, mates, loose pieces and so on.
- **Lessons explained in plain words.** For the tactics you most often walk into or miss, Claude explains one real example from your games, such as *"your queen on d8 was the only guard of c7, and Qh4 took it away"*. Every explanation is grounded in the engine's actual lines, never invented.

![Lessons](docs/lessons.jpg)

### 3. Re-measure: is the training working?
- A **monthly habit scorecard** tracks blunders per game, loose pieces given away, opponent blunders punished, and accuracy, each compared with your average.
- A **coach's note** at the top says what improved, what didn't, and this week's focus.
- **Weekly check-ins:** Claude can refresh your coach on a schedule and send you the note.

![Progress](docs/progress.jpg)

### 4. Talk: a coach you can ask
- Ask follow-ups like *"why do I lose with Black?"* or *"what goes wrong in my Caro-Kann?"*. Claude answers from your data, with numbers.
- **Custom drills on demand:** *"make me puzzles from my Caro-Kann games as White"* or *"drill the forks I missed"*. Each one becomes a new practice set in your app.

### And it celebrates you
Your **best games are replayed move by move**, with praise for the only-moves, sacrifices and punishments you found, plus a gallery of **moments to be proud of**. Improvement is a long game, and it's easier when the coach notices what you do well.

| Practice from your own games | Best games, annotated |
|---|---|
| ![Practice](docs/practice.jpg) | ![Best games](docs/best-games.jpg) |

---

## See it on real games

I ([arunprabusiva](https://www.chess.com/member/arunprabusiva)) ran it on my own 1,964 chess.com games, 1,939 of them 10-minute rapid:

- **The diagnosis:** I climbed from 472 to a peak of 898. I'm strong at finishing (376 wins by checkmate) and I never give up (201 wins from lost positions). But my blunders are most often punished by a loose piece being taken (823 times), then forks (322), and I've missed a forced mate 158 times.
- **The progress:** my blunders per game fell from 2.2 (Aug 2025) to about 1.7, and I give away fewer loose pieces than my average.
- **The app:** [open the live demo](https://arunprabusiva.github.io/grandmind/example/coach.html), or download [`example/coach.html`](example/coach.html). All the numbers are in [`example/README.md`](example/README.md).

---

## How it compares

**The short version:** the big sites review *a game*. GrandMind coaches *you*, from every game you've played, and makes sure the lessons stick.

| | **GrandMind** | chess.com | Lichess | Aimchess | AI coach apps¹ | Claude chess tools² |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Cost** | **Free** | 1 review/day free | Free | Free tier, $7.99/mo | ~$8–13/mo | Free–$5.99/mo |
| **Games analysed** | **All of them** | 1 at a time | 1 at a time | Last 1,000 | Up to 1,000 | 1, or last N |
| **Puzzles from your games** | ✅ | 🟡 per game | 🟡 per game | ✅ | ✅ | — |
| **Missed puzzles come back** (spaced repetition) | ✅ | — | — | — | — | — |
| **Which tactics you walk into vs. miss** | ✅ | — | — | 🟡 | 🟡 | 🟡 |
| **Mistakes explained in plain words** | ✅ | 🟡 paid | — | ✅ | ✅ | ✅ |
| **Ask your coach anything** | ✅ | — | — | — | 🟡 paid | ✅ |
| **Custom drills on request** | ✅ | — | — | 🟡 | — | — |
| **Progress over time** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **No extra sign-up** | ✅ | — | — | — | — | 🟡 |
| **Open source** | ✅ | — | ✅ | — | — | 🟡 |

✅ yes · 🟡 partly · — not offered, or not listed on the product's own pages

<details>
<summary><b>Notes on the table</b> (checked against each product's own pages on 21 Dec 2026)</summary>

- **GrandMind** is free and open source; it runs on your existing Claude plan. The example coach analyses 1,935 games.
- **chess.com:** free members get one full Game Review a day. Unlimited reviews, unlimited move explanations and Insights need a paid plan. "Retry" lets you replay mistakes inside one game's review.
- **Lichess:** everything is free and unlimited. "Learn from your mistakes" turns one game at a time into puzzles. Spaced repetition on them is a popular feature request.
- **Aimchess:** the free plan gives 3 reports of 40 games. Premium ($7.99/mo on the web) covers your last 1,000 games, with personalised lessons, skill statistics and preset trainers.
- ¹ **AI coach apps:** Chessy, Knightly, Chessigma and similar. Coach chat is on paid tiers; Knightly analyses up to 1,000 games.
- ² **Claude chess tools:** BetterChess (sign-in, analysis on its servers, free daily budget or $5.99/mo), ChessAgine MCP, chess-coach MCP (last N games, blunder types), chess-postmortem skills (one game).

Prices and features change. If something here is wrong, please [open an issue](https://github.com/arunprabusiva/grandmind/issues).
</details>

### Where GrandMind is ahead
1. **Your whole history, not a sample.** Others cap you at one review a day, 40 games a report, or your last 1,000 games. GrandMind analyses everything, then only new games on each refresh.
2. **Training that remembers.** Puzzles you miss come back tomorrow and keep coming back until they stick. Lichess players keep asking for it, and none of the big sites list it for your own positions.
3. **It knows *which* tactic beats you.** Not just "you blundered 2.2 times a game", but "your loose pieces get taken 823 times; you walk into forks 322 times; you missed 158 mates".
4. **A coach you can talk to, with no extra subscription.** Ask why you lose with Black, or for a drill on one opening. Claude answers from your numbers.
5. **Yours.** No extra sign-up, no ads, MIT-licensed. Your coach is one HTML file you keep.

### Where others are ahead (honestly)
- **Instant review.** chess.com and Lichess review a game seconds after you play it. GrandMind is a coach you refresh every week or two.
- **Expert-made courses.** Aimchess and Chessable have lessons and courses by grandmasters and coaches. GrandMind teaches only from your own games.
- **Native apps.** The paid apps sync across your devices. GrandMind's coach is a web page; it works on a phone, but progress is saved per browser.
- **Setup.** GrandMind needs Claude with code execution, and the first analysis of a long history takes a while.

Some self-hosted open-source trainers also turn your games into spaced-repetition drills. GrandMind's difference there is no setup beyond asking Claude, plus diagnosis, lessons, progress and conversation in one place.

---

## Before you start

**What it needs**

| Requirement | Who sets it up |
|---|---|
| **Claude that can run code** (the Claude apps with code execution, or Claude Code) | You |
| **Python 3** | Already in the Claude apps. On your own computer, install it from [python.org](https://www.python.org/downloads/) |
| **python-chess** | Claude installs it (`pip install chess`) |
| **Stockfish**, the chess engine | Claude tries to install it. If it can't, run `brew install stockfish` (Mac) or `sudo apt install stockfish` (Linux), or download it from [stockfishchess.org](https://stockfishchess.org/download/) (Windows) and tell Claude where you saved it |
| **Your games** | Claude downloads them from chess.com or Lichess. If its workspace blocks those sites, attach a PGN file instead |

Stockfish isn't bundled with GrandMind. It's a large program with a different build for each system, and a separate project with its own licence (GPL).

**How long the first run takes**

| Games | Total time on 2 CPU cores |
|---|---|
| 40 (the sample below) | about 3 minutes (measured) |
| 100 | about 4 minutes (measured) |
| 500 | 10–15 minutes (estimate) |
| 2,000 | 35–45 minutes (estimate) |

That's the scripts alone; Claude also needs a little time to write your lessons. More cores make it faster. For long histories, Claude may suggest starting with your most recent 800 games. An interrupted analysis resumes where it stopped, and as long as the work folder is kept, a refresh analyses only your new games.

**Try it without a chess account**

Download [`example/sample-games.pgn`](example/sample-games.pgn) (40 real games, usernames removed), attach it, and ask:
> Build a chess coach from this PGN. The player is `SamplePlayer`.

---

## Quick start

1. **Install GrandMind** (see [Install](#install)).
2. **Ask Claude:** *"Analyse my chess.com games and build me a chess coach. My username is `your_name`."*
3. **Open your coach** when it's ready ([how long it takes](#before-you-start)) and start with **Today's 10**.

---

## Install

### Claude (web or desktop app)
1. Open the **[Plugins page](https://claude.ai/plugins)** and choose **Add › Add marketplace**.
2. Enter `arunprabusiva/grandmind`.
3. Add **GrandMind**, then start a new chat and say: *"Build me a chess coach. My chess.com username is `your_name`."*

Claude needs to be able to run code, so keep code execution turned on.

**No "Add marketplace" option?** Download [`chess-coach.zip`](chess-coach.zip), then choose **Add › Upload plugin** and select it. On Team or Enterprise plans, an owner may need to allow plugins first.

**On a phone:** set it up once on the web or desktop. The Android app has no Plugins page.

### Claude Code (plugin)
```
/plugin install grandmind --marketplace arunprabusiva/grandmind
```
On older versions of Claude Code, add the marketplace first:
```
/plugin marketplace add arunprabusiva/grandmind
/plugin install grandmind@grandmind
```
Then ask in plain words, or type `/grandmind:chess-coach`. See [Before you start](#before-you-start) for what it needs.

### Claude Code (skill only, without the plugin)
```bash
git clone https://github.com/arunprabusiva/grandmind
cp -r grandmind/plugins/grandmind/skills/chess-coach ~/.claude/skills/
```
Then ask in plain words, or type `/chess-coach`.

### Other agent tools
It's a standard `SKILL.md` folder with plain Python scripts, so any agent that supports this skill format and can run Python should work.

---

## How to use it

### Build your coach
> Analyse my chess.com games and build me a coach. My username is `magnus_fan_99`.

> Here's my Lichess username: `knightrider`. What am I doing wrong, and how should I train?

> I've attached my games as a PGN. Find my tactical blind spots.

| Step | What happens | Typical time |
|---|---|---|
| Get your games | From the chess.com / Lichess public API, or the PGN you attach | seconds |
| Engine analysis | Stockfish evaluates every position you played, in parallel and resumable | ~1.5 min per 100 games* |
| Profile | Phases, clock, openings, conversion, comebacks, **tactical blind spots**, **monthly scorecard** | seconds |
| Puzzles | 100 positions from your games, every legal move scored and each tagged by tactic | 3–8 min |
| Lessons | The most instructive moments, which Claude then explains in plain words | 1–2 min |
| Best games | Your best wins, annotated, plus proud moments | 1–3 min |
| Coach's voice | Claude checks every claim against the numbers and writes the coach's note | a minute |

\* On 2 CPU cores. If you have thousands of games, Claude suggests analysing your most recent ones; ratings, results and openings still use everything.

### Keep coaching
> Why do I lose so often with Black?

> Make me 12 puzzles from my Caro-Kann games as White.

> Drill the forks I missed this year.

> Refresh my coach with this week's games. What changed?

> Set up a weekly check-in.

---

## Using the app

**Overview:** your diagnosis, rating curve, record, and the coach's note.

**Your game:** strengths, weaknesses and tactical blind spots, plus blunders by phase and by clock, and your openings.

**Lessons:** one real example per blind spot. Red is your move and green the better one; *Show their reply* plays the punishment.

**Training plan:** Today's 10, then one focused session a day, with buttons that open the matching puzzle set.

**Practice:**
- **Today's 10** puts due reviews first, then fresh puzzles mixed across themes.
- Tap a piece, then a square. A wrong move shows what it leads to, then the board resets.
- **Hint** marks the piece to move, and **Show answer** draws the arrow. Either one counts as a miss, so the puzzle returns tomorrow.
- Theme sets, custom drills, and **Train one tactic** filters.
- Progress, streak and review schedule are saved in your browser.

**Progress:** a monthly scorecard of four habits against your average.

**Best games:** step through with the buttons, the move list, the evaluation graph or ← → keys. **!!** marks a brilliant sacrifice, **!** an only move, **#** a checkmate and **?** a slip, with the better move shown in green.

---

## Troubleshooting

| Problem | What to do |
|---|---|
| "Can't reach chess.com / Lichess" | Some Claude workspaces block these sites. Claude will try through a browser, or ask you to attach a PGN (links in [`getting-games.md`](plugins/grandmind/skills/chess-coach/references/getting-games.md)). On a paid individual plan you can allow `api.chess.com` or `lichess.org` in Claude's settings under Capabilities; on Team/Enterprise plans an admin does this. |
| "No games found" | Check the username spelling (case doesn't matter). |
| "Stockfish not found" | Claude normally installs it. If it can't, [install it yourself](#before-you-start) and tell Claude where it is. |
| Analysis is slow | Ask Claude to limit it to your most recent games. Interrupted runs resume where they stopped. |
| Few puzzles in one theme or tactic | Puzzles are kept only when few moves solve them. Small game sets give fewer. |
| Practice progress disappeared | It lives in one browser on one device; a private window starts fresh. |

---

## FAQ

**Is it really free?** Yes. It's MIT-licensed, Stockfish and python-chess are free, and the games come from public APIs. It runs within your normal Claude usage.

**Can the explanations be wrong?** The tactic labels come from code, and the lessons are written only from the engine's actual lines and evaluations, which the skill instructs Claude never to go beyond. If something reads oddly, tell Claude: the coaching text lives in an editable file.

**How strong is the engine analysis?** Stockfish at 10,000 nodes per position, plenty to catch blunders below roughly 2000 Elo. Stronger players can ask for deeper analysis, which is about 3× slower.

**Why are my accuracy numbers different from chess.com's?** It uses Lichess's published win-chance and accuracy formulas, which differ from chess.com's CAPS score.

**Is my data sent anywhere?** Your games are public on chess.com and Lichess. The analysis runs in your Claude workspace or on your machine, the app is one file, and your practice progress stays in your browser.

**Can a coach run it for a student?** Yes, with the student's public username.

---

## How it works

```
fetch_games.py   chess.com / Lichess public API  ->  games.pgn
analyze.py       Stockfish eval before every move (parallel, resumable)
player_stats.py  phases, clock, openings, conversion, tilt, tactical blind spots, monthly scorecard, check-in
puzzles.py       positions from your games, every legal move scored (MultiPV), tagged by tactic
lessons.py       the most instructive moments per blind spot, with engine facts for Claude to explain
review.py        best games by play in balanced positions; only-moves, sacrifices, punishments
drill.py         custom puzzle sets by opening, colour, phase, tactic, dates
checkin.py       last 30 days vs the 90 before, for the coach's note
build_app.py     coaching text (editable narrative.json) + the app  ->  coach.html
```

- Winning chances and accuracy follow the [Lichess formulas](https://lichess.org/page/accuracy). A **blunder** drops your winning chances by 20 points or more.
- Tactic detection is rule-based (`motifs.py`): forks, pins, skewers, discovered attacks, loose pieces, back-rank and smothered mates.
- Puzzles are kept only when few moves solve them, and only if your game move fails.
- Best games are ranked by how well you played while the game was still balanced.

To run it without an agent (Python 3 and Stockfish required, run from `plugins/grandmind/skills/chess-coach/scripts/`):
```bash
pip install chess
python fetch_games.py --site chess.com --user YOUR_NAME --out work/games.pgn
python analyze.py --pgn work/games.pgn --user YOUR_NAME --out work --tz 5.5
python player_stats.py --out work && python puzzles.py --out work && python lessons.py --out work && python review.py --out work
python build_app.py --out work --name "Your Name"     # -> work/coach.html
```
Every metric and threshold is documented in [`method.md`](plugins/grandmind/skills/chess-coach/references/method.md).

---

## Tests

```bash
pip install chess
python -m unittest -v tests/test_offline.py    # no network, no Stockfish: recorded engine results
python -m unittest -v tests/test_engine.py     # full run on the sample games, needs Stockfish
```
Both run on every push.

---

## Repo layout
```
.claude-plugin/marketplace.json            the GrandMind marketplace (for /plugin install)
plugins/grandmind/                          the GrandMind plugin (plugin.json, icon, README, LICENSE)
plugins/grandmind/skills/chess-coach/       the skill (SKILL.md, scripts/, assets/, references/)
chess-coach.zip                             the skill, zipped for upload in Claude
chess-coach.skill                           the same skill in Claude's .skill format
example/              my own coach app and stats, as a reference
                      plus sample-games.pgn to try it with
tests/                offline tests and a full run with Stockfish
docs/                 screenshots
```

## Credits
- [Stockfish](https://stockfishchess.org) (GPL-3.0) for the engine analysis
- [python-chess](https://github.com/niklasf/python-chess) (GPL-3.0) for move generation and PGN parsing
- [Lichess](https://lichess.org/page/accuracy) for the win-chance and accuracy formulas
- Built together with Claude

Issues, ideas and pull requests are welcome.

## License
MIT, see [LICENSE](LICENSE). Stockfish and python-chess are installed separately under their own licenses.
