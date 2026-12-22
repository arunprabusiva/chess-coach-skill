# Method

## Engine pass

- Evaluate the position before every move and the final position, about 10,000 nodes each. That is enough to find blunders below roughly 2000 Elo.
- Record the score, always from White's side, and the engine's best move. Score a forced mate as a very large value for the side giving it. Handle a finished game (checkmate, stalemate) without asking the engine.
- Use one engine process per CPU core, with one thread each.

## Winning chances

Convert centipawns to winning chances from 0 to 100 with the Lichess formula: 50 + 50 × (2 / (1 + e^(−0.00368208 × cp)) − 1), with cp limited to ±1500. Black's chances are 100 minus White's.

The **drop** of a move is the mover's chances before it minus the mover's chances after it.

| Drop | Name |
|---|---|
| 20 or more | blunder |
| 10 to 20 | mistake |
| 5 to 10 | inaccuracy |

Move accuracy is 103.1668 × e^(−0.04354 × drop) − 3.1669, limited to 0–100. chess.com uses a different formula, so the numbers won't match its site.

## What to measure

Measure the player's own moves only, unless stated.

- **Blunders per game**, and per 100 moves in each phase. Opening is the first 10 moves. Endgame is when 6 or fewer pieces remain besides kings and pawns. Everything else is middlegame.
- **How blunders are punished.** Look at the opponent's best reply and give it one label, using the first that fits:
  1. checkmate, or a forced mate score;
  2. fork: the moved piece safely attacks two targets that matter (the king, a more valuable piece, or an undefended piece);
  3. pin or skewer along a line;
  4. discovered attack;
  5. loose piece: it captures a piece, not a pawn, that is undefended or worth more than the capturer;
  6. other.

  "Other" is often the largest group, because many mistakes have no simple tactic behind them. Report its size honestly, but build the diagnosis on the largest named label.
- **Missed chances.** Count one when the opponent's blunder left the player at 60 or more and the player's reply dropped 15 or more. Label the engine's best move the same way. Count missed checkmates separately: a forced mate in 3 or fewer that the player's move gave up, at most once per game.
- **Conversion.** Of the games that reached 90 or more, how many were won. **Comebacks.** Of the games that fell to 10 or less, how many were saved.
- **Clock,** if available. Blunder rate by share of starting time left, and time left at the end of lost games.
- **Openings.** Score by opening family and colour, only with 5 or more games. Score is wins plus half the draws, divided by games.

Don't read anything into a group with fewer than 5 examples.

## Choosing lessons

Take a recent example of each of the two or three most frequent labels. The position should still have been playable before the mistake, with chances between 35 and 85. Check it again at depth 16 or more, and keep the best line and the punishing line. Explain only what those lines show.

## Choosing puzzles

Score every legal move at depth 12 or more. Keep the position only if few moves solve it and the move played in the game fails:

- **Checkmate:** the best move forces mate, and at most 2 moves do.
- **Win something:** the best move gives 75 or more, and at most 2 moves come within 6 points of it.
- **Avoid the blunder:** the best move keeps between 25 and 88, and at most 3 moves come within 8 points of it.

Prefer recent games, take one puzzle per game, and mix the three kinds.

## Best game

Choose a win of 18 or more moves that wasn't decided by an early gift, with the highest accuracy while the player's chances were between 20 and 80. A move worth praising matches the engine's choice when the second-best move was at least 15 points worse.
