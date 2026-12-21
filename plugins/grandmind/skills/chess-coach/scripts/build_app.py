#!/usr/bin/env python3
"""Step 5: write the coaching text and build the self-contained app -> work/coach.html

The text (headline, strengths, weaknesses, plan, habits...) is generated from stats.json by
rules and saved to work/narrative.json. Read it, edit anything that sounds off, and rerun this
script: an existing narrative.json is reused unless you pass --regen.

Usage: python build_app.py --out work/ [--name "Arun"] [--regen] [--template ../assets/coach_template.html]
"""
import argparse, datetime, json, os, re
from lib import load, fmtdate
from motifs import LABEL as MOTIF_LABEL, SINGULAR

HERE = os.path.dirname(os.path.abspath(__file__))

# Simple, solid answers to openings that keep beating a club player (opponent's opening -> advice)
REMEDY_BLACK = [("queen's gambit", "the Queen's Gambit Declined setup: ...e6, ...Nf6, ...Be7 and ...O-O"),
    ("london", "an early ...c5 and ...Qb6, hitting b2"), ("italian", "the Two Knights (3...Nf6) or a calm ...Bc5, ...d6 setup"),
    ("ruy lopez", "3...a6 with ...Nf6, ...Be7 and ...O-O"), ("spanish", "3...a6 with ...Nf6, ...Be7 and ...O-O"),
    ("scotch", "4...Nf6 or 4...Bc5, developing fast"), ("vienna", "2...Nf6 and ...d5 at the right moment"),
    ("king's gambit", "2...exf4 3.Nf3 d5, giving the pawn back for fast development"),
    ("english", "1...e5 with ...Nf6, ...Nc6 and ...Bb4 or ...Bc5"), ("center game", "2...exd4 3.Qxd4 Nc6, gaining time on the queen"),
    ("danish", "declining it with 2...d5"), ("bishop's opening", "2...Nf6 and an early ...d5"),
    ("réti", "a solid ...d5, ...Nf6, ...e6 setup"), ("zukertort", "a solid ...d5, ...Nf6, ...e6 setup"),
    ("queen's pawn", "a solid ...d5, ...Nf6, ...e6, ...Be7 setup"), ("indian game", "a solid ...d5, ...Nf6, ...e6, ...Be7 setup")]
REMEDY_WHITE = [("caro", "the Advance Variation (3.e5)"), ("sicilian", "the Alapin (2.c3), aiming for d4"),
    ("french", "the Advance Variation (3.e5)"), ("scandinavian", "2.exd5 Qxd5 3.Nc3, gaining time on the queen"),
    ("pirc", "a simple Nc3, Be3, Qd2 and f3 setup"), ("modern", "a simple Nc3, Be3, Qd2 and f3 setup"),
    ("alekhine", "2.e5 Nd5 3.d4 d6 4.Nf3, simple development"), ("philidor", "3.d4 with quick Nc3, Bc4 and O-O"),
    ("petrov", "3.Nxe5 d6 4.Nf3 Nxe4 5.d4 and calm development"), ("russian", "3.Nxe5 d6 4.Nf3 Nxe4 5.d4 and calm development"),
    ("dutch", "a quick g3, Bg2 and Nf3"), ("king's indian", "a classical Nc3, e4, Nf3 and Be2 setup"),
    ("nimzowitsch defense", "2.Nf3 with d4 and Nc3, grabbing the centre"), ("owen", "d4, Bd3 and Nf3, keeping the centre"),
    ("st. george", "d4, Nf3 and c3, keeping the centre"), ("queen's gambit", "simple development with Nc3, Bg5, e3 and Nf3"),
    ("slav", "3.Nf3 Nf6 4.e3, keeping it solid"), ("grünfeld", "the Exchange Variation (4.cxd5 Nxd5 5.e4)")]

def remedy(name, table):
    n = name.lower().replace("-", " ").replace("caro kann", "caro")
    for k, v in table:
        if k in n:
            return v
    return "one simple setup learned properly (search for a beginner's guide to it on Lichess or chess.com)"

HOURS = {"morning": "Morning (6 am–12 pm)", "afternoon": "Afternoon (12–6 pm)", "evening": "Evening (6–10 pm)", "night": "Night (10 pm–6 am)"}

def mmss(sec):
    sec = int(sec); return f"{sec // 60}:{sec % 60:02d}"

def default_note(S):
    c = S.get("checkin") or {}; r, b = c.get("recent"), c.get("before")
    if not r:
        return dict(title="Coach's note", text="")
    head = f"Coach's note · {fmtdate(r['lastd'])}"
    if not b:
        return dict(title=head, text=f"In your last {r['n']} games you averaged {r['bl']:.1f} blunders a game. Start with Today's 10 and the Blunder check set.")
    parts = [f"Over the last 30 days ({r['n']} games) you averaged {r['bl']:.2f} blunders a game"]
    d = r["bl"] - b["bl"]
    parts[0] += (f", down from {b['bl']:.2f} in the three months before. Good progress." if d <= -0.1 else
                 f", up from {b['bl']:.2f} in the three months before." if d >= 0.1 else f", about the same as the three months before ({b['bl']:.2f}).")
    good, bad = [], []
    if r["free"] - b["free"] <= -0.03: good.append(f"you gave away fewer loose pieces ({r['free']:.2f} a game, down from {b['free']:.2f})")
    elif r["free"] - b["free"] >= 0.03: bad.append(f"you gave away more loose pieces ({r['free']:.2f} a game, up from {b['free']:.2f})")
    if r.get("punish") is not None and b.get("punish") is not None:
        if r["punish"] - b["punish"] >= 3: good.append(f"you punished more of their mistakes ({r['punish']:.0f}%, up from {b['punish']:.0f}%)")
        elif r["punish"] - b["punish"] <= -1.5: bad.append(f"you punished fewer of their mistakes ({r['punish']:.0f}%, down from {b['punish']:.0f}%)")
    if good: parts.append("On the plus side, " + " and ".join(good) + ".")
    if bad: parts.append(("But " if good else "") + " and ".join(bad) + ".")
    focus = "the Punish the blunder set" if any("punished" in x for x in bad) else "the Blunder check set"
    parts.append(f"This week's focus: Today's 10 every day, plus {focus}.")
    return dict(title=head, text=" ".join(parts))

def narrative(S, P, B, M, name):
    cat = S["category"]; G_n = S["n_cat"]; W = S["rec"]["all"]["W"]; ends = S["ends"]; base = S["base"]
    ph = S["phases"]; hung = S["btypes"].get("hung", 0); gifts_n, gift_miss, gifts_pg = S["gifts"]
    conv_n, conv = S["conv"]; cb_n, cb_w, cb_d = S["comeback"]; tr = S["trend"]
    clock = S["clock"]; ops = S["openings"]; tilt = S["tilt"]; H = S["hours"]
    mates = ends["W"].get("checkmate", 0)

    # ----- strengths (only those the data supports) -----
    st = []
    if W and mates / W >= 0.25:
        st.append(dict(id="mates", k=str(mates), kl=f"wins by checkmate, {100 * mates / W:.0f}% of all your wins", t="You go for the king",
                       b="You don't wait for resignations: you hunt the king and finish the job. Keep learning mating patterns, because they turn your attacks into points.", short="you go for the king"))
    if cb_n >= 20 and cb_w >= max(5, 0.08 * cb_n):
        st.append(dict(id="comeback", k=str(cb_w), kl="wins from positions the engine rated as lost (under 10% winning chances)", t="You never give up",
                       b=f"{cb_n:,} games reached a lost-looking position, and you still won {cb_w} and drew {cb_d}. Opponents crack under pressure, so keep setting them problems.", short="you never give up"))
    if conv_n >= 20 and conv >= 80:
        ec = S["end_conv"]
        st.append(dict(id="conv", k=f"{conv:.0f}%", kl="of clearly winning positions went on to become wins", t="You finish what you start",
                       b="Once you're well ahead, you usually bring it home." + (f" Endgames you entered with a clear advantage became wins {ec[1]:.0f}% of the time." if ec[0] >= 20 else ""), short="you convert winning positions"))
    best_op = []
    for col, label in [("black", "as Black"), ("white", "as White")]:
        good = [o for o in ops[col] if o[1] >= max(20, 0.03 * G_n) and o[2] >= 53]
        if good:
            o = max(good, key=lambda x: (x[2] - 50) * x[1] ** 0.5); best_op.append((col, label, o))
    if best_op:
        col, label, o = best_op[0]; extra = ""
        if len(best_op) > 1:
            c2, l2, o2 = best_op[1]; extra = f" {l2[0].upper() + l2[1:]}, the {o2[0]} also works for you ({o2[2]:.0f}% in {o2[1]} games)."
        st.append(dict(id="opening", k=f"{o[2]:.0f}%", kl=f"your score in the {o[0]} {label} ({o[1]} games)", t=f"The {o[0]} is your weapon",
                       b="Keep playing it and learn its typical plans a little deeper." + extra, short=f"your {o[0]} works"))
    if S["loss_on_time_pct"] <= 4 and sum(ends["L"].values()) >= 30:
        st.append(dict(id="clock", k=f"{S['loss_on_time_pct']:.0f}%", kl="of your losses come from running out of time", t="You manage your clock",
                       b="Flagging is rarely your problem, so you can afford to spend a little more time on the critical moves.", short="you manage your clock"))
    if tilt["after_loss"][0] >= 40 and tilt["after_loss"][1] >= tilt["overall"] - 1:
        st.append(dict(id="tilt", k=f"{tilt['after_loss'][1]:.0f}%", kl="your score in games played right after a loss", t="You bounce back",
                       b="A loss doesn't knock you off balance: you play the next game just as well. That's a real competitive strength.", short="you bounce back after losses"))
    if not st:
        st.append(dict(id="volume", k=f"{G_n:,}", kl=f"{cat} games played", t="You put in the games",
                       b="Experience is the base everything else is built on. Now let's make every game count.", short="you play a lot"))
    st = st[:4]

    # ----- weaknesses, scored by severity -----
    wk = []
    if hung >= 30:
        wk.append((hung, dict(id="hung", k=f"{hung:.0f}%", kl="of your blunders leave material for free: the best reply simply takes it", t="Pieces left hanging",
                              b="Many lost games aren't outplayed. A piece is left undefended, or a defender walks away. A two-second check before every move catches most of these.",
                              head="Pieces left hanging are what's holding you back.")))
    o_bl, m_bl, e_bl = ph["open"]["bal_bl"], ph["mid"]["bal_bl"], ph["end"]["bal_bl"]
    if ph["mid"]["bal_n"] >= 200 and m_bl >= 1.5 * max(o_bl, 0.5):
        wk.append((40 + 5 * m_bl / max(o_bl, 0.5), dict(id="middle", k=f"{m_bl:.1f}", kl=f"blunders per 100 moves in balanced middlegames, against {o_bl:.1f} in the opening",
                   t="The middlegame is where games slip away", b=f"Once the pieces are out and the position is roughly level, your blunder rate is {m_bl / max(o_bl, 0.5):.1f} times higher. That's exactly where to slow down.",
                   head="The middlegame is where your games slip away.")))
    elif ph["open"]["bal_n"] >= 200 and o_bl >= max(m_bl, e_bl) and o_bl >= 4:
        wk.append((45, dict(id="openbl", k=f"{o_bl:.1f}", kl="blunders per 100 moves in the first 10 moves", t="Early blunders",
                            b="Too many games go wrong before move 10. Develop pieces, castle, and check every capture before you make it.",
                            head="Early blunders are what's holding you back.")))
    if gifts_n >= 30 and gift_miss >= 25:
        wk.append((gift_miss + 5, dict(id="gifts", k=f"{gift_miss:.0f}%", kl="of your opponents' blunders went unpunished", t="Gifts left on the table",
                   b=f"Your opponents blundered {gifts_n:,} times in these games, about {gifts_pg:.1f} times a game. You let {gift_miss:.0f}% of them go. When they play a surprising move, look at captures and checks first.",
                   head="Missed chances are what's holding you back.")))
    hi, lo_ = clock.get("over 2/3", [0, 0])[1], clock.get("under 10%", [0, 0])
    trouble = (lo_[0] >= 200 and lo_[1] >= 1.4 * max(hi, 1)) or S["loss_on_time_pct"] >= 12
    if trouble:
        wk.append((35 + S["loss_on_time_pct"], dict(id="trouble", k=f"{S['loss_on_time_pct']:.0f}%", kl="of your losses are on time" if S["loss_on_time_pct"] >= 12 else "more blunders when you're short of time",
                   t="The clock catches you", b=f"With under 10% of your time left you blunder {lo_[1]:.1f} times per 100 moves, against {hi:.1f} early on. Play your opening moves faster and save time for the middlegame.",
                   head="The clock is what's holding you back.")))
    elif S.get("loss_time_left_med") and S["loss_time_left_med"] >= 0.4 * base:
        wk.append((30 + S["loss_much_time_left"] / 4, dict(id="unused", k=mmss(S["loss_time_left_med"]), kl="typical time still on your clock when you lose", t="Time you never used",
                   b=f"{S['loss_much_time_left']:.0f}% of your losses end with half your time unused, and you blunder just as often with plenty of time as in time trouble. Spend 10 to 15 extra seconds on sharp middlegame moves.",
                   head="Unused time on your clock is your biggest untapped resource.")))
    worst = {}
    for col in ("black", "white"):
        bad = [o for o in ops[col] if o[1] >= max(15, 0.01 * G_n) and o[2] <= 42]
        if bad: worst[col] = min(bad, key=lambda x: x[2] - 0.05 * x[1])
    if worst:
        cols = sorted(worst, key=lambda c: worst[c][2]); c0 = cols[0]; o0 = worst[c0]
        b = f"Learn one solid answer: as {c0.title()}, try {remedy(o0[0], REMEDY_BLACK if c0 == 'black' else REMEDY_WHITE)}."
        if len(cols) > 1:
            o1 = worst[cols[1]]; b = (f"As {cols[1].title()} you score just {o1[2]:.0f}% against the {o1[0]} ({o1[1]} games). "
                                      "One simple, solid plan against each (see Friday's session) will win back easy points.")
        wk.append((60 - o0[2], dict(id="openings", k=f"{o0[2]:.0f}%", kl=f"your score against the {o0[0]} as {c0.title()} ({o0[1]} games)",
                   t="Two openings that beat you" if len(cols) > 1 else "One opening keeps beating you", b=b, head="Your openings are costing you points.")))
    if conv_n >= 20 and conv < 70:
        wk.append((70 - conv + 20, dict(id="convw", k=f"{conv:.0f}%", kl="of clearly winning positions became wins", t="Winning positions slip away",
                   b="When you're well ahead, trade pieces, keep everything defended and stop looking for brilliancies. Boring is winning.",
                   head="Winning positions slipping away are what's holding you back.")))
    if tilt["after_2loss"][0] >= 40 and tilt["after_2loss"][1] <= tilt["overall"] - 6:
        wk.append((25, dict(id="tilt", k=f"{tilt['after_2loss'][1]:.0f}%", kl=f"your score after two losses in a row, against {tilt['overall']:.0f}% overall", t="Losing streaks snowball",
                   b="After two losses in a row your results drop. Take a break: a walk or a few puzzles before the next rated game.", head="Losing streaks are what's holding you back.")))
    bs = S.get("blindspots", {})
    miss_top = next(((k, v) for k, v in bs.get("missed", {}).items() if k not in ("free", "promotion")), None)
    if miss_top and miss_top[1] >= 15:
        k, v = miss_top; lab = "Checkmates" if k == "mate" else MOTIF_LABEL[k]
        wk.append((28 + min(10, v / 20), dict(id="blind", k=str(v), kl=f"times {SINGULAR[k]} was there for you and you missed it",
                   t=f"Blind spot: {lab.lower()}", b=f"Of all the tactics you miss, {lab.lower()} cost you the most. The '{lab}' filter in Practice drills exactly these.", head=None)))
    if S["tz_known"]:
        hs = {k: v for k, v in H.items() if v[0] >= 80}
        if len(hs) >= 2:
            bk = max(hs, key=lambda k: hs[k][1]); wk_ = min(hs, key=lambda k: hs[k][1])
            if hs[bk][1] - hs[wk_][1] >= 6:
                wk.append((15, dict(id="hours", k=f"{hs[wk_][1]:.0f}%", kl=f"your score in {wk_} games, against {hs[bk][1]:.0f}% in the {bk}", t=f"{wk_.title()} games cost you",
                           b=f"You play {hs[wk_][0]:,} of your games in the {wk_}. If you're tired, solve puzzles instead of playing rated games, and save serious games for the {bk}.",
                           head=None, best=bk)))
    wk.sort(key=lambda x: -x[0]); weak = [w for _, w in wk][:6]
    if not weak:
        weak = [dict(id="general", k=f"{S['bl_per_game']:.1f}", kl="blunders per game", t="Blunders still decide games",
                     b="Even small reductions in blunders gain rating quickly. The blunder-check habit below is the fastest win.", head="Blunders are what's holding you back.")]
    ids = [w["id"] for w in weak]

    # ----- headline / dek / kpis -----
    if S.get("rating"):
        now, (pk, pkd, pki), (lo, lod, loi) = S["now"], S["peak"], S["low"]
        prog = f"You've climbed from {lo} to {pk}." if pk - lo >= 100 and loi < pki else f"You're rated {now} in {cat}."
    else:
        prog = f"{G_n:,} {cat} games, checked move by move."
    head = next((w["head"] for w in weak if w.get("head")), "Blunders are what's holding you back.")
    shorts = [s["short"] for s in st[:2]]
    dek = (f"Stockfish checked all {S['n_moves']:,} of your moves in {S['n_an']:,} {cat} games. "
           + (f"{shorts[0][0].upper() + shorts[0][1:]}" + (f" and {shorts[1]}" if len(shorts) > 1 else "") + ". ")
           + f"What costs you games: {S['loss_after_bl']:.0f}% of your losses contain at least one blunder"
           + (f", and {hung:.0f}% of your blunders hand over material for free." if hung >= 30 else "."))
    kpi = []
    if S.get("rating"):
        kpi.append(dict(v=str(now), l=f"{cat} rating today" + (f", {now - lo} above your low of {lo} ({fmtdate(lod)[-8:]})" if now - lo >= 30 else ""), up=now > lo + 30))
        kpi.append(dict(v=str(pk), l=f"your peak so far, on {fmtdate(pkd)}"))
    kpi.append(dict(v=f"{W:,}", l=f"{cat} games won"))
    (e0, e1, ebl, _), (l0, l1, lbl, _) = tr["early"], tr["late"]
    kpi.append(dict(v=f"{lbl:.1f}", l=f"blunders per game in your latest games" + (f", down from {ebl:.1f} earlier" if lbl < ebl - 0.1 else f" (earlier: {ebl:.1f})"), up=lbl < ebl - 0.1))

    # ----- plan -----
    fast = cat in ("bullet", "blitz")
    slow = ("Play three rapid games (15+10 is ideal). Slower games are where new habits stick. Before each move, say 'checks, captures, threats'."
            if fast else "Play three rated games. From move 10 on, take at least 10 seconds per move and say 'checks, captures, threats' before you move.")
    if "openings" in ids:
        parts = [f"as {c.title()} against the {worst[c][0]}, try {remedy(worst[c][0], REMEDY_BLACK if c == 'black' else REMEDY_WHITE)}" for c in sorted(worst, key=lambda c: worst[c][2])]
        fri = "Learn one solid answer: " + "; ".join(parts) + ". Then solve the Opening alarm set."
    else:
        fri = "Pick the opening you play most and learn its first 8 moves and main plans properly. Then solve the Opening alarm set."
    hours_w = next((w for w in weak if w["id"] == "hours"), None)
    sat = "Solve the Endgame set" + (f", then play one rated game in the {hours_w['best']}, your strongest time of day." if hours_w else ", then play out one won endgame against the computer until you can win it every time.")
    al = [k for k in bs.get("allowed", {}) if k != "promotion"]; ms_ = [k for k in bs.get("missed", {}) if k not in ("promotion",)]
    mon_extra = f" Your blunders are most often punished by {MOTIF_LABEL[al[0]].lower()}" + (f", then {MOTIF_LABEL[al[1]].lower()}." if len(al) > 1 else ".") if al else ""
    tue_extra = f" The tactics you miss most: {MOTIF_LABEL[ms_[0]].lower()}" + (f" and {MOTIF_LABEL[ms_[1]].lower()}." if len(ms_) > 1 else ".") if ms_ else ""
    week = [dict(day="Monday", t="Blunder check", m="20 minutes", b="Solve the Blunder check set. Before each move, ask what their last move attacks and whether every one of your pieces is defended." + mon_extra, theme="safety"),
            dict(day="Tuesday", t="Punish the blunder", m="20 minutes", b=f"Your opponents hand you about {gifts_pg:.1f} blunders a game. Solve the Punish set: captures and checks first, every time." + tue_extra, theme="punish"),
            dict(day="Wednesday", t="Three slow games", m="45 minutes", b=slow, link="https://lichess.org" if "lichess" in S["sites"] and "chess.com" not in S["sites"] else "https://www.chess.com/play/online", linkText="Play a game"),
            dict(day="Thursday", t="Checkmate patterns", m="15 minutes", b="Solve the Finish them set: mates you missed in your own games. Then do 10 minutes of mate-in-2 puzzles.", theme="mate"),
            dict(day="Friday", t="Opening repair", m="20 minutes", b=fri, theme="opening"),
            dict(day="Saturday", t="Endgame technique", m="20 minutes", b=sat, theme="endgame"),
            dict(day="Sunday", t="Review one loss", m="15 minutes", b="Open your latest loss, find your first blunder, and ask which of the three habits below would have caught it.")]
    HAB = {"hung": dict(t="Check before you move", b=f"What does their last move attack? Is every piece of mine defended? {hung:.0f}% of your blunders fail this test."),
           "gifts": dict(t="When they blunder, stop", b=f"A surprising move is often a mistake. Look at captures and checks before your own plan. You miss {gift_miss:.0f}% of these gifts."),
           "unused": dict(t="Spend your clock in the middlegame", b=f"You usually finish a lost game with about {mmss(S.get('loss_time_left_med', 0))} left. Use it on the moves that matter."),
           "trouble": dict(t="Bank time in the opening", b="Play the moves you know quickly, so you have time when the position gets sharp."),
           "tilt": dict(t="Two losses, then a break", b="Your results drop after two losses in a row. Stop, stretch, solve a few puzzles."),
           "convw": dict(t="When winning, simplify", b="Trade pieces, defend everything, and push your extra material home."),
           "middle": dict(t="Slow down when it's level", b="Balanced middlegames are where you blunder most. That's where your thinking time belongs."),
           "openings": dict(t="Know your first 8 moves", b="One solid setup against each opening that troubles you is worth more than ten new traps.")}
    pref = ["hung", "gifts", "unused", "trouble", "openings", "tilt", "convw"] + ([] if "unused" in ids else ["middle"])
    rules = [HAB[i] for i in pref if i in ids][:3]
    for d in ("hung", "gifts", "middle"):
        if len(rules) >= 3: break
        if HAB[d] not in rules: rules.append(HAB[d])

    title = f"{name}'s chess coach" if name else f"{S['user']}'s chess coach"
    sites = " and ".join(S["sites"]).replace("other", "your PGN")
    return dict(
        title=title, headline=f"{prog} {head}", dek=dek, kpi=kpi,
        chartCap=f"{cat.title()} rating, game by game",
        styleTitle=f"What your {G_n:,} {cat} games say about you",
        styleLede="Here's what stands out once every move is checked. Winning chances are the engine's estimate of how likely you are to win a position, from 0 to 100%.",
        strengths=[{k: v for k, v in s.items() if k in ("k", "kl", "t", "b")} for s in st],
        weak=[{k: v for k, v in w.items() if k in ("k", "kl", "t", "b")} for w in weak],
        clockNote=("Your blunder rate jumps when you're short of time, so manage the clock earlier in the game." if trouble
                   else "About the same at every clock reading. Your blunders come from threats you didn't see, not from time trouble."),
        plan=dict(lede="Start every day with Today's 10 in Practice (about 10 minutes): puzzles you got wrong come back until they stick. Then one focus session a day, each aimed at something the engine found in your games.",
                  week=week, rules=rules),
        themes=[dict(id="safety", name="Blunder check", desc="Middlegame positions where you blundered in the game. Find a move that keeps everything safe."),
                dict(id="punish", name="Punish the blunder", desc="Your opponent had just blundered. Find the move that makes them pay."),
                dict(id="mate", name="Finish them", desc="You had a forced checkmate here and missed it in the game."),
                dict(id="opening", name="Opening alarm", desc="Mistakes from the first 10 moves of your games."),
                dict(id="endgame", name="Endgame technique", desc="You were winning this endgame. Find the move that keeps the win.")],
        note=default_note(S),
        lessLede="The moments that teach the most: one example for each tactic you most often walk into or miss, from your recent games. Red is the move you played, green the better one.",
        progLede="The habits your training targets, month by month (months with at least 15 analysed games; the blue bar is the latest). Refresh the coach every week or two to see whether they move.",
        progNote="Lower is better for blunders and loose pieces; higher is better for punishing mistakes and accuracy.",
        lessons={},
        pracLede=f"{len(P)} positions from your own games, most recent first. Tap a piece, then the square to move it to. If your move isn't right you'll see why, and your progress is saved in this browser.",
        bestLede=f"You've won {W:,} {cat} games. These {len(B)} are the ones where you played your best chess: tense positions, very few mistakes, and some genuinely lovely moves. ! marks an only move you found, # a checkmate, ? a slip.",
        foot=(f"Engine analysis by Stockfish of {S['n_an']:,} {cat} games by {S['user']} on {sites}, played {fmtdate(S['an_first'])} to {fmtdate(S['last'])}; "
              f"ratings, results and openings cover all {S['n_cat']:,} {cat} games since {fmtdate(S['first'])}. "
              "Winning chances and accuracy use the same formula as Lichess; a blunder is a move that drops your winning chances by 20 points or more. "
              "Practice progress is saved in this browser only."))

CREDIT = "Made with GrandMind, a free chess coach for Claude: github.com/arunprabusiva/chess-coach-skill"

def data_part(S, P, B, M):
    cat = S["category"]
    D = dict(who=dict(user=S["user"], games=S["n_all"], site=" / ".join(x for x in S["sites"] if x != "other") or "PGN",
                      first=fmtdate(S["first"])[-8:], last=fmtdate(S["last"])), record=S["rec"])
    if S.get("rating"):
        (pk, _, pki), (lo, _, loi) = S["peak"], S["low"]
        D["rating"] = S["rating"]; D["ratingFrom"] = fmtdate(S["rating"][0][0].replace("-", "."))[-8:]
        D["rmarks"] = [dict(i=loi, elo=lo, label=f"Low {lo}", c="#e07b6e", dy=1), dict(i=pki, elo=pk, label=f"Peak {pk}", c="#9fc0ff", dy=-1),
                       dict(i=len(S["rating"]) - 1, elo=S["now"], label=f"Now {S['now']}", c="#f4ece2", dy=1)]
    else:
        D["rating"] = []; D["rmarks"] = []
    ph = S["phases"]
    D["phases"] = [dict(l="Opening (moves 1–10)", bl=round(ph["open"]["bl"], 1)), dict(l="Middlegame", bl=round(ph["mid"]["bl"], 1)), dict(l="Endgame", bl=round(ph["end"]["bl"], 1))]
    lab = {"over 2/3": "Over 2/3 of your time left", "1/3 to 2/3": "1/3 to 2/3 left", "10% to 1/3": "10% to 1/3 left", "under 10%": "Under 10% left"}
    D["clock"] = [dict(l=lab[k], bl=round(S["clock"][k][1], 1)) for k in lab if k in S["clock"]]
    def opl(col):
        a = S["openings"][col]; top = a[:7]; extra = [o for o in a[7:] if o[2] < 35 or o[2] > 65][:3]
        return [dict(name=n, n=c, score=round(s)) for n, c, s in top + extra]
    D["openings"] = dict(white=opl("white"), black=opl("black"))
    order = {"safety": 0, "punish": 1, "mate": 2, "opening": 3, "endgame": 4}
    D["puzzles"] = sorted(P, key=lambda p: order.get(p["th"], 9)); D["best"] = B; D["moments"] = M
    bs = S.get("blindspots")
    if bs:
        per = bs["per100"]
        D["blind"] = {k: [dict(k=m, l=MOTIF_LABEL[m], n=n, p=round(n * per, 1)) for m, n in bs[k].items() if m != "promotion"][:7] for k in ("allowed", "missed")}
    D["months"] = S.get("months", [])
    D["motifLabels"] = {k: ("Checkmates" if k == "mate" else "Loose pieces" if k == "free" else v) for k, v in MOTIF_LABEL.items()}
    return D

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="work"); ap.add_argument("--name", help="player's first name for the title")
    ap.add_argument("--regen", action="store_true", help="regenerate narrative.json from the stats")
    ap.add_argument("--template", default=os.path.join(HERE, "..", "assets", "coach_template.html"))
    ap.add_argument("--html", default=None, help="output file (default: <out>/coach.html)")
    a = ap.parse_args()
    S = load(os.path.join(a.out, "stats.json"))
    P = load(os.path.join(a.out, "puzzles.json")) if os.path.exists(os.path.join(a.out, "puzzles.json")) else []
    B = load(os.path.join(a.out, "best.json")) if os.path.exists(os.path.join(a.out, "best.json")) else []
    M = load(os.path.join(a.out, "moments.json")) if os.path.exists(os.path.join(a.out, "moments.json")) else []
    npath = os.path.join(a.out, "narrative.json")
    if os.path.exists(npath) and not a.regen:
        N = load(npath)
    else:
        N = narrative(S, P, B, M, a.name)
        with open(npath, "w") as f: json.dump(N, f, ensure_ascii=False, indent=1)
    N.pop("ratingFrom", None)   # derived from data, never from the editable text
    D = data_part(S, P, B, M); D.update(N)
    if CREDIT not in D.get("foot", ""):   # keep the credit even when narrative.json was edited or is older
        D["foot"] = (D.get("foot", "").rstrip() + " " + CREDIT).strip()
    dpath = os.path.join(a.out, "drills.json")
    if os.path.exists(dpath):
        for dr in load(dpath):
            if dr["puzzles"]:
                D["themes"] = [t for t in D["themes"] if t["id"] != dr["theme"]["id"]] + [dr["theme"]]
                D["puzzles"] = D["puzzles"] + dr["puzzles"]
    lpath = os.path.join(a.out, "lessons.json")
    L = load(lpath) if os.path.exists(lpath) else []
    texts = N.get("lessons") or {}
    for l in L:
        if l["id"] in texts:
            l["title"] = texts[l["id"]].get("title", l["title"]); l["text"] = texts[l["id"]].get("text", l["text"])
    ML = D.get("motifLabels", {})
    for l in L:
        l["label"] = ML.get(l["motif"], l["label"])
    D["lessons"] = L
    n_all = len(D["puzzles"])
    if D.get("pracLede", "").split(" ")[0].isdigit():
        D["pracLede"] = f"{n_all} " + D["pracLede"].split(" ", 1)[1]
    for k in ("lessLede", "progLede", "progNote", "note"):
        if k not in N:
            D[k] = narrative(S, P, B, M, a.name)[k]
    tpl = open(a.template, encoding="utf-8").read()
    blob = json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = tpl.replace("__TITLE__", N["title"].replace("<", "&lt;")).replace("/*__COACH_DATA__*/null", blob)
    dest = a.html or os.path.join(a.out, "coach.html")
    open(dest, "w", encoding="utf-8").write(html)
    print(f"Wrote {dest} ({len(html) // 1024} KB): {len(D['puzzles'])} puzzles, {len(L)} lessons, {len(B)} best games, {len(M)} moments")
    print("Headline:", N["headline"])
