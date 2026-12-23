# GrandMind Lite

**A free chess coach built from your own games.**

Most game reviews look at one game. GrandMind looks for the pattern across many of them. Give Claude your chess.com or Lichess username, or a PGN file, and it finds the mistakes you keep repeating, explains them in plain words, and trains you on positions from your own games.

## What you get

You get a page of your own, made from your games:

- **Your diagnosis.** The mistake that costs you most, in one sentence, with the number behind it.
- **Playable puzzles.** At least 20 positions where you went wrong. Every move you try gets an answer, and the ones you miss come back.
- **Lessons.** Three examples from your games that you step through on a board.
- **Your week.** What to practise each day, using those puzzles.
- **Your best games.** Replay them move by move, with your best moves explained.
- **What you do well.** Your strengths and your best game.

## How to use it

Ask Claude something like:

- "Coach me at chess. My chess.com username is your_name."
- "Here is a PGN of my games. What do I keep getting wrong?"
- "Give me five puzzles from my own mistakes."

By default it studies your 100 most recent games in the time control you play most. That takes about half an hour, and you can leave it running. For something quicker, ask for your last 30 games.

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

This is the light edition. The full GrandMind is a separate open-source version with tested scripts and a larger coach page: up to 120 puzzles with daily spaced repetition, and progress tracked month by month. It is at https://github.com/arunprabusiva/grandmind. The Lite edition does not download or run it.

GrandMind is an independent project. It is not affiliated with chess.com, Lichess, Stockfish or Anthropic.

## License

MIT. See `LICENSE`.
