# ♞ Chess Coach: a free Claude skill

Turn your own chess.com or Lichess games into a personal chess coach, without paying for a game-review subscription.

Give Claude your username. It downloads your games, runs **Stockfish** over every move you've played, and builds a coaching app made from *your* games:

- **Diagnosis:** one honest headline about what's holding you back, your rating curve, and your record as White and Black.
- **Strengths and weaknesses:** each one comes with the number behind it. For example: how often you leave pieces hanging, where in the game you blunder, which openings score well and badly for you, and how you use your clock.
- **Training plan:** seven short sessions a week plus three habits, each tied to a weakness found in your games.
- **Practice puzzles from your own positions:** mates you missed, opponent blunders you didn't punish, your own blunders and endgames you let slip. Every legal move is pre-scored by the engine, so any wrong move gets a real explanation.
- **Best games review:** your best wins replayed move by move, with praise for the only-moves, sacrifices and punishments you found, plus a "moments to be proud of" gallery.

The result is one self-contained HTML file. It works offline and your practice progress is saved in your browser.

![Overview](docs/overview.jpg)

## Example: my own games

I ran it on my own account ([arunprabusiva on chess.com](https://www.chess.com/member/arunprabusiva)): 1,964 games, 1,939 of them 10-minute rapid, from Jan 2021 to Dec 2026. Open [`example/coach.html`](example/coach.html) in a browser (download it first) to explore the full app. The numbers it found are in [`example/README.md`](example/README.md).

| Practice from your own games | Best games, annotated |
|---|---|
| ![Practice](docs/practice.jpg) | ![Best games](docs/best-games.jpg) |

## Install

**Claude apps (web, desktop):** download [`chess-coach.skill`](chess-coach.skill) and upload it where you manage skills in Claude. Code execution needs to be available.

**Claude Code:**
```bash
git clone https://github.com/arunprabusiva/chess-coach-skill
cp -r chess-coach-skill/chess-coach ~/.claude/skills/
```

## Use

Just ask, for example:

> Analyse my chess.com games and build me a coach. My username is `your_name`.

> Here's my Lichess PGN. What am I doing wrong, and how should I train?

> Make me puzzles from my own blunders.

Claude will install Stockfish and python-chess if needed, estimate how long the analysis takes, and give you progress updates. As a rough guide, 200 games take about 2 minutes on 2 CPU cores, and 2,000 games about 20 minutes. Big accounts can be limited to the most recent games.

## How it works

```
fetch_games.py   chess.com / Lichess public API  ->  games.pgn
analyze.py       Stockfish eval before every move (parallel, resumable)
player_stats.py  phases, clock, openings, conversion, comebacks, tilt, time of day
puzzles.py       positions from your games, every legal move scored (MultiPV)
review.py        best games picked by play in balanced positions; only-moves and sacrifices
build_app.py     coaching text (editable narrative.json) + app  ->  coach.html
```

- Winning chances and accuracy use the same formulas as Lichess. A blunder is a move that drops your winning chances by 20 points or more.
- Puzzles are kept only if few moves solve them, and only if the move you actually played fails.
- "Best games" are ranked by how well you played while the game was still balanced, so a game your opponent simply gave away won't count.
- The skill tells Claude to read the generated coaching text and fix anything that overclaims before handing it over.

Details: [`chess-coach/references/method.md`](chess-coach/references/method.md).

If your Claude workspace can't reach chess.com or Lichess, the skill falls back to fetching through the browser, or asks you to attach a PGN. See [`chess-coach/references/getting-games.md`](chess-coach/references/getting-games.md).

## Repo layout

```
chess-coach/          the skill (SKILL.md, scripts/, assets/, references/)
chess-coach.skill     the same skill, zipped for upload
example/              my own coach app and stats, as a reference
docs/                 screenshots
```

## Credits

- [Stockfish](https://stockfishchess.org) (GPL-3.0) for the engine analysis
- [python-chess](https://github.com/niklasf/python-chess) (GPL-3.0) for move generation and PGN parsing
- The win-chance and accuracy formulas follow [Lichess](https://lichess.org/page/accuracy)
- Built together with Claude

## License

MIT, see [LICENSE](LICENSE). Stockfish and python-chess are installed separately under their own licenses.
