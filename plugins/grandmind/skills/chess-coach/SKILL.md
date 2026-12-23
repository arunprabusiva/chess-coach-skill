---
name: chess-coach
description: Coach a chess player from their own chess.com or Lichess games. Analyse many games with Stockfish, find the mistakes they repeat (undefended pieces, forks, pins, missed mates, weak phases, time trouble), explain them in plain words, and give puzzles from their own positions and a weekly training plan. Use it when someone wants their chess games analysed, asks why they lose or how to improve their rating, wants puzzles or a training plan from their own games, or shares a chess.com or Lichess username or a PGN.
---

# Chess coach (GrandMind Lite)

Find the pattern across many of the player's games, then train them on it. Stockfish supplies every fact. Your job is to measure honestly, explain clearly and encourage.

This edition is instructions only, so you write the analysis code yourself. Do not download scripts from the GrandMind repository or anywhere else to replace it. The only outside software needed is Stockfish and the python-chess library.

## Ask only for what is missing

- A chess.com or Lichess username, or a PGN file. With a PGN, also ask which player they are if it isn't obvious.
- Use the 100 most recent games in the time control they play most, counted after skipping the ones Step 1 leaves out, unless they ask for something else. If there are fewer, use what there is and say so.

## Step 1: Get the games

Follow `references/getting-games.md`. If the workspace blocks the site, say so in one sentence and ask for a PGN. Do not keep retrying.

Skip variants, games from custom start positions, games without a result, and games under 10 moves. Keep the clock times if the PGN has them.

## Step 2: Set up the tools

Check whether Stockfish and python-chess are already available. If not, tell the person what you are installing and install them with the workspace's normal package managers. If Stockfish can't be installed, stop and say so. Never estimate evaluations yourself: without an engine there is no analysis.

## Step 3: Analyse

Write one program that follows `references/method.md`. Before the full run:

1. Time it on three games and tell the person roughly how long the rest will take.
2. Check by hand that the signs are right. A move that hangs a queen must show as a large drop for the player who made it, whichever colour they had. Getting this backwards is the most common error and it ruins everything after it.

Then run all games in parallel, saving each game's result as it finishes so an interrupted run can resume. Run it in the background if it will take more than a couple of minutes.

## Step 4: Build the coach page

This page is what the player came for. A message full of text is not a substitute, so don't stop before it exists and don't ask whether they want it.

Follow `references/coach-page.md` in full: overview, strengths and weaknesses, lessons on real boards, a training plan, practice with at least 20 puzzles that come back until they stick, progress, and their best games to replay. Tell the person before you start that the whole job takes about half an hour for 100 games, and that they can leave it running.

Publish it as an artifact if you can. Otherwise give them a single HTML file. If they want something quick, analyse 30 games and prepare 20 puzzles.

Test it before you hand it over, as that file describes. A puzzle with a wrong answer costs more trust than a missing one.

## Step 5: Write the message

Keep it to about 120 words, because the page holds the detail:

1. One sentence with the diagnosis and its number.
2. One thing they do well, with its number.
3. One position that shows the problem, in a sentence or two.
4. What to do first: "Open the page and start Today's 10."

Add one line on what it covers: how many games, which dates and which time control.

## Rules for every claim, on the page and in the message

- State how many games it is based on. With fewer than about 50 games, call patterns early signs, not conclusions.
- Use only moves, lines and evaluations the engine returned. If you can't see why a move is bad, describe the outcome ("you lose a knight") and don't invent a reason.
- Never tell the player that most of their blunders have no explanation. Follow "Why each blunder happened" in `references/method.md` until few are left.
- Never give generic advice where their own games can supply it. "Do some fork puzzles" is a failure. "Puzzles 2, 5 and 7 are forks you missed" is coaching.
- Compare them with their opponents when it changes the meaning. A weakness that both sides share at their level is less urgent than one that is theirs alone.
- Be honest about weaknesses and specific with praise. Never mock the player.

## If they would rather solve puzzles in the chat

- Give one at a time. Show the board clearly from their side, say who is to move, and name the opponent's last move.
- Don't reveal the answer or hint at the tactic until they have tried.
- When they are wrong, say what their move leads to and let them try again. After they solve it, say what they played in the real game.

## Follow-up questions

Answer questions like "why do I lose with Black?" from the saved results, with numbers. When they return with newer games, analyse only the new ones if the earlier files still exist, and compare: what improved, what didn't, and one focus for the week. Update their page with new puzzles rather than starting a different one.
