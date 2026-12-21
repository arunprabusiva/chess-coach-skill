# How the numbers are made

Use this when checking or rewriting `narrative.json`, so the text stays true to the data.

## Engine pass (`analyze.py`)
- Stockfish evaluates the position before every move, from White's side, at a fixed node budget (10k by default). It records the centipawn score (mates are encoded as ±(10000 − plies)) and its best move.
- **Winning chances** (0–100%) come from the Lichess formula `50 + 50·(2/(1+e^(−0.00368·cp)) − 1)`.
- **Move accuracy** is `103.17·e^(−0.0435·drop) − 3.17`, where drop is the fall in the mover's winning chances (Lichess formula). Game accuracy is the mean over the player's moves. It runs high in one-sided games.
- **Thresholds:** a blunder is a drop of 20 or more points, a mistake 10–20, an inaccuracy 5–10.
- **Phases:** opening is the first 10 moves; endgame is 6 or fewer pieces besides kings and pawns; middlegame is everything else. "Balanced" means the player's winning chances were between 20 and 80% before the move.

## Profile (`player_stats.py` -> stats.json)
| key | meaning |
|---|---|
| `phases.*.bl` / `bal_bl` | blunders per 100 moves in that phase (all positions / balanced only) |
| `clock` | blunders per 100 moves by share of starting time left |
| `loss_time_left_med` | median seconds on the player's clock at their last move in a lost game |
| `gifts` | [opponent blunders that left the player ≥60% winning, % the player answered with a 15+ point drop, per game] |
| `conv` | [games that reached ≥90% winning chances, % won] |
| `comeback` | [games that fell to ≤10%, wins, draws from there] |
| `btypes.hung` | % of the player's blunders where the engine's best reply is a capture, i.e. material was left en prise |
| `loss_after_bl` | % of analysed losses containing at least one blunder |
| `tilt` | score in games started within 30 minutes of a win, a loss, or two losses in a row |
| `hours` | score by local time of day (needs `--tz`) |
| `openings` | [family, games, score%] per colour; families group names such as "Sicilian Defense: Najdorf" under "Sicilian Defense" |
| `trend` | blunders per game and accuracy, earliest quarter against latest quarter of analysed games |
| `end_conv` | games that entered an endgame at ≥75%, % won |
| `peak`, `low` | ignore the first ~5% (max 20) of rated games, which are often provisional |

Score = (wins + ½ draws) / games.

## Card rules (`build_app.py`)
Strengths appear when the data supports them: checkmates make up at least 25% of wins; wins from lost positions reach at least 8% of such games (with at least 20 of them); conversion is at least 80%; an opening scores at least 53% over at least 20 games; on-time losses are at most 4%; the player bounces back after losses. Up to 4 are shown.

Weaknesses are ranked by severity and up to 6 are shown:
- hanging material: at least 30% of blunders;
- middlegame blunder rate at least 1.5× the opening rate;
- opponents' blunders missed at least 25% of the time;
- time trouble, or unused time;
- an opening scoring at most 42% over at least 15 games;
- conversion under 70%;
- tilt after two losses;
- a tactical blind spot: the tactic most often missed (not counting loose pieces), seen at least 15 times;
- a time-of-day gap of at least 6 points.

The top weakness sets the headline. The three habits come from the top weaknesses, and the Friday plan uses the worst openings with an advice line from `REMEDY_WHITE` / `REMEDY_BLACK`.

## Puzzles (`puzzles.py`)
Candidates come from the most recent games first, one per game per theme. Every legal move is scored with MultiPV at depth 12. A puzzle is kept only if:
- **mate:** the best move mates, and at most 2 moves mate;
- **punish / endgame:** the best move gives at least 75% winning chances, and at most 2 moves stay within 6 points of it;
- **safety / opening:** the best move is between 25 and 88%, and at most max(3, 15% of legal moves) stay within 8 points.

In every case, the move the player actually chose must fail.

## Best games (`review.py`)
Wins of 18 or more moves, not abandoned, with at least 10 of the player's moves in balanced positions. They're ranked by accuracy in balanced positions, plus a bonus for length, minus blunders and mistakes. This avoids picking games the opponent simply threw away.

Labelled picks: most accurate long game, biggest comeback, mating attack, a recent gem, a long clean win. Each of the player's moves is rechecked at depth 14 with two lines:
- `great`: the move was the engine's choice and the second-best move was 15 or more points worse;
- `brill`: the same, plus a piece worth 3 or more was left where it can be taken profitably;
- `punish`: the player immediately exploited an opponent blunder of 20 or more points;
- `mate`, `mistake`, `blunder` notes include the better move, which the app shows as a green arrow.

## Tactical blind spots (`motifs.py`, `player_stats.py`)
For every blunder, the opponent's best reply is checked for the tactic it uses. For every missed chance (an opponent blunder or a forced mate that the player didn't take), the engine's best move is checked the same way.

| motif | detected when |
|---|---|
| Loose pieces taken (`free`) | a piece (not a pawn) is captured with no defender, or by something worth less |
| Fork | the moved piece then attacks two worthwhile targets (the king, a more valuable piece, or an undefended piece), and it can't be taken for profit |
| Pin | an enemy piece becomes absolutely pinned to its king by the moved piece |
| Skewer | a bishop, rook or queen hits the king or queen with a valuable piece behind it on the same line |
| Discovered attack | moving a piece uncovers another of our sliders onto a worthwhile target |
| Back-rank / smothered / other mates | mating move patterns; mates also come from the engine's mate scores |

These are heuristics over a single move. Puzzles look at the first five plies of the engine line, so a check followed by a fork is still caught. Counts are shown per 100 analysed games.

## Monthly scorecard and check-in
- **Months:** any month with at least 15 analysed games. Each shows blunders per game, loose pieces given away per game, % of opponent blunders punished (a reply that didn't drop 15+ points), mean accuracy, and the rating at month end.
- **Check-in:** the last 30 days before the latest game, compared with the 90 days before that.

## Lessons (`lessons.py`)
- One recent example for each of the 3 tactics the player most often walks into, and the 2 they most often miss.
- The position must still have been playable (35–85% before the blunder, or ≥70% after the opponent's mistake).
- Each lesson stores the move played, the best move and its line, and the refutation line, all at depth 16. Claude's explanation must stay within those facts.

## Spaced repetition (app)
- Today's 10 puts puzzles that are due first (lowest box first), then fresh ones, mixed across themes.
- A puzzle solved on the first try, without the hint, moves up a box: it comes back after 2, 4, 8, 16, then 32 days.
- Any miss, hint or "show answer" sends it back to box 0, so it returns tomorrow.
- Each puzzle is graded once per day. A streak is consecutive days with at least one puzzle done.
