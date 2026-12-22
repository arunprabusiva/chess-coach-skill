# Getting the games

Both sites publish games without a login. Send a short descriptive User-Agent, make one request at a time, and stop once you have enough games.

## chess.com

- Month list: `https://api.chess.com/pub/player/USERNAME/games/archives`
- One month as PGN: add `/pgn` to a month address from that list.
- Start with the newest month and go back until you have enough games in the main time control.

## Lichess

- `https://lichess.org/api/games/user/USERNAME?max=100&clocks=true&opening=true` returns PGN, newest first.
- Add `&perfType=rapid` (or `blitz`, `bullet`, `classical`) to get one time control.

## If the site is blocked

Give the person the matching address above with their username filled in, and ask them to open it and attach the file. Several monthly files are fine.

## Reading the PGN

- Match the username without regard to upper or lower case.
- chess.com puts the opening name at the end of the `ECOUrl` header. Lichess uses `Opening`.
- `TimeControl` is seconds plus increment, such as `600` or `180+2`. Estimate the length as base plus 40 times the increment: under 3 minutes is bullet, under 10 blitz, under 30 rapid, longer is classical.
- Clock times are in the move comments as `[%clk 0:09:58]`.
