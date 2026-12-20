
import pytest

from chess_ai import (
    search_best_move,
    search_best_move_pvs,
    CHECKMATE,
)

from fen import load_fen
from benchmark_evaluation import POSITIONS


@pytest.mark.parametrize("name", POSITIONS.keys())
@pytest.mark.parametrize("depth", [1, 2, 3])
def test_pvs_score_equivalence(name, depth):

    gs_negamax = load_fen(POSITIONS[name])
    gs_pvs = load_fen(POSITIONS[name])

    _, negamax_score, _ = search_best_move(
        gs_negamax,
        depth=depth,
    )

    pvs_move, pvs_score, _ = search_best_move_pvs(
        gs_pvs,
        depth=depth,
    )

    assert type(pvs_score) is int

    assert pvs_score == negamax_score

    assert pvs_move in gs_pvs.get_valid_moves()


@pytest.mark.parametrize(
    "name",
    [
        "White mate in one",
        "Black mate in one",
    ],
)
def test_pvs_finds_mate_in_one(name):

    gs = load_fen(POSITIONS[name])

    move, score, _ = search_best_move_pvs(
        gs,
        depth=3,
    )

    assert score == CHECKMATE - 1

    gs.make_move(move)

    try:
        status = gs.get_game_status()

        assert status["game_over"] is True
        assert status["reason"] == "checkmate"

    finally:
        gs.undo_move()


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
            "7k/8/8/8/8/8/8/KR6 w - - 150 76",
            0,
        ),
    ],
)
def test_pvs_terminal_positions(fen, expected_score):

    gs = load_fen(fen)

    move, score, stats = search_best_move_pvs(
        gs,
        depth=3,
    )

    assert move is None
    assert score == expected_score
    assert stats["nodes"] == 1


@pytest.mark.parametrize("depth", [0, -1])
def test_pvs_invalid_depth(depth):

    gs = load_fen(POSITIONS["Starting position"])

    with pytest.raises(ValueError):
        search_best_move_pvs(gs, depth=depth)


def test_pvs_records_null_window_searches():

    gs = load_fen(POSITIONS["Starting position"])

    _, _, stats = search_best_move_pvs(
        gs,
        depth=3,
    )

    assert stats["nodes"] > 0

    assert stats["null_window_searches"] > 0

    assert stats["researches"] >= 0

    assert (
        stats["researches"]
        <= stats["null_window_searches"]
    )


def test_pvs_preserves_game_state():

    gs = load_fen(POSITIONS["Kiwipete"])

    gs.get_valid_moves()

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash

    original_history = gs.position_history.copy()
    original_counts = gs.position_counts.copy()
    original_hash_log = gs.zobrist_hash_log.copy()

    original_move_log = gs.moveLog.copy()

    original_counters = (
        gs.halfmove_clock,
        gs.fullmove_number,
    )

    search_best_move_pvs(gs, depth=3)

    assert gs.get_position_key() == original_key

    assert gs.zobrist_hash == original_hash

    assert gs.position_history == original_history

    assert gs.position_counts == original_counts

    assert gs.zobrist_hash_log == original_hash_log

    assert gs.moveLog == original_move_log

    assert (
        gs.halfmove_clock,
        gs.fullmove_number,
    ) == original_counters
    


@pytest.mark.parametrize(
    "fen",
    [
        # White promotion
        "7k/P7/8/8/8/8/8/K7 w - - 0 1",

        # Black promotion
        "7k/8/8/8/8/8/p7/7K b - - 0 1",

        # En passant
        "7k/8/8/3pP3/8/8/8/K7 w - d6 0 1",

        # Castling
        "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
    ],
)
@pytest.mark.parametrize("depth", [1, 2, 3])
def test_pvs_special_move_positions(fen, depth):

    gs_negamax = load_fen(fen)
    gs_pvs = load_fen(fen)

    _, expected_score, _ = search_best_move(
        gs_negamax,
        depth=depth,
    )

    move, score, _ = search_best_move_pvs(
        gs_pvs,
        depth=depth,
    )

    assert score == expected_score
    assert move in gs_pvs.get_valid_moves()


@pytest.mark.parametrize(
    "name",
    [
        "Starting position",
        "Kiwipete",
        "White mate in one",
        "Black mate in one",
        "White material capture",
        "Black material capture",
    ],
)
@pytest.mark.parametrize("depth", [1, 2, 3])
def test_pvs_without_move_ordering(name, depth):

    gs_negamax = load_fen(POSITIONS[name])
    gs_pvs = load_fen(POSITIONS[name])

    _, expected_score, _ = search_best_move(
        gs_negamax,
        depth=depth,
        use_move_ordering=False,
    )

    move, score, _ = search_best_move_pvs(
        gs_pvs,
        depth=depth,
        use_move_ordering=False,
    )

    assert score == expected_score
    assert move in gs_pvs.get_valid_moves()


def test_pvs_is_deterministic():

    gs = load_fen(POSITIONS["Starting position"])

    move1, score1, stats1 = search_best_move_pvs(
        gs, depth=3
    )

    move2, score2, stats2 = search_best_move_pvs(
        gs, depth=3
    )

    assert move1 == move2
    assert score1 == score2
    assert stats1 == stats2


def test_pvs_executes_research():

    total_researches = 0

    for fen in POSITIONS.values():

        gs = load_fen(fen)

        _, _, stats = search_best_move_pvs(
            gs,
            depth=3,
        )

        total_researches += stats["researches"]

    assert total_researches > 0


@pytest.mark.parametrize("name", POSITIONS.keys())
def test_pvs_selected_move_is_optimal(name):

    from chess_ai import negamax

    gs = load_fen(POSITIONS[name])

    move, score, _ = search_best_move_pvs(
        gs,
        depth=3,
    )

    gs.make_move(move)

    try:
        valid_moves = gs.get_valid_moves()

        stats = {
            "nodes": 0,
            "cutoffs": 0,
        }

        verified_score = -negamax(
            gs,
            valid_moves,
            2,
            float("-inf"),
            float("inf"),
            1,
            stats,
        )

        assert verified_score == score

    finally:
        gs.undo_move()



@pytest.mark.parametrize(
    "wrapper_name",
    ["find_best_move", "find_best_move_pvs"],
)
def test_active_engine_uses_pvs(
    monkeypatch,
    wrapper_name,
):
    import chess_ai
    from queue import Queue

    gs = load_fen(POSITIONS["Starting position"])

    valid_moves = gs.get_valid_moves()
    expected_move = valid_moves[0]

    calls = []

    def mock_pvs(game_state, depth, use_tt=False):
        calls.append((game_state, depth, use_tt))

        return expected_move, 100, {
            "nodes": 123,
            "cutoffs": 10,
            "null_window_searches": 50,
            "researches": 2,
        }

    monkeypatch.setattr(
        chess_ai,
        "search_best_move_pvs",
        mock_pvs,
    )

    return_queue = Queue()

    wrapper = getattr(chess_ai, wrapper_name)

    wrapper(gs, valid_moves, return_queue)

    assert len(calls) == 1
    assert calls[0][0] is gs
    assert calls[0][1] == chess_ai.DEPTH
    assert calls[0][2] is True

    assert return_queue.get_nowait() == expected_move

    assert chess_ai.move_count == 123
