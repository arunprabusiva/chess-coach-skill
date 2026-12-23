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
- **Why each blunder happened.** See the next section. This is the heart of the diagnosis.
- **Missed chances.** Count one when the opponent's blunder left the player at 60 or more and the player's reply dropped 15 or more. Count missed checkmates separately: a forced mate in 3 or fewer that the player's move gave up, at most once per game.
- **Conversion.** Of the games that reached 90 or more, how many were won. **Comebacks.** Of the games that fell to 10 or less, how many were saved.
- **Clock,** if available. Blunder rate by share of starting time left, and time left at the end of lost games.
- **Openings.** Score by opening family and colour, only with 5 or more games. Score is wins plus half the draws, divided by games.

Don't read anything into a group with fewer than 5 examples.

## Why each blunder happened

The quick pass finds the blunders. To explain them, look again at each one, at depth 16, and keep two full lines: the best line from the position before the move, and the punishing line from the position after it. This takes well under a second for each blunder.

Follow each line for 8 half-moves, and longer while captures continue. If the engine's line stops before that, search again from where it ended. Compare the material at the end with the material before the player's move, counted from the player's side (pawn 1, knight and bishop 3, rook 5, queen 9). Call the change along the punishing line **lost** and the change along the best line **gained**.

Give each blunder the first reason that fits:

| # | Reason | Test |
|---|---|---|
| 1 | Missed a checkmate | the player had a forced mate before the move |
| 2 | Walked into checkmate | the opponent has a forced mate after it |
| 3 | Fork | lost 2 or more, and the first reply safely attacks two targets that matter: the king, a more valuable piece or an undefended piece |
| 4 | Pin or skewer | lost 2 or more, and the first reply creates a pin on a piece |
| 5 | Moved onto an attacked square | lost 2 or more, and the first reply captures the piece just moved |
| 6 | Moved the guard away | lost 2 or more, and the first reply captures a piece that the moved piece was defending |
| 7 | Ignored a threat | lost 2 or more, and the first reply captures a piece that was already attacked before the move |
| 8 | Opened a line to a piece | lost 2 or more, and the first reply captures another piece |
| 9 | Loses material in a few moves | lost 2 or more in any other way |
| 10 | Missed winning material | gained 2 or more |
| 11 | Let a pawn through | an enemy pawn reaches the seventh rank or promotes in the punishing line |
| 12 | King open to checks | 2 or more checks in the first 6 half-moves of the punishing line |
| 13 | Lost or missed a pawn | lost 1, or gained 1 |
| 14 | Position got worse | none of these |

On 40 test games this explained 85 of 88 blunders. If more than about 1 in 6 end up in the last row, check the code before writing anything.

"Missed winning material" also catches a piece they could have taken back. When the opponent's last move was a capture, say "you didn't take back", not "you missed a win".

Then group them for the player, in their words: things they **left for the opponent** (3 to 9), things they **didn't take** (1 and 10), **checkmates** they walked into (2), and **endgame slips** (11 and 13, when they come in the endgame). Lead with the largest group, unless a smaller weakness is clearly theirs alone when compared with their opponents. Say what it looks like at the board.

## Choosing lessons

Take a recent example of each of the four or five most frequent reasons that teach something. Skip "loses material in a few moves" and "position got worse", which have no single lesson. The position should still have been playable before the mistake, with chances between 35 and 85. Check it again at depth 16 or more, and keep the best line and the punishing line. Explain only what those lines show.

## Choosing puzzles

Score every legal move at depth 12 or more. Keep the position only if few moves solve it and the move played in the game fails:

- **Checkmate:** the best move forces mate, and at most 2 moves do.
- **Win something:** the best move gives 75 or more, and at most 2 moves come within 6 points of it.
- **Avoid the blunder:** the best move keeps between 25 and 88, and at most 3 moves come within 8 points of it.

Collect at least 20, and up to 60. Prefer recent games, take one puzzle per game while there are enough (missed and allowed checkmates don't count towards that limit), and favour the reasons that cost this player the most. If there are still too few, take a second one from some games, then go further back. Add "punish the mistake" puzzles from the missed chances as well, not only from blunders.

Drop any position where the move played in the game was less than 20 points worse than the best move: there is no clear lesson in it. Missed checkmates in 3 or fewer are the exception, because the player should learn to see them even when still winning. Order them from clearest to hardest, checkmates and clean wins of material first.

For each one keep the score of every legal move, so the page can answer any move the player tries. This is the slowest step: score all the moves at depth 12, and only then look deeper. When the set is final, search each puzzle's accepted moves, the next best move and the move from the game again at depth 20 or more, and replace any where an accepted move is more than 10 points below the best one.

## Best games and proud moments

For each best game, choose a win of 18 or more moves that wasn't decided by an early gift, with the highest accuracy while the player's chances were between 20 and 80. A move worth praising matches the engine's choice when the second-best move was at least 15 points worse. Pick three to five games that are good for different reasons: the cleanest, the biggest comeback, the best attack, the strongest opponent.

A proud moment is a move the player found that matched the engine's choice when every other move was at least 15 points worse, and that wasn't a simple recapture. Prefer moves that gave up material.
