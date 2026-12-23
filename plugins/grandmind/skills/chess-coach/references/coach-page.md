# The coach page

One self-contained HTML page that feels like a coach made it for this player. Aim for a finished product, not a report: seven sections with a sticky menu, real boards throughout, and practice they can come back to every day. Everything on it comes from their games. It must work well on a phone, where most people will open it.

Build it in two parts: a program that writes all the data as JSON and checks it, then the page that reads that JSON. Don't type moves, numbers or positions into the page by hand. Write the page in stages, one section at a time, so that none is rushed.

## The seven sections

**1. Overview.** Dark background, so it reads as the cover.
- **Whose report it is, first and unmistakable.** At the very top, above the headline: "Chess coach for **NAME**", with the player's username large and bold, exactly as they write it. Directly below, one line with the site, the number of games analysed, the time control and the exact dates, such as "chess.com, 95 rapid games analysed, 21 Nov 2026 to 20 Dec 2026". The number is the games the engine really checked, not the games in the file. Use the same name in the page title and at the left of the sticky menu, so it is still visible after scrolling and when the page is shared.
- One large headline with their story in two short sentences, such as "You've climbed from 472 to 898. The middlegame is where your games slip away." Say only what the numbers show.
- Rating line chart across the games covered, with the low, the peak and today marked. Leave it out if the PGN has no ratings.
- Four numbers: rating now, peak, wins, and blunders per game in the newest third of the games against the oldest third.
- Win, draw and loss bars: all games, as White, as Black.
- A coach's note of three to five sentences: what is getting better, what isn't, and what to do this week.

**2. Your game.**
- Three or four strengths and four to six weaknesses. Each has a big number, what it counts, a short title, and two sentences on what it means at the board and what to do.
- Bar charts: why your blunders happened, blunders per 100 moves by phase, blunders by time left on the clock, and score by opening as White and as Black. Colour the worst bar in each. Leave out any chart without enough data.

**3. Lessons.** Four or five, one for each of their most frequent reasons, using recent games. Each has a board with a red arrow for the move they played and a green arrow for the better move, a button that plays out what matters on the board (the opponent's reply when the move lost something, or the better line when it missed something), a title that states the lesson ("Check what's attacked before you castle"), how often this happened, and three or four sentences explaining it from the engine's lines. Give the opponent, date, move number and a link to the game if there is one.

**4. Training plan.** Seven days, one focus each, with minutes. Each day opens the matching puzzle set with one tap. Below them, three habits for every game, each tied to one of their numbers.

**5. Practice.** The heart of the page. See below.

**6. Progress.** If the games cover at least three months with 15 or more games each, show small monthly bars for blunders per game, opponent blunders punished, and accuracy, with the newest highlighted and compared with their average. Scale the bars so that a real change can be seen. With less history, compare the older half of the games with the newer half, and say that it is an early sign.

**7. Best games.** Three to five wins to replay move by move: a list to choose from, the board, back and forward buttons, arrow keys, a clickable move list, and their best moves marked with a line of explanation. Below, four to eight "moments to be proud of": boards with one arrow for a move where only one good move existed and they found it.

End with a line on what was analysed: how many games, which dates, which time control, and that Stockfish did it.

## Practice

Prepare at least 20 puzzles from 50 or more games, and up to 60. Prepare them in advance, so the page needs no engine and no chess rules. For each puzzle store:

- the position, whose move it is, and the opponent's last move
- every legal move in `e2e4` form, with its written name (`Nxe5`) and the player's winning chances after it, 0 to 100
- the accepted moves, the move they played in the game, the reason and phase, and one sentence on why the answer works, taken from the engine's line
- the opponent, the date, the move number and the link

Sets to choose from, each with its count and progress:

- **Today's 10:** puzzles due for review first, then new ones, clearest first. Fixed for the day.
- **All**
- One set for each theme that has at least 4: blunder check, punish the mistake, win material, finish them (checkmates), opening, endgame
- One filter for each frequent reason

How a puzzle behaves:

- The board is shown from the player's side with the last move highlighted. The task is one clear sentence: "You're White. Your opponent just made a mistake. Punish it." Say "punish" only when the best move gives 60% or more. Otherwise the task is to find the move that holds.
- Tap a piece, then a square. Show where the piece can go. Tapping is required; add dragging for the mouse as well.
- Right: say so, give the reason, then say what they played in the real game.
- Wrong: say what the move does ("That drops you from 82% to 30%"), take it back, and let them try again. Don't give away the answer. If it is the move from their game, say "That's what you played." A move that isn't accepted but loses less than 10 points is "playable, but there is better", and doesn't count as a miss.
- Buttons: hint (names the piece to look at), show answer, previous, next.
- Promotion makes a queen without asking.
- A missed puzzle is due again tomorrow. A solved one comes back after 2, 4, 8, 16, then 32 days. Keep this and a daily streak in the browser's storage, inside a try/catch, because storage can be blocked.

## Look

- Warm and calm: near-black brown `#1e1a17` for the overview, the menu and the footer; white and `#f3efea` for alternating sections. Light squares `#ecd9b9`, dark squares `#a9805d`. Blue `#2459e0` for buttons and good news, red `#c8372d` for what costs them, green `#2d7d4f` for the better move. Support dark mode with the same family of colours.
- Large bold headings in a clean sans-serif, text at least 16px, plenty of space. Numbers are big; their labels are small.
- Boards are square, and nearly the full width of a phone. Put rank and file letters small in the corners of the squares.
- Draw the pieces with the solid characters ♚♛♜♝♞♟ for both sides, each followed by U+FE0E so that phones don't turn them into emoji. White's pieces are white with a dark outline; Black's are nearly black.
- Draw arrows with SVG over the board, from the centre of one square to the centre of the other.
- Plain words. Explain a chess term the first time. Use winning chances from 0 to 100% rather than raw engine scores.

## Test it before delivering

Check the data with python-chess, not by eye:

- every position loads, and in a puzzle it is the player's turn
- the stored moves are exactly the legal moves, every accepted move is one of them, and the move from the game is not accepted
- every line and replay can be played from its position
- every number written in a sentence comes from the results, filled in by code

Then check the page. If a browser is available, open it at 390 and 1200 pixels wide with no errors in the console. Solve a puzzle, play a wrong move, switch sets, show a lesson's reply, replay a best game, and look at screenshots of every section. The first screen must show the player's name, the number of games and the dates. Fix what is broken, cramped or empty, including buttons that wrap onto a second line on a phone. If none is available, reread the click handling carefully and say that you couldn't test it in a browser.
