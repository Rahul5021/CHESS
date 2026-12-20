
import pytest
import chess_ai

from chess_ai import (
    SearchTimeout,
    check_search_timeout,
    iterative_deepening,
    search_best_move_pvs,
)

from fen import load_fen, STARTING_FEN

from transposition_table import (
    TranspositionTable,
    build_search_key,
)


def snapshot(gs):

    return {
        "position": gs.get_position_key(),
        "hash": gs.zobrist_hash,
        "history": gs.position_history.copy(),
        "counts": gs.position_counts.copy(),
        "hash_log": gs.zobrist_hash_log.copy(),
        "move_log": gs.moveLog.copy(),
        "halfmove": gs.halfmove_clock,
        "fullmove": gs.fullmove_number,
    }


def test_no_deadline():

    check_search_timeout(None)


def test_expired_deadline():

    with pytest.raises(SearchTimeout):

        check_search_timeout(
            chess_ai.perf_counter() - 1
        )


def test_future_deadline():

    check_search_timeout(
        chess_ai.perf_counter() + 60
    )


@pytest.mark.parametrize(
    "time_limit",
    [-1, -0.01, float("inf"),
     float("-inf"), float("nan")],
)
def test_invalid_time_limit(time_limit):

    gs = load_fen(STARTING_FEN)

    with pytest.raises(ValueError):

        iterative_deepening(
            gs,
            time_limit=time_limit,
        )


def test_zero_time_limit_returns_legal_fallback():

    gs = load_fen(STARTING_FEN)

    move, score, stats = iterative_deepening(
        gs,
        max_depth=4,
        time_limit=0,
    )

    assert move in gs.get_valid_moves()
    assert score is None
    assert stats["timed_out"] is True
    assert stats["fallback_used"] is True
    assert stats["completed_depth"] == 0


def test_zero_time_limit_preserves_state():

    gs = load_fen(STARTING_FEN)

    original = snapshot(gs)

    iterative_deepening(
        gs,
        max_depth=4,
        time_limit=0,
    )

    assert snapshot(gs) == original


def test_unlimited_search():

    gs = load_fen(STARTING_FEN)

    move, score, stats = iterative_deepening(
        gs,
        max_depth=2,
        time_limit=None,
    )

    assert move in gs.get_valid_moves()
    assert score is not None
    assert stats["completed_depth"] == 2
    assert stats["timed_out"] is False
    assert stats["fallback_used"] is False


def test_sufficient_time_completes_search():

    gs = load_fen(STARTING_FEN)

    _, _, stats = iterative_deepening(
        gs,
        max_depth=2,
        time_limit=60,
    )

    assert stats["completed_depth"] == 2
    assert stats["timed_out"] is False


def test_expired_root_search_preserves_state():

    gs = load_fen(STARTING_FEN)

    original = snapshot(gs)

    with pytest.raises(SearchTimeout):

        search_best_move_pvs(
            gs,
            depth=3,
            deadline=chess_ai.perf_counter() - 1,
        )

    assert snapshot(gs) == original


def test_timeout_inside_recursive_search(monkeypatch):

    gs = load_fen(STARTING_FEN)

    original = snapshot(gs)

    table = TranspositionTable()

    original_pvs = chess_ai.pvs

    def interrupt_pvs(*args, **kwargs):

        ply = args[5]

        if ply >= 2:
            raise SearchTimeout()

        return original_pvs(*args, **kwargs)

    monkeypatch.setattr(
        chess_ai,
        "pvs",
        interrupt_pvs,
    )

    with pytest.raises(SearchTimeout):

        search_best_move_pvs(
            gs,
            depth=4,
            use_tt=True,
            tt=table,
        )

    assert snapshot(gs) == original

    assert table.get(build_search_key(gs)) is None


def test_returns_last_completed_iteration(monkeypatch):

    gs = load_fen(STARTING_FEN)

    expected_move, expected_score, _ = (
        search_best_move_pvs(
            gs,
            depth=1,
            use_tt=True,
        )
    )

    original = snapshot(gs)

    original_search = chess_ai.search_best_move_pvs

    def interrupted_search(*args, **kwargs):

        if kwargs["depth"] == 2:
            raise SearchTimeout()

        return original_search(*args, **kwargs)

    monkeypatch.setattr(
        chess_ai,
        "search_best_move_pvs",
        interrupted_search,
    )

    move, score, stats = iterative_deepening(
        gs,
        max_depth=4,
    )

    assert move == expected_move
    assert score == expected_score
    assert stats["completed_depth"] == 1
    assert stats["timed_out"] is True
    assert stats["fallback_used"] is False

    assert snapshot(gs) == original


@pytest.mark.parametrize(
    "fen, expected_score",
    [
        (
            "7k/6Q1/5K2/8/8/8/8/8 b - - 0 1",
            -chess_ai.CHECKMATE,
        ),
        (
            "7k/8/8/8/8/8/8/K7 w - - 0 1",
            0,
        ),
    ],
)
def test_terminal_position_with_zero_budget(
    fen,
    expected_score,
):

    gs = load_fen(fen)

    move, score, stats = iterative_deepening(
        gs,
        max_depth=4,
        time_limit=0,
    )

    assert move is None
    assert score == expected_score
    assert stats["fallback_used"] is False
    assert stats["timed_out"] is False
