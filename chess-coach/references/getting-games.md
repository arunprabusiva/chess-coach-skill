# Getting the games when the API is blocked

`fetch_games.py` needs outbound HTTPS to `api.chess.com` or `lichess.org`. Many sandboxes block those hosts. Try these routes in order and stop at the first that works.

## 1. A browser tool (if the session has one)
A browser runs on the person's machine or in a cloud browser, so it usually isn't behind the sandbox's allowlist. Saving a file through it is a download, so tell the person what will be saved (file name, source, rough size) and get their OK if your rules ask for one.

**chess.com:** open `https://api.chess.com/pub/player/USERNAME/games/archives` (it lists the months) and run this in that page with the browser's JavaScript tool:
```js
const user = 'USERNAME';
const months = (await fetch(`/pub/player/${user}/games/archives`).then(r => r.json())).archives;
const parts = [];
for (const u of months) parts.push((await fetch(new URL(u).pathname + '/pgn').then(r => r.text())).trim());
const all = parts.join('\n\n') + '\n';
const a = document.createElement('a');
a.href = URL.createObjectURL(new Blob([all], {type: 'application/x-chess-pgn'}));
a.download = `${user}_chesscom_games.pgn`; document.body.appendChild(a); a.click();
({months: months.length, games: (all.match(/^\[Event /gm) || []).length, bytes: all.length})
```
The person may see a save dialog. Ask them to save the file into a folder you can reach, or to attach it to the chat. Don't page thousands of games through tool output to rebuild the file by hand: it's slow and error-prone.

**Lichess:** open `https://lichess.org/api/games/user/USERNAME?clocks=true&opening=true` in the browser. It downloads a `.pgn` directly.

To find a chess.com username, check whether the person is signed in to chess.com in that browser: their profile link shows it. You can also just ask.

## 2. The person downloads it
Ask them to do it and attach the file. Give these exact links:
- **chess.com:** each month at `https://api.chess.com/pub/player/USERNAME/games/YYYY/MM/pgn`, with the month list at `https://api.chess.com/pub/player/USERNAME/games/archives`. Several monthly files are fine. Join them with `cat *.pgn > games.pgn`.
- **Lichess:** `https://lichess.org/api/games/user/USERNAME?clocks=true&opening=true`

## Notes
- Include clock data. Both links above include it. Without clocks, the clock section and the "time" weaknesses are skipped automatically.
- Very large accounts (10,000+ games): take the last year or two (`--since 2025-01` for chess.com, `--max 3000` for Lichess), or analyse with `--max-games`.
