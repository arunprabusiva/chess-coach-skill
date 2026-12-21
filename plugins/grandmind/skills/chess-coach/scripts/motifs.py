"""Tactical motif detection (forks, pins, skewers, free material, discovered attacks, mates...).

motifs_of_line(board, moves) looks at the side to move's first few moves of an engine line and
returns the tactics they create. Used to tag puzzles and to build the "tactical blind spots"
profile: which tactics the player walks into, and which they miss.
"""
import chess
from lib import VAL

LABEL = {"free": "Loose pieces taken", "fork": "Forks", "pin": "Pins", "skewer": "Skewers",
         "discovered": "Discovered attacks", "double_check": "Double checks", "backrank": "Back-rank mates",
         "smothered": "Smothered mates", "mate": "Other checkmates", "promotion": "Promotion"}
SINGULAR = {"free": "a loose piece", "fork": "a fork", "pin": "a pin", "skewer": "a skewer",
            "discovered": "a discovered attack", "double_check": "a double check", "backrank": "a back-rank mate",
            "smothered": "a smothered mate", "mate": "a checkmate", "promotion": "a pawn promotion"}

def _val(p):
    return 100 if p.piece_type == chess.KING else VAL[p.piece_type]

def _is_target(b, sq, attacker_val, them):
    """A piece worth hitting: the king, something worth more than the attacker, or an undefended piece."""
    p = b.piece_at(sq)
    if p is None or p.color != them:
        return False
    if p.piece_type == chess.KING:
        return True
    if p.piece_type == chess.PAWN:
        return False
    return _val(p) > attacker_val or not b.attackers(them, sq)

def motifs_of_move(board, move):
    """Motifs created by `move` (played by board.turn). `board` is the position before the move."""
    tags = set()
    us = board.turn; them = not us
    p = board.piece_at(move.from_square)
    if p is None or move not in board.legal_moves:
        return tags
    pv = _val(p)
    cap = board.piece_at(move.to_square)
    b = board.copy(); b.push(move)

    if b.is_checkmate():
        k = b.king(them)
        if p.piece_type == chess.KNIGHT and all((b.piece_at(s) and b.piece_at(s).color == them) or s == move.to_square
                                                for s in chess.SquareSet(chess.BB_KING_ATTACKS[k])):
            tags.add("smothered")
        elif p.piece_type in (chess.ROOK, chess.QUEEN) and chess.square_rank(k) in (0, 7) and \
                chess.square_rank(move.to_square) == chess.square_rank(k):
            tags.add("backrank")
        else:
            tags.add("mate")
        return tags
    if len(b.checkers()) >= 2:
        tags.add("double_check")
    if move.promotion:
        tags.add("promotion")
    # free material: capture of an undefended piece, or of something worth more than the capturer
    if cap is not None and cap.color == them and cap.piece_type != chess.PAWN:
        if not board.attackers(them, move.to_square) or _val(cap) > pv:
            tags.add("free")
    elif cap is not None and cap.piece_type == chess.PAWN and not board.attackers(them, move.to_square) and p.piece_type != chess.PAWN:
        pass  # a loose pawn is not worth a tactic label
    # fork: the moved piece hits two worthwhile targets and is not simply lost
    targets = [s for s in b.attacks(move.to_square) if _is_target(b, s, pv, them)]
    safe = not b.attackers(them, move.to_square) or b.is_check() or \
        min((_val(b.piece_at(s)) for s in b.attackers(them, move.to_square)), default=100) >= pv
    if len(targets) >= 2 and safe:
        tags.add("fork")
    # absolute pin newly created by the moved piece
    for sq in chess.SquareSet(b.occupied_co[them]):
        q = b.piece_at(sq)
        if q.piece_type in (chess.KING, chess.PAWN):
            continue
        if b.is_pinned(them, sq) and not board.is_pinned(them, sq) and _val(q) >= 3:
            ray = chess.SquareSet(chess.ray(b.king(them), sq))
            if move.to_square in ray:
                tags.add("pin"); break
    # skewer: a slider hits the king or queen with a valuable piece behind it
    if p.piece_type in (chess.BISHOP, chess.ROOK, chess.QUEEN):
        for t in b.attacks(move.to_square):
            tp = b.piece_at(t)
            if tp is None or tp.color != them or tp.piece_type not in (chess.KING, chess.QUEEN):
                continue
            df = chess.square_file(t) - chess.square_file(move.to_square); dr = chess.square_rank(t) - chess.square_rank(move.to_square)
            step = (0 if df == 0 else df // abs(df), 0 if dr == 0 else dr // abs(dr))
            f, r = chess.square_file(t) + step[0], chess.square_rank(t) + step[1]
            while 0 <= f < 8 and 0 <= r < 8:
                bp = b.piece_at(chess.square(f, r))
                if bp is not None:
                    if bp.color == them and bp.piece_type != chess.PAWN and _val(bp) >= 3 and _val(bp) < _val(tp) + 1:
                        tags.add("skewer")
                    break
                f += step[0]; r += step[1]
    # discovered attack: another of our sliders gains a worthwhile target through the vacated square
    for sq in chess.SquareSet(b.occupied_co[us]):
        if sq == move.to_square:
            continue
        sp = b.piece_at(sq)
        if sp.piece_type not in (chess.BISHOP, chess.ROOK, chess.QUEEN):
            continue
        new = chess.SquareSet(b.attacks(sq)) - chess.SquareSet(board.attacks(sq))
        if any(_is_target(b, t, _val(sp), them) for t in new) and \
                any(move.from_square in chess.SquareSet(chess.between(sq, t)) for t in new):
            tags.add("discovered"); break
    return tags

def motifs_of_line(board, moves, plies=5):
    """Union of motifs from the mover's moves in the first `plies` plies of a line (sacrifice-then-fork etc.)."""
    tags = set(); b = board.copy(); side = b.turn
    for k, mv in enumerate(moves[:plies]):
        if mv not in b.legal_moves:
            break
        if b.turn == side:
            tags |= motifs_of_move(b, mv)
        b.push(mv)
        if b.is_checkmate():
            break
    if tags & {"backrank", "smothered"}:
        tags.discard("mate")
    return tags

def primary(tags):
    for t in ["backrank", "smothered", "mate", "double_check", "fork", "skewer", "pin", "discovered", "promotion", "free"]:
        if t in tags:
            return t
    return None
