# GrandMind Lite

**A free chess coach built from your own games.**

Most game reviews look at one game. GrandMind looks for the pattern across many of them. Give Claude your chess.com or Lichess username, or a PGN file, and it finds the mistakes you keep repeating, explains them in plain words, and trains you on positions from your own games.

## What you get

- **Your blind spots.** Which mistakes cost you most: pieces left undefended, forks, pins, missed checkmates, and the phase of the game where they happen. Every claim comes with a number.
- **Lessons.** A few real examples from your games, explained from the engine's own lines.
- **Puzzles.** Positions where you went wrong, to solve in the chat.
- **A weekly plan.** Three habits and a short daily routine built on your biggest weaknesses.
- **Praise.** Your best game and what you did well in it.

## How to use it

Ask Claude something like:

- "Coach me at chess. My chess.com username is your_name."
- "Here is a PGN of my games. What do I keep getting wrong?"
- "Give me five puzzles from my own mistakes."

By default it studies your 100 most recent games in the time control you play most. That usually takes several minutes. You can ask for more.

## What it runs, fetches and stores

This plugin contains written instructions only. It has no scripts, hooks or MCP servers.

- **Runs:** following the instructions, Claude writes and runs its own analysis code in your Claude workspace. Because the code is written fresh, results can vary a little between runs.
- **Installs:** if they are missing, Claude installs two free tools in that workspace: the Stockfish chess engine and the python-chess library.
- **Fetches:** the public games of the username you give, from chess.com (`api.chess.com`) or Lichess (`lichess.org`). It needs no password or API key. If your workspace blocks those sites, attach a PGN file instead.
- **Sends:** apart from requesting those public games, it does not send your data to any other service. Nothing is sent to the plugin's author.
- **Stores:** working files stay in your Claude workspace.

## Privacy

The author receives no data. Read the full [Privacy policy](https://github.com/arunprabusiva/grandmind/blob/directory/plugins/grandmind/PRIVACY.md).

## Lite and full

This is the light edition. The full GrandMind is a separate open-source version with tested scripts and a ready-made coach page with daily spaced-repetition puzzles and progress tracking. It is at https://github.com/arunprabusiva/grandmind. The Lite edition does not download or run it.

GrandMind is an independent project. It is not affiliated with chess.com, Lichess, Stockfish or Anthropic.

## License

MIT. See `LICENSE`.
