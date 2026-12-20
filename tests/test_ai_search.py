
import pytest

from chess_engine import GameState
from chess_ai import (
    terminal_score,
    CHECKMATE,
    negamax,
    score_board,
    search_best_move,
)
from fen import load_fen


def test_ongoing_game():
    gs = GameState()

    moves = gs.get_valid_moves()

    assert terminal_score(gs, moves, 0) is None


@pytest.mark.parametrize("ply", [0, 1, 3, 5])
def test_checkmate_score(ply):
    gs = load_fen(
        "7k/6Q1/5K2/8/8/8/8/8 b - - 0 1"
    )

    moves = gs.get_valid_moves()

    assert not moves
    assert gs.inCheck

    assert terminal_score(
        gs, moves, ply
    ) == -CHECKMATE + ply


def test_stalemate_score():
    gs = load_fen(
        "7k/8/4K1Q1/8/8/8/8/8 b - - 0 1"
    )

    moves = gs.get_valid_moves()

    assert not moves
    assert not gs.inCheck

    assert terminal_score(gs, moves, 2) == 0


def test_insufficient_material_score():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K7 w - - 0 1"
    )

    moves = gs.get_valid_moves()

    assert moves
    assert terminal_score(gs, moves, 0) == 0


def test_seventy_five_move_score():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 150 80"
    )

    moves = gs.get_valid_moves()

    assert terminal_score(gs, moves, 0) == 0


def test_checkmate_overrides_draw_rule():
    gs = load_fen(
        "7k/6Q1/5K2/8/8/8/8/8 b - - 150 80"
    )

    moves = gs.get_valid_moves()

    assert terminal_score(
        gs, moves, 1
    ) == -CHECKMATE + 1


def test_fifty_move_claim_not_automatic():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 100 50"
    )

    moves = gs.get_valid_moves()

    assert terminal_score(gs, moves, 0) is None


def test_fivefold_repetition_score():
    gs = GameState()

    sequence = [
        ((7, 6), (5, 5)),
        ((0, 6), (2, 5)),
        ((5, 5), (7, 6)),
        ((2, 5), (0, 6)),
    ]

    for _ in range(4):
        for start, end in sequence:
            move = next(
                move for move in gs.get_valid_moves()
                if (move.start_row, move.start_cols) == start
                and (move.end_row, move.end_cols) == end
            )

            gs.make_move(move)

    assert gs.get_repetition_count() == 5

    moves = gs.get_valid_moves()

    assert terminal_score(gs, moves, 0) == 0
    


def run_negamax(gs, depth):
    stats = {
        "nodes": 0,
        "cutoffs": 0,
    }

    score = negamax(
        gs,
        gs.get_valid_moves(),
        depth,
        float("-inf"),
        float("inf"),
        0,
        stats,
    )

    return score, stats


@pytest.mark.parametrize("depth", [0, 1, 2, 3])
def test_negamax_stalemate(depth):
    gs = load_fen(
        "7k/8/4K1Q1/8/8/8/8/8 b - - 0 1"
    )

    score, stats = run_negamax(gs, depth)

    assert score == 0
    assert stats["nodes"] == 1


@pytest.mark.parametrize("depth", [0, 1, 2, 3])
def test_negamax_checkmate(depth):
    gs = load_fen(
        "7k/6Q1/5K2/8/8/8/8/8 b - - 0 1"
    )

    score, stats = run_negamax(gs, depth)

    assert score == -CHECKMATE
    assert stats["nodes"] == 1


@pytest.mark.parametrize(
    "fen",
    [
        "7k/8/5KQ1/8/8/8/8/8 w - - 0 1",
        "8/8/8/8/8/5kq1/8/7K b - - 0 1",
    ],
)
def test_negamax_finds_mate_in_one(fen):
    gs = load_fen(fen)

    score, stats = run_negamax(gs, 1)

    assert score == CHECKMATE - 1


@pytest.mark.parametrize(
    "fen,multiplier",
    [
        (
            "7k/8/8/8/8/8/8/K2R4 w - - 0 1",
            1,
        ),
        (
            "7k/8/8/8/8/8/8/K2R4 b - - 0 1",
            -1,
        ),
    ],
)
def test_negamax_leaf_perspective(fen, multiplier):
    gs = load_fen(fen)

    gs.get_valid_moves()

    expected = multiplier * score_board(gs)

    score, stats = run_negamax(gs, 0)

    assert score == expected
    assert stats["nodes"] == 1


def test_negamax_state_restoration():
    gs = GameState()

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash
    original_history = gs.position_history[:]
    original_counts = gs.position_counts.copy()
    original_hash_log = gs.zobrist_hash_log[:]
    original_counters = (
        gs.halfmove_clock,
        gs.fullmove_number,
    )

    score, stats = run_negamax(gs, 3)

    assert gs.get_position_key() == original_key
    assert gs.zobrist_hash == original_hash
    assert gs.position_history == original_history
    assert gs.position_counts == original_counts
    assert gs.zobrist_hash_log == original_hash_log

    assert (
        gs.halfmove_clock,
        gs.fullmove_number,
    ) == original_counters

    assert len(gs.moveLog) == 0


def test_negamax_alpha_beta_cutoffs():
    gs = GameState()

    score, stats = run_negamax(gs, 3)

    assert stats["nodes"] > 1
    assert stats["cutoffs"] > 0


def test_negamax_deterministic():
    gs = GameState()

    score1, stats1 = run_negamax(gs, 2)
    score2, stats2 = run_negamax(gs, 2)

    assert score1 == score2
    assert stats1 == stats2


@pytest.mark.parametrize(
    "fen,expected_result",
    [
        (
            "7k/8/5KQ1/8/8/8/8/8 w - - 0 1",
            "1-0",
        ),
        (
            "8/8/8/8/8/5kq1/8/7K b - - 0 1",
            "0-1",
        ),
    ],
)
@pytest.mark.parametrize("depth", [1, 2, 3])
def test_root_search_mate_in_one(
    fen,
    expected_result,
    depth,
):
    gs = load_fen(fen)

    move, score, stats = search_best_move(
        gs, depth
    )

    assert move is not None
    assert score == CHECKMATE - 1

    gs.make_move(move)

    status = gs.get_game_status()

    assert status["game_over"]
    assert status["reason"] == "checkmate"
    assert status["result"] == expected_result


@pytest.mark.parametrize(
    "fen,expected_start,expected_end",
    [
        (
            "7k/8/8/3q4/8/8/8/K2R4 w - - 0 1",
            (7, 3),
            (3, 3),
        ),
        (
            "k2r4/8/8/8/3Q4/8/8/7K b - - 0 1",
            (0, 3),
            (4, 3),
        ),
    ],
)
def test_root_search_material_capture(
    fen,
    expected_start,
    expected_end,
):
    gs = load_fen(fen)

    move, score, stats = search_best_move(
        gs, depth=3
    )

    assert move is not None

    assert (
        move.start_row,
        move.start_cols,
    ) == expected_start

    assert (
        move.end_row,
        move.end_cols,
    ) == expected_end


@pytest.mark.parametrize(
    "fen,expected_score",
    [
        (
            "7k/6Q1/5K2/8/8/8/8/8 b - - 0 1",
            -CHECKMATE,
        ),
        (
            "7k/8/4K1Q1/8/8/8/8/8 b - - 0 1",
            0,
        ),
        (
            "7k/8/8/8/8/8/8/K7 w - - 0 1",
            0,
        ),
        (
            "7k/8/8/8/8/8/8/K2R4 w - - 150 80",
            0,
        ),
    ],
)
def test_root_search_terminal_position(
    fen,
    expected_score,
):
    gs = load_fen(fen)

    move, score, stats = search_best_move(
        gs, depth=3
    )

    assert move is None
    assert score == expected_score
    assert stats["nodes"] == 1


def test_root_search_preserves_state():
    gs = GameState()

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash
    original_history = gs.position_history[:]
    original_counts = gs.position_counts.copy()
    original_hash_log = gs.zobrist_hash_log[:]

    original_counters = (
        gs.halfmove_clock,
        gs.fullmove_number,
    )

    gs.get_valid_moves()

    original_flags = (
        gs.inCheck,
        gs.checkMate,
        gs.staleMate,
    )

    move, score, stats = search_best_move(
        gs, depth=3
    )

    assert gs.get_position_key() == original_key
    assert gs.zobrist_hash == original_hash
    assert gs.position_history == original_history
    assert gs.position_counts == original_counts
    assert gs.zobrist_hash_log == original_hash_log

    assert (
        gs.halfmove_clock,
        gs.fullmove_number,
    ) == original_counters

    assert (
        gs.inCheck,
        gs.checkMate,
        gs.staleMate,
    ) == original_flags

    assert len(gs.moveLog) == 0
    assert move in gs.get_valid_moves()


def test_root_search_deterministic():
    gs = GameState()

    result1 = search_best_move(gs, depth=2)
    result2 = search_best_move(gs, depth=2)

    assert result1 == result2


@pytest.mark.parametrize("depth", [0, -1])
def test_root_search_invalid_depth(depth):
    gs = GameState()

    with pytest.raises(ValueError):
        search_best_move(gs, depth)


def test_root_search_selects_legal_move():
    gs = GameState()

    valid_moves = gs.get_valid_moves()

    move, score, stats = search_best_move(
        gs, depth=2
    )

    assert move in valid_moves
    assert stats["nodes"] > 1
    assert stats["cutoffs"] > 0


def test_legacy_compatible_wrapper():
    from queue import Queue
    import chess_ai

    gs = load_fen(
        "7k/8/5KQ1/8/8/8/8/8 w - - 0 1"
    )

    queue = Queue()

    chess_ai.find_best_move_pvs(
        gs,
        gs.get_valid_moves(),
        queue,
    )

    move = queue.get_nowait()

    assert move is not None
    assert chess_ai.move_count > 0

    gs.make_move(move)

    assert gs.get_game_status()["reason"] == "checkmate"
