# The coach page

One self-contained HTML page. Everything on it comes from this player's games. It should feel like a coach made it for them, and it must work well on a phone, where most people will open it.

## What goes on it, in order

1. **The diagnosis.** One large sentence in plain words, such as "You walk past pieces you could take." It says only what the numbers show: naming one weakness doesn't mean everything else is fine. Below it, the number behind it and what the page covers (games, dates, time control).
2. **Start here.** Puzzle 1, playable straight away, near the top. Make it the clearest one: a checkmate or a clean win of a piece. Don't make them scroll past statistics to reach it.
3. **Where your games go wrong.** A simple bar for each reason that has at least 3 examples, largest first, with its count. Say what the top one looks like at the board. No more than 6 bars.
4. **Three lessons.** Each has a board they can step through: the position, the move they played, how it was punished, then the better move. Two or three sentences each, explaining only what the lines show. Name the opponent, the date and the move number.
5. **What you do well.** Two strengths with numbers, and the best game with its best move shown on a board.
6. **Your week.** Three habits, then seven days. Each day names puzzles on this page by number, plus one thing to watch for in that day's games.

Leave out anything you can't fill with real data.

## Puzzles

Prepare them in advance so the page needs no engine and no chess rules. For each puzzle store:

- the position, whose move it is, and the opponent's last move to highlight
- every legal move in `e2e4` form, with its written name (`Nxe5`) and the player's winning chances after it, 0 to 100
- the accepted moves, the move they played in the game, and one sentence on why the answer works, taken from the engine's line
- the opponent, the date and the move number

How it behaves:

- Show the board from the player's side, with the opponent's last move highlighted and "White to move" or "Black to move" above it.
- Tap a piece, then a square. Show where the piece can go. Dragging is a bonus; tapping is required.
- Right: say so, show the reason, then say what they played in the real game. Offer the next puzzle.
- Wrong: say what the move does to their chances ("That drops you from 82% to 30%"), take it back, and let them try again. Don't give away the answer.
- If the move is the one from their game, say so: "That's what you played."
- Offer "Show me" after one wrong try.
- Promotion makes a queen without asking.
- Show progress as solved out of total. Save it in the browser if possible, inside a try/catch, because storage can be blocked. Missed puzzles come back at the end.

## Look

- Lead with the boards. Large, square, and nearly the full width of a phone.
- Light squares `#ecd9b9`, dark squares `#a9805d`. Choose one strong colour of your own for buttons and highlights.
- Draw the pieces with the solid chess characters ♚♛♜♝♞♟ for both sides, each followed by U+FE0E so that phones don't turn them into emoji. Make White's pieces white with a dark outline, and Black's nearly black.
- Text at least 16px, with good contrast in light and dark mode. Few boxes, no decoration, no long paragraphs.
- Plain words. Explain a chess term the first time, and don't show raw engine scores without saying what they mean.

## Test it before delivering

Check the data with python-chess, not by eye:

- every position loads, and it is the player's turn in it
- every legal move is in the list, every accepted move is one of them, and the move from the game is not accepted
- every line in the lessons can be played from its position

Then check the page. If a browser is available, open it at 390 pixels wide, solve one puzzle, play one wrong move, step through a lesson, and look at a screenshot. Fix what is broken or cramped. If none is available, reread the click handling carefully and say that you couldn't test it in a browser.
