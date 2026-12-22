
import json
from time import perf_counter

from fen import load_fen, STARTING_FEN
from chess_ai import (
    search_best_move_pvs,
    iterative_deepening,
)
from transposition_table import move_to_key


gs = load_fen(STARTING_FEN)

MATERIAL_VALUES = {
    "p": 1,
    "N": 3,
    "B": 3,
    "R": 5,
    "Q": 9,
    "K": 0,
}


def get_material_state():

    captured_by_white = []
    captured_by_black = []

    for move in gs.moveLog:

        captured = move.piece_captured

        if captured == "--":
            continue

        if move.piece_moved[0] == "w":
            captured_by_white.append(captured)
        else:
            captured_by_black.append(captured)

    captured_by_white.sort(
        key=lambda piece: MATERIAL_VALUES[piece[1]]
    )

    captured_by_black.sort(
        key=lambda piece: MATERIAL_VALUES[piece[1]]
    )

    white_material = 0
    black_material = 0

    for row in gs.board:
        for piece in row:

            if piece == "--":
                continue

            value = MATERIAL_VALUES[piece[1]]

            if piece[0] == "w":
                white_material += value
            else:
                black_material += value

    return {
        "capturedByWhite": captured_by_white,
        "capturedByBlack": captured_by_black,
        "whiteMaterial": white_material,
        "blackMaterial": black_material,
        "materialAdvantage": white_material - black_material,
    }

def get_state():

    valid_moves = gs.get_valid_moves()
    
    last_move = (
        move_to_key(gs.moveLog[-1])
        if gs.moveLog
        else None
    )

    king_location = (
        gs.whiteKingLocation
        if gs.whiteToMove
        else gs.blackKingLocation
    )

    enemy_colour = "b" if gs.whiteToMove else "w"

    checked_king = (
        king_location
        if gs.is_square_attacked(
            king_location[0],
            king_location[1],
            enemy_colour
        )
        else None
    )

    if gs.inCheck:
        checked_king = (
            gs.whiteKingLocation
            if gs.whiteToMove
            else gs.blackKingLocation
        )
        

    return json.dumps({
        "board": gs.board,
        "whiteToMove": gs.whiteToMove,
        "legalMoves": [
            move_to_key(move)
            for move in valid_moves
        ],
        "status": gs.get_game_status(),
        "moveHistory": [
            str(move) for move in gs.moveLog
        ],
        "lastMove": last_move,
        "checkedKing": checked_king,
        "material": get_material_state(),
    })


def benchmark_search(
    depth=3,
    time_limit=None,
):

    original_position = gs.get_position_key()
    original_hash = gs.zobrist_hash
    original_history = gs.position_history.copy()
    original_counts = gs.position_counts.copy()
    original_moves = gs.moveLog.copy()
    original_hash_log = gs.zobrist_hash_log.copy()

    start = perf_counter()

    if time_limit is None:

        move, score, stats = search_best_move_pvs(
            gs,
            depth=depth,
            use_tt=True,
        )

    else:

        move, score, stats = iterative_deepening(
            gs,
            max_depth=depth,
            time_limit=time_limit,
            use_tt=True,
        )

    elapsed = perf_counter() - start

    state_preserved = (
        gs.get_position_key() == original_position
        and gs.zobrist_hash == original_hash
        and gs.position_history == original_history
        and gs.position_counts == original_counts
        and gs.moveLog == original_moves
        and gs.zobrist_hash_log == original_hash_log
    )

    legal_move = (
        move in gs.get_valid_moves()
        if move is not None
        else False
    )

    return json.dumps({
        "move": str(move) if move else None,
        "moveKey": move_to_key(move),
        "score": score,
        "nodes": stats["nodes"],
        "elapsedMs": elapsed * 1000,
        "completedDepth": stats.get(
            "completed_depth", depth
        ),
        "ttHits": stats["tt_hits"],
        "ttCutoffs": stats["tt_cutoffs"],
        "timedOut": stats.get("timed_out", False),
        "fallbackUsed": stats.get(
            "fallback_used", False
        ),
        "statePreserved": state_preserved,
        "legalMove": legal_move,
    })



def reset_game():
    global gs

    gs = load_fen(STARTING_FEN)

    return get_state()


def play_move(
    start_row,
    start_col,
    end_row,
    end_col,
    promotion=None,
):
    if gs.get_game_status()["game_over"]:
        raise ValueError("The game is already over")

    requested_move = (
        start_row,
        start_col,
        end_row,
        end_col,
        promotion,
    )

    for move in gs.get_valid_moves():

        if move_to_key(move) == requested_move:

            gs.make_move(move)

            return get_state()

    raise ValueError("Illegal move")


def play_ai_move(time_limit=1.0, max_depth=8):

    if gs.get_game_status()["game_over"]:
        return json.dumps({
            "state": json.loads(get_state()),
            "search": None,
        })

    start = perf_counter()

    move, score, stats = iterative_deepening(
        gs,
        max_depth=max_depth,
        time_limit=time_limit,
        use_tt=True,
    )

    elapsed = perf_counter() - start

    if move is not None:

        if move not in gs.get_valid_moves():
            raise RuntimeError(
                "AI returned an illegal move"
            )

        gs.make_move(move)

    return json.dumps({
        "state": json.loads(get_state()),
        "search": {
            "move": str(move) if move else None,
            "score": score,
            "nodes": stats["nodes"],
            "elapsedMs": elapsed * 1000,
            "completedDepth": stats["completed_depth"],
            "ttHits": stats["tt_hits"],
            "ttCutoffs": stats["tt_cutoffs"],
            "timedOut": stats["timed_out"],
            "fallbackUsed": stats["fallback_used"],
        },
    })


def undo_move():

    if gs.moveLog:
        gs.undo_move()

    return get_state()
