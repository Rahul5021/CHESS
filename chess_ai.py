import random
from transposition_table import (
    Bound,
    TTEntry,
    TranspositionTable,
    move_to_key,
    build_search_key,
    score_to_tt,
    probe_score,
    classify_bound,
)

from time import perf_counter
from math import isfinite

piece_score = {
    "K": 0,
    "Q": 900,
    "R": 500,
    "B": 300,
    "N": 300,
    "p": 100,
}

CHECKMATE = 100_000
MATE_THRESHOLD = CHECKMATE - 1000
STALEMATE = 0
DEPTH = 3
MAX_KILLER_MOVES = 20

knight_position_score = [[1, 1, 1, 1, 1, 1, 1, 1],
                         [1, 2, 2, 2, 2, 2, 2, 1],
                         [1, 2, 3, 3, 3, 3, 2, 1],
                         [1, 2, 3, 4, 4, 3, 2, 1],
                         [1, 2, 3, 4, 4, 3, 2, 1],
                         [1, 2, 3, 3, 3, 3, 2, 1],
                         [1, 2, 2, 2, 2, 2, 2, 1],
                         [1, 1, 1, 1, 1, 1, 1, 1]]

bishop_position_score = [[4, 3, 2, 1, 1, 2, 3, 4],
                         [3, 4, 3, 2, 2, 3, 4, 3],
                         [2, 3, 4, 3, 3, 4, 3, 2],
                         [1, 2, 3, 4, 4, 3, 2, 1],
                         [1, 2, 3, 4, 4, 3, 2, 1],
                         [2, 3, 4, 3, 3, 4, 3, 2],
                         [3, 4, 3, 2, 2, 3, 4, 3],
                         [4, 3, 2, 1, 1, 2, 3, 4]]

rook_position_score = [[4, 3, 4, 4, 4, 4, 3, 4],
                       [4, 4, 4, 4, 4, 4, 4, 4],
                       [1, 1, 2, 3, 3, 2, 1, 1],
                       [1, 2, 3, 4, 4, 3, 2, 1],
                       [1, 2, 3, 4, 4, 3, 2, 1],
                       [1, 1, 2, 3, 3, 2, 1, 1],
                       [4, 4, 4, 4, 4, 4, 4, 4],
                       [4, 3, 4, 4, 4, 4, 3, 4]]

queen_position_score = [[1, 1, 1, 3, 1, 1, 1, 1],
                        [1, 2, 3, 3, 3, 1, 1, 1],
                        [1, 4, 3, 3, 3, 4, 2, 1],
                        [1, 2, 3, 3, 3, 2, 2, 1],
                        [1, 2, 3, 3, 3, 2, 2, 1],
                        [1, 4, 3, 3, 3, 4, 2, 1],
                        [1, 2, 3, 3, 3, 1, 1, 1],
                        [1, 1, 1, 3, 1, 1, 1, 1]]

white_pawn_position_score = [[8, 8, 8, 8, 8, 8, 8, 8],
                             [8, 8, 8, 8, 8, 8, 8, 8],
                             [5, 6, 6, 7, 7, 6, 6, 5],
                             [2, 3, 3, 5, 5, 3, 3, 2],
                             [1, 2, 3, 4, 4, 3, 2, 1],
                             [1, 1, 2, 3, 3, 2, 1, 1],
                             [1, 1, 1, 0, 0, 1, 1, 1],
                             [0, 0, 0, 0, 0, 0, 0, 0]]

black_pawn_position_score = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 1, 1, 1],
    [1, 1, 2, 3, 3, 2, 1, 1],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [2, 3, 3, 5, 5, 3, 3, 2],
    [2, 3, 3, 5, 5, 3, 3, 2],
    [5, 6, 6, 7, 7, 6, 6, 5],
    [8, 8, 8, 8, 8, 8, 8, 8],
]

king_position_scores = [[1, 1.5, 2, 2.5, 2.5, 2, 1.5, 1],
                        [1.5, 2, 2.5, 3, 3, 2.5, 2, 1.5],
                        [2, 2.5, 3, 3.5, 3.5, 3, 2.5, 2],
                        [2.5, 3, 3.5, 4, 4, 3.5, 3, 2.5],
                        [2.5, 3, 3.5, 4, 4, 3.5, 3, 2.5],
                        [2, 2.5, 3, 3.5, 3.5, 3, 2.5, 2],
                        [1.5, 2, 2.5, 3, 3, 2.5, 2, 1.5],
                        [1, 1.5, 2, 2.5, 2.5, 2, 1.5, 1]]

piece_position_scores = {"N": knight_position_score, "B": bishop_position_score, "Q": queen_position_score,
                         "R": rook_position_score, "wp": white_pawn_position_score, "bp": black_pawn_position_score,
                         "K": king_position_scores}


# Convert legacy piece-square weights into centipawns.
# This conversion runs once when the module is imported.

def convert_position_tables_to_centipawns(tables):
    converted_tables = {}

    for piece, table in tables.items():
        converted_table = []

        for row in table:
            converted_row = []

            for value in row:
                scaled_value = value * 10

                if scaled_value != int(scaled_value):
                    raise ValueError(
                        f"Cannot exactly convert {piece} "
                        f"position value {value} to centipawns"
                    )

                converted_row.append(int(scaled_value))

            converted_table.append(converted_row)

        converted_tables[piece] = converted_table

    return converted_tables


piece_position_scores_cp = (
    convert_position_tables_to_centipawns(
        piece_position_scores
    )
)


"""
Picks and returns a random move
"""


def find_random_move(valid_moves):
    return valid_moves[random.randint(0, len(valid_moves) - 1)]


"""
helper method to make first recursive call
"""


def find_best_move(gs, valid_moves, return_queue):
    global next_move, move_count

    next_move, score, stats = search_best_move_pvs(
        gs,
        depth=DEPTH,
        use_tt=True,
    )

    move_count = stats["nodes"]

    print(move_count)

    return_queue.put(next_move)
    
    

def terminal_score(gs, valid_moves, ply):
    # Checkmate or stalemate.
    if not valid_moves:
        if gs.inCheck:
            return -CHECKMATE + ply

        return STALEMATE

    # Automatic draw conditions.
    if gs.is_insufficient_material():
        return STALEMATE

    if gs.is_seventy_five_move_rule():
        return STALEMATE

    if gs.is_fivefold_repetition():
        return STALEMATE

    # The game is still ongoing.
    return None


# Piece values used exclusively for move ordering.
ORDERING_PIECE_VALUES = {
    "p": 1,
    "N": 3,
    "B": 3,
    "R": 5,
    "Q": 9,
    "K": 10,
}


def move_ordering_score(move):
    score = 0

    # Prioritise captures using MVV-LVA.
    if move.is_piece_capture:
        victim_value = ORDERING_PIECE_VALUES[
            move.piece_captured[1]
        ]

        attacker_value = ORDERING_PIECE_VALUES[
            move.piece_moved[1]
        ]

        score += (
            1000
            + 10 * victim_value
            - attacker_value
        )

    # Prioritise pawn promotions.
    if move.is_pawn_promotion:
        promotion_value = ORDERING_PIECE_VALUES[
            move.promotion_choice
        ]

        score += 2000 + 10 * promotion_value

    return score



def order_moves(valid_moves, tt_move=None):

    ordered_moves = sorted(
        valid_moves,
        key=move_ordering_score,
        reverse=True,
    )

    if tt_move is None:
        return ordered_moves

    for index, move in enumerate(ordered_moves):

        if move_to_key(move) == tt_move:

            ordered_moves.insert(
                0,
                ordered_moves.pop(index),
            )

            break

    return ordered_moves

    

class SearchTimeout(Exception):
    """Raised when the search deadline is reached."""
    pass


def check_search_timeout(deadline):

    if deadline is not None:

        if perf_counter() >= deadline:

            raise SearchTimeout(
                "Search time limit reached"
            )
    


def pvs(
    gs,
    valid_moves,
    depth,
    alpha,
    beta,
    ply,
    stats,
    use_move_ordering=True,
    tt=None,
    deadline=None,
):
    check_search_timeout(deadline)
    stats["nodes"] += 1

    result = terminal_score(gs, valid_moves, ply)

    if result is not None:
        return result

    if depth == 0:
        turn_multiplier = 1 if gs.whiteToMove else -1

        return turn_multiplier * score_board(gs)

    original_alpha = alpha
    original_beta = beta

    tt_key = None
    tt_move = None

    # Probe the transposition table.
    if tt is not None:

        tt_key = build_search_key(gs)

        stats["tt_probes"] += 1

        entry = tt.get(tt_key)

        if entry is not None:

            stats["tt_hits"] += 1

            tt_move = entry.best_move

            cached_score = probe_score(
                entry,
                depth,
                alpha,
                beta,
                ply,
                MATE_THRESHOLD,
            )

            if cached_score is not None:

                stats["tt_cutoffs"] += 1

                return cached_score

    best_score = float("-inf")
    best_move = None

    moves = (
        order_moves(valid_moves, tt_move=tt_move)
        if use_move_ordering
        else valid_moves
    )

    for index, move in enumerate(moves):

        gs.make_move(move)

        try:
            next_moves = gs.get_valid_moves()

            if index == 0:

                score = -pvs(
                    gs,
                    next_moves,
                    depth - 1,
                    -beta,
                    -alpha,
                    ply + 1,
                    stats,
                    use_move_ordering,
                    tt,
                    deadline,
                )

            else:

                stats["null_window_searches"] += 1

                score = -pvs(
                    gs,
                    next_moves,
                    depth - 1,
                    -alpha - 1,
                    -alpha,
                    ply + 1,
                    stats,
                    use_move_ordering,
                    tt,
                    deadline,
                )

                if alpha < score < beta:

                    stats["researches"] += 1

                    next_moves = gs.get_valid_moves()

                    score = -pvs(
                        gs,
                        next_moves,
                        depth - 1,
                        -beta,
                        -alpha,
                        ply + 1,
                        stats,
                        use_move_ordering,
                        tt,
                        deadline,
                    )

        finally:
            gs.undo_move()

        if score > best_score:

            best_score = score
            best_move = move

        alpha = max(alpha, best_score)

        if alpha >= beta:

            stats["cutoffs"] += 1

            break

    check_search_timeout(deadline)

    # Store the completed search result.
    if tt is not None:

        entry = TTEntry(
            key=tt_key,
            depth=depth,
            score=score_to_tt(
                best_score,
                ply,
                MATE_THRESHOLD,
            ),
            bound=classify_bound(
                best_score,
                original_alpha,
                original_beta,
            ),
            best_move=move_to_key(best_move),
        )

        if tt.store(entry):

            stats["tt_stores"] += 1

    return best_score




def search_best_move_pvs(
    gs,
    depth=DEPTH,
    use_move_ordering=True,
    use_tt=False,
    tt=None,
    deadline=None,
):
    if depth < 1:
        raise ValueError(
            "Search depth must be at least 1"
        )

    if use_tt:

        if tt is None:
            tt = TranspositionTable()

    else:
        tt = None

    valid_moves = gs.get_valid_moves()

    stats = {
        "nodes": 1,
        "cutoffs": 0,
        "null_window_searches": 0,
        "researches": 0,
        "tt_probes": 0,
        "tt_hits": 0,
        "tt_cutoffs": 0,
        "tt_stores": 0,
        "tt_entries": 0,
    }

    result = terminal_score(gs, valid_moves, 0)

    if result is not None:
        return None, result, stats

    best_move = None
    best_score = float("-inf")

    alpha = float("-inf")
    beta = float("inf")

    tt_key = None
    tt_move = None

    if tt is not None:

        tt_key = build_search_key(gs)

        stats["tt_probes"] += 1

        entry = tt.get(tt_key)

        if entry is not None:

            stats["tt_hits"] += 1

            tt_move = entry.best_move

    moves = (
        order_moves(valid_moves, tt_move=tt_move)
        if use_move_ordering
        else valid_moves
    )

    try:

        for index, move in enumerate(moves):

            check_search_timeout(deadline)

            gs.make_move(move)

            try:
                next_moves = gs.get_valid_moves()

                if index == 0:

                    score = -pvs(
                        gs,
                        next_moves,
                        depth - 1,
                        -beta,
                        -alpha,
                        1,
                        stats,
                        use_move_ordering,
                        tt,
                        deadline,
                    )

                else:

                    stats["null_window_searches"] += 1

                    score = -pvs(
                        gs,
                        next_moves,
                        depth - 1,
                        -alpha - 1,
                        -alpha,
                        1,
                        stats,
                        use_move_ordering,
                        tt,
                        deadline,
                    )

                    if alpha < score < beta:

                        stats["researches"] += 1

                        next_moves = gs.get_valid_moves()

                        score = -pvs(
                            gs,
                            next_moves,
                            depth - 1,
                            -beta,
                            -alpha,
                            1,
                            stats,
                            use_move_ordering,
                            tt,
                            deadline,
                        )

            finally:
                gs.undo_move()

            if score > best_score:

                best_score = score
                best_move = move

            alpha = max(alpha, best_score)

    finally:
        gs.get_valid_moves()

    check_search_timeout(deadline)

    if tt is not None:

        entry = TTEntry(
            key=tt_key,
            depth=depth,
            score=score_to_tt(
                best_score,
                0,
                MATE_THRESHOLD,
            ),
            bound=Bound.EXACT,
            best_move=move_to_key(best_move),
        )

        if tt.store(entry):

            stats["tt_stores"] += 1

        stats["tt_entries"] = len(tt)

    return best_move, best_score, stats



def iterative_deepening(
    gs,
    max_depth=DEPTH,
    use_move_ordering=True,
    use_tt=True,
    tt=None,
    time_limit=None,
):
    """Search progressively deeper; time_limit is in seconds or None."""

    if max_depth < 1:
        raise ValueError(
            "Maximum depth must be at least 1"
        )

    if time_limit is not None and (
        not isfinite(time_limit) or time_limit < 0
    ):
        raise ValueError("Time limit must be finite and non-negative")

    search_start = perf_counter()
    deadline = (search_start + time_limit
                if time_limit is not None else None)

    if use_tt:
        if tt is None:
            tt = TranspositionTable()
    else:
        tt = None

    best_move = None
    best_score = None

    stats = {
        "nodes": 0,
        "cutoffs": 0,
        "null_window_searches": 0,
        "researches": 0,
        "tt_probes": 0,
        "tt_hits": 0,
        "tt_cutoffs": 0,
        "tt_stores": 0,
        "tt_entries": 0,
        "completed_depth": 0,
        "iterations": [],
        "elapsed_time": 0.0,
        "timed_out": False,
        "fallback_used": False,
    }

    cumulative_metrics = (
        "nodes",
        "cutoffs",
        "null_window_searches",
        "researches",
        "tt_probes",
        "tt_hits",
        "tt_cutoffs",
        "tt_stores",
    )

    valid_moves = gs.get_valid_moves()
    result = terminal_score(gs, valid_moves, 0)
    if result is None:
        moves = order_moves(valid_moves) if use_move_ordering else valid_moves
        best_move = moves[0]

    for depth in range(1, max_depth + 1):

        iteration_start = perf_counter()

        try:
            if result is None:
                check_search_timeout(deadline)

            move, score, iteration_stats = search_best_move_pvs(
                gs,
                depth=depth,
                use_move_ordering=use_move_ordering,
                use_tt=use_tt,
                tt=tt,
                deadline=deadline,
            )
        except SearchTimeout:
            stats["timed_out"] = True
            break

        elapsed = perf_counter() - iteration_start

        best_move = move
        best_score = score

        for metric in cumulative_metrics:
            stats[metric] += iteration_stats[metric]

        stats["tt_entries"] = (
            len(tt) if tt is not None else 0
        )

        stats["iterations"].append({
            "depth": depth,
            "move": move_to_key(move),
            "score": score,
            "elapsed_time": elapsed,
            **iteration_stats,
        })

        if move is None:
            break

        stats["completed_depth"] = depth

    stats["fallback_used"] = (
        stats["completed_depth"] == 0 and best_move is not None
    )
    stats["tt_entries"] = len(tt) if tt is not None else 0

    stats["elapsed_time"] = (
        perf_counter() - search_start
    )

    return best_move, best_score, stats



def negamax(
    gs,
    valid_moves,
    depth,
    alpha,
    beta,
    ply,
    stats,
    use_move_ordering=True,
):
    stats["nodes"] += 1

    # 1. Check terminal positions.
    result = terminal_score(
        gs,
        valid_moves,
        ply,
    )

    if result is not None:
        return result

    # 2. Evaluate leaf positions.
    if depth == 0:
        turn_multiplier = (
            1 if gs.whiteToMove else -1
        )

        return turn_multiplier * score_board(gs)

    # 3. Initialise the best score.
    best_score = float("-inf")

    # 4. Explore legal moves.
    moves = (
        order_moves(valid_moves)
        if use_move_ordering
        else valid_moves
    )
    for move in moves:
        gs.make_move(move)

        try:
            next_moves = gs.get_valid_moves()

            score = -negamax(
                gs,
                next_moves,
                depth - 1,
                -beta,
                -alpha,
                ply + 1,
                stats,
                use_move_ordering=use_move_ordering,
            )
            

        finally:
            gs.undo_move()

        # 5. Update the best score.
        best_score = max(best_score, score)

        # 6. Update alpha.
        alpha = max(alpha, best_score)

        # 7. Apply alpha-beta pruning.
        if alpha >= beta:
            stats["cutoffs"] += 1
            break

    return best_score


def search_best_move(gs, depth=DEPTH, use_move_ordering=True):
    if depth < 1:
        raise ValueError(
            "Search depth must be at least 1"
        )

    valid_moves = gs.get_valid_moves()

    stats = {
        "nodes": 1,
        "cutoffs": 0,
    }

    result = terminal_score(
        gs,
        valid_moves,
        0,
    )

    if result is not None:
        return None, result, stats

    best_move = None
    best_score = float("-inf")

    alpha = float("-inf")
    beta = float("inf")
    
    moves = (
        order_moves(valid_moves)
        if use_move_ordering
        else valid_moves
    )

    try:
        for move in moves:
            gs.make_move(move)

            try:
                next_moves = gs.get_valid_moves()

                score = -negamax(
                    gs,
                    next_moves,
                    depth - 1,
                    -beta,
                    -alpha,
                    1,
                    stats,
                    use_move_ordering=use_move_ordering,
                )

            finally:
                gs.undo_move()

            if score > best_score:
                best_score = score
                best_move = move

            alpha = max(alpha, best_score)

    finally:
        # Refresh derived engine flags.
        gs.get_valid_moves()

    return best_move, best_score, stats





"""
NegaMax Algorithm with Principal Variation Search (PVS)
"""
def find_move_pvs(gs, valid_moves, depth, alpha, beta, turn_multiplier):
    global next_move, move_count
    move_count += 1
    if depth == 0:
        return turn_multiplier * score_board(gs)
    # move ordering function call
    ordered_moves = new_order_moves(gs, valid_moves, depth)
    max_score = -CHECKMATE
    for index, move in enumerate(ordered_moves):
        gs.make_move(move)
        next_moves = gs.get_valid_moves()
        score = 0
        if index == 0:
            score = -find_move_pvs(gs, next_moves, depth - 1, -beta, -alpha, -turn_multiplier)
        else:
            score = -find_move_pvs(gs, next_moves, depth - 1, -alpha - 1, -alpha, -turn_multiplier)
            if alpha < score < beta:
                score = -find_move_pvs(gs, next_moves, depth - 1, -beta, -score, -turn_multiplier)
        if score > max_score:
            max_score = score
            if depth == DEPTH:
                next_move = move
        gs.undo_move()
        if max_score > alpha:  # pruning happens
            alpha = max_score
        if alpha >= beta:
            break
    return max_score


def find_best_move_pvs(gs, valid_moves, return_queue):
    find_best_move(
        gs,
        valid_moves,
        return_queue,
    )


"""
A positive score is good for white, a negative score is good for black
"""




def score_board(gs):
    if gs.checkMate:
        if gs.whiteToMove:
            return -CHECKMATE
        return CHECKMATE

    if gs.staleMate:
        return STALEMATE

    score = 0

    for row in range(len(gs.board)):
        for col in range(len(gs.board[row])):
            square = gs.board[row][col]

            if square == "--":
                continue

            colour = square[0]
            piece = square[1]

            if piece == "p":
                positional_value = (
                    piece_position_scores_cp[square][row][col]
                )
            else:
                positional_value = (
                    piece_position_scores_cp[piece][row][col]
                )

            material_value = piece_score[piece]

            piece_value = (
                material_value + positional_value
            )

            if colour == "w":
                score += piece_value
            else:
                score -= piece_value

    score += evaluate_pawn_structure(gs)

    if gs.inCheck:
        if gs.whiteToMove:
            score -= 50
        else:
            score += 50

    return score




# move ordering


def new_order_moves(gs, valid_moves, depth):
    if len(gs.killer_moves) > MAX_KILLER_MOVES:
        oldest_moves = sorted(gs.killer_moves, key=lambda move: gs.moveLog.index(move))[0:MAX_KILLER_MOVES // 2]
        for move in oldest_moves:
            gs.killer_moves.remove(move)

    # Technique 1: Order checkmate moves first
    scored_moves = []
    checkmate_moves = []
    for move in valid_moves:
        gs.make_move(move)
        if gs.checkMate:
            checkmate_moves.append((move, depth))
        else:
            score = score_board(gs)
            scored_moves.append((move, score))
        gs.undo_move()

    if checkmate_moves:
        checkmate_moves.sort(key=lambda move: move[1])
        ordered_moves = [move_tuple[0] for move_tuple in checkmate_moves]
    else:
        # Technique 2: Order captures before other moves
        capture_moves = []
        for move in scored_moves:
            if gs.board != "--":
                capture_moves.append(move)
                scored_moves.remove(move)
        capture_moves.sort(key=lambda x: x[1], reverse=True)
        scored_moves.sort(key=lambda x: x[1], reverse=True)

    # Technique 3: Use history heuristic to order non-capture moves
        history_moves = []
        for move in scored_moves:
            if gs.moveLog:
                for i in range(0, len(gs.moveLog), 2):
                    if move[0] == gs.moveLog[i]:
                        history_moves.append(move)
                        scored_moves.remove(move)
                        break
        history_moves.sort(key=lambda x: x[1], reverse=True)
        scored_moves.sort(key=lambda x: x[1], reverse=True)

        # Technique 4: Use killer moves to order non-capture moves
        killer_moves_list = list(gs.killer_moves)
        for move in scored_moves:
            if move[0] in gs.killer_moves:
                killer_moves_list.append(move[0])
                scored_moves.remove(move)
        killer_moves_list.sort(key=lambda x: x[1], reverse=True)
        scored_moves.sort(key=lambda x: x[1], reverse=True)

        # Combine all ordered move lists
        ordered_moves = [move_tuple[0] for move_tuple in capture_moves + history_moves + scored_moves]

    return ordered_moves


# pawn structure
# pawn structure evaluation

def evaluate_pawn_structure(gs):
    score = 0

    for row in range(len(gs.board)):
        for col in range(len(gs.board[row])):
            square = gs.board[row][col]

            if square == "wp":

                # Isolated pawn penalty.
                if (
                    col > 0
                    and gs.board[row][col - 1] != "wp"
                    and gs.board[row + 1][col - 1] != "wp"
                    and gs.board[row - 1][col - 1] != "wp"
                ):
                    score -= 50

                elif (
                    col < 7
                    and gs.board[row][col + 1] != "wp"
                    and gs.board[row + 1][col + 1] != "wp"
                    and gs.board[row - 1][col + 1] != "wp"
                ):
                    score -= 50

                # Passed pawn bonus.
                if (
                    row >= 5
                    and gs.board[row - 1][col] == "--"
                    and gs.board[row - 2][col] == "--"
                    and gs.board[row - 3][col] == "--"
                ):
                    score += 100

                # Pawn chain bonus.
                if row >= 1 and gs.board[row - 1][col] == "wp":
                    if row >= 2 and gs.board[row - 2][col] == "wp":
                        if row >= 3 and gs.board[row - 3][col] == "wp":
                            score += 100
                        else:
                            score += 50
                    else:
                        score += 25

            elif square == "bp":

                # Isolated pawn penalty.
                if (
                    col > 0
                    and gs.board[row][col - 1] != "bp"
                    and gs.board[row + 1][col - 1] != "bp"
                    and gs.board[row - 1][col - 1] != "bp"
                ):
                    score += 50

                elif (
                    col < 7
                    and gs.board[row][col + 1] != "bp"
                    and gs.board[row + 1][col + 1] != "bp"
                    and gs.board[row - 1][col + 1] != "bp"
                ):
                    score += 50

                # Passed pawn bonus.
                if (
                    row <= 2
                    and gs.board[row + 1][col] == "--"
                    and gs.board[row + 2][col] == "--"
                    and gs.board[row + 3][col] == "--"
                ):
                    score -= 100

                # Pawn chain bonus.
                if row <= 6 and gs.board[row + 1][col] == "bp":
                    if row <= 5 and gs.board[row + 2][col] == "bp":
                        if row <= 4 and gs.board[row + 3][col] == "bp":
                            score -= 100
                        else:
                            score -= 50
                    else:
                        score -= 25

    return score



