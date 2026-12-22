
import pytest

from chess_engine import GameState
from fen import load_fen


def knight_cycle(gs):
    sequence = [
        ((7, 6), (5, 5)),
        ((0, 6), (2, 5)),
        ((5, 5), (7, 6)),
        ((2, 5), (0, 6)),
    ]

    for start, end in sequence:
        move = next(
            move for move in gs.get_valid_moves()
            if (move.start_row, move.start_cols) == start
            and (move.end_row, move.end_cols) == end
        )

        gs.make_move(move)


def test_initial_game_status():
    gs = GameState()

    assert gs.get_game_status() == {
        "game_over": False,
        "result": "*",
        "reason": None,
        "claimable_draws": [],
    }


@pytest.mark.parametrize(
    "fen, result",
    [
        (
            "7k/6Q1/5K2/8/8/8/8/8 b - - 0 1",
            "1-0",
        ),
        (
            "8/8/8/8/8/5k2/6q1/7K w - - 0 1",
            "0-1",
        ),
    ],
)
def test_checkmate(fen, result):
    gs = load_fen(fen)
    status = gs.get_game_status()

    assert status["game_over"]
    assert status["result"] == result
    assert status["reason"] == "checkmate"


def test_stalemate():
    gs = load_fen(
        "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1"
    )

    status = gs.get_game_status()

    assert status["game_over"]
    assert status["result"] == "1/2-1/2"
    assert status["reason"] == "stalemate"


def test_insufficient_material():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K7 w - - 0 1"
    )

    status = gs.get_game_status()

    assert status["game_over"]
    assert status["result"] == "1/2-1/2"
    assert status["reason"] == "insufficient_material"


def test_fifty_move_rule_is_claimable():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 100 100"
    )

    status = gs.get_game_status()

    assert not status["game_over"]
    assert "fifty_move_rule" in status["claimable_draws"]


def test_seventy_five_move_rule_is_automatic():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 150 100"
    )

    status = gs.get_game_status()

    assert status["game_over"]
    assert status["result"] == "1/2-1/2"
    assert status["reason"] == "seventy_five_move_rule"
    assert status["claimable_draws"] == []


def test_threefold_repetition_is_claimable():
    gs = GameState()

    for _ in range(2):
        knight_cycle(gs)

    status = gs.get_game_status()

    assert not status["game_over"]
    assert "threefold_repetition" in status["claimable_draws"]


def test_fivefold_repetition_is_automatic():
    gs = GameState()

    for _ in range(4):
        knight_cycle(gs)

    status = gs.get_game_status()

    assert status["game_over"]
    assert status["result"] == "1/2-1/2"
    assert status["reason"] == "fivefold_repetition"
    assert status["claimable_draws"] == []


def test_checkmate_overrides_seventy_five_move_rule():
    gs = load_fen(
        "7k/6Q1/5K2/8/8/8/8/8 b - - 150 100"
    )

    status = gs.get_game_status()

    assert status["game_over"]
    assert status["result"] == "1-0"
    assert status["reason"] == "checkmate"


def test_multiple_claimable_draws():
    gs = load_fen(
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/"
        "RNBQKBNR w KQkq - 100 100"
    )

    knight_cycle(gs)
    knight_cycle(gs)

    status = gs.get_game_status()

    assert not status["game_over"]

    assert set(status["claimable_draws"]) == {
        "fifty_move_rule",
        "threefold_repetition",
    }


def test_undo_restores_ongoing_game():
    gs = GameState()

    for _ in range(4):
        knight_cycle(gs)

    assert gs.get_game_status()["game_over"]

    gs.undo_move()

    assert not gs.get_game_status()["game_over"]


def test_game_status_preserves_position_history():
    gs = GameState()

    knight_cycle(gs)

    original_key = gs.get_position_key()
    original_history = gs.position_history[:]
    original_counts = gs.position_counts.copy()

    gs.get_game_status()

    assert gs.get_position_key() == original_key
    assert gs.position_history == original_history
    assert gs.position_counts == original_counts
    


def test_stalemate_overrides_move_rule():
    gs = load_fen(
        "7k/5Q2/6K1/8/8/8/8/8 b - - 150 100"
    )

    status = gs.get_game_status()

    assert status["game_over"]
    assert status["reason"] == "stalemate"
    assert status["claimable_draws"] == []


def test_check_does_not_mean_checkmate():
    gs = load_fen(
        "4k3/8/8/8/8/8/4R3/K7 b - - 0 1"
    )

    status = gs.get_game_status()

    assert gs.inCheck
    assert not status["game_over"]


def test_repeated_status_calls_are_consistent():
    gs = GameState()

    first_status = gs.get_game_status()

    for _ in range(10):
        assert gs.get_game_status() == first_status

    assert gs.get_repetition_count() == 1
    assert len(gs.position_history) == 1


def test_game_status_preserves_move_counters():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 42 25"
    )

    gs.get_game_status()

    assert gs.halfmove_clock == 42
    assert gs.fullmove_number == 25
    assert gs.move_counter_log == [(42, 25)]

