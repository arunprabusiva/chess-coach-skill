# GrandMind

**Train your mind like a grandmaster.**

GrandMind is a free personal chess coach for Claude. Give Claude your chess.com or Lichess username (or a PGN file of your games) and it builds you a coaching app from your own games, then keeps coaching you.

## Why GrandMind

Most chess sites review one game at a time, or cap you at a few dozen or a thousand games. GrandMind analyses your whole history. It also brings back the puzzles you miss until you've learned them (spaced repetition), and it shows which tactics you walk into and which you miss. You can ask it questions in the Claude you already use. It's free and open source, and needs no account.

## What you get

- **Diagnose.** Stockfish checks every move of your games. You get your strengths and weaknesses with numbers behind them, and a profile of your tactical blind spots: the forks, pins, loose pieces and mates you walk into or miss.
- **Train.** A daily set of 10 puzzles taken from positions in your own games, with spaced repetition so missed puzzles come back. Lessons explain your most expensive mistakes in plain words.
- **Re-measure.** A monthly scorecard of your habits (blunders, loose pieces, punished mistakes, accuracy) and a coach's note on what changed.
- **Talk.** Ask Claude follow-up questions about your games, or ask for custom drills, for example "forks I missed as Black in the Caro-Kann".
- **Celebrate.** A replay of your best games, with praise for your best moves.

## Install

In Claude Code, run:

```
/plugin install grandmind --marketplace arunprabusiva/chess-coach-skill
```

On older versions of Claude Code, add the marketplace first, then install:

```
/plugin marketplace add arunprabusiva/chess-coach-skill
/plugin install grandmind@grandmind
```

## How to use it

After installing the plugin, ask Claude something like:

- "Coach me at chess. My chess.com username is magnus."
- "Analyse my Lichess games and tell me what I keep doing wrong."
- "Here is a PGN of my games. Build me a training plan."

Claude runs the analysis, then gives you the coach as a single web page (`coach.html`). You can open it on a phone or a computer, with no account and no subscription.

## What the plugin runs, fetches and stores

This plugin contains one skill (`chess-coach`) with Python scripts that Claude runs in its own workspace. It has no hooks, no MCP servers and no background processes.

- **Installs:** the `chess` Python package (`pip install chess`) and the free Stockfish engine (`apt-get install stockfish` or `brew install stockfish`) if they are missing.
- **Fetches:** your public game archive from the chess.com public API (`api.chess.com`) or the Lichess API (`lichess.org`), only for the username you give. No sign-in, password or API key is used. If your workspace can't reach those sites, Claude asks you to upload a PGN file instead.
- **Sends:** nothing. Your games and results are not sent to any other server.
- **The coach page** loads two fonts from Google Fonts (`fonts.googleapis.com`) and links to chess.com and Lichess so you can play. Your puzzle progress and streak are saved only in your own browser (localStorage).

## Requirements

Python 3 and a Claude environment that can run code (Claude apps with code execution, or Claude Code).

## License

MIT. See `LICENSE`. Source and screenshots: https://github.com/arunprabusiva/chess-coach-skill
