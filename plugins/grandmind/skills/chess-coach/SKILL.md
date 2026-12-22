---
name: chess-coach
description: Coach a chess player from their own chess.com or Lichess games. Analyse many games with Stockfish, find the mistakes they repeat (undefended pieces, forks, pins, missed mates, weak phases, time trouble), explain them in plain words, and give puzzles from their own positions and a weekly training plan. Use it when someone wants their chess games analysed, asks why they lose or how to improve their rating, wants puzzles or a training plan from their own games, or shares a chess.com or Lichess username or a PGN.
---

# Chess coach (GrandMind Lite)

Find the pattern across many of the player's games, then train them on it. Stockfish supplies every fact. Your job is to measure honestly, explain clearly and encourage.

This edition is instructions only, so you write the analysis code yourself. Do not download scripts from the GrandMind repository or anywhere else to replace it. The only outside software needed is Stockfish and the python-chess library.

## Ask only for what is missing

- A chess.com or Lichess username, or a PGN file. With a PGN, also ask which player they are if it isn't obvious.
- Use the 100 most recent games in the time control they play most, unless they ask for something else.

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

## Step 4: Report

Keep it short enough to read on a phone. Use this order:

1. **One-sentence diagnosis**, naming the biggest repeated mistake with its number.
2. **What you do well:** two strengths backed by data, and their best game with one move worth praising.
3. **What costs you games:** the top three weaknesses, each with a number and what it means at the board.
4. **Two or three lessons** from real positions: show the board, the move played, the better move, and why.
5. **Your plan:** three habits, and a 15-minute daily routine for one week.

Then offer puzzles.

Rules for every claim:

- State how many games it is based on. With fewer than about 50 games, call patterns early signs, not conclusions.
- Use only moves, lines and evaluations the engine returned. If you can't see why a move is bad, describe the outcome ("you lose a knight") and don't invent a reason.
- Be honest about weaknesses and specific with praise. Never mock the player.

## Step 5: Puzzles

Pick positions from the player's own mistakes using the puzzle rules in `references/method.md`.

- Give one at a time. Show the board clearly from their side, say who is to move, and name the opponent's last move.
- Don't reveal the answer or hint at the tactic until they have tried.
- Accept any move the engine rates about as good as the best one. When they are wrong, say what their move leads to and let them try again.
- After they solve it, say what they played in the real game.
- Bring back the ones they missed at the end of the session, and in later sessions if the working files are still there.

If the person prefers a page, you can make a simple interactive one with the same puzzles.

## Follow-up questions

Answer questions like "why do I lose with Black?" from the saved results, with numbers. When they return with newer games, analyse only the new ones if the earlier files still exist, and compare: what improved, what didn't, and one focus for the week.
