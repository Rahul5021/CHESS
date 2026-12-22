
import pytest

from fen import load_fen


@pytest.mark.parametrize(
    "halfmove_clock, expected",
    [
        (0, False),
        (50, False),
        (99, False),
        (100, True),
        (101, True),
        (149, True),
        (150, True),
    ],
)
def test_fifty_move_rule(halfmove_clock, expected):
    gs = load_fen(
        f"7k/8/8/8/8/8/8/K2R4 w - - {halfmove_clock} 100"
    )

    assert gs.is_fifty_move_rule() == expected


@pytest.mark.parametrize(
    "halfmove_clock, expected",
    [
        (0, False),
        (99, False),
        (100, False),
        (149, False),
        (150, True),
        (151, True),
    ],
)
def test_seventy_five_move_rule(halfmove_clock, expected):
    gs = load_fen(
        f"7k/8/8/8/8/8/8/K2R4 w - - {halfmove_clock} 100"
    )

    assert gs.is_seventy_five_move_rule() == expected


def test_fifty_move_threshold_after_move():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 99 100"
    )

    assert not gs.is_fifty_move_rule()

    move = next(
        move for move in gs.get_valid_moves()
        if move.piece_moved == "wR"
    )

    gs.make_move(move)

    assert gs.halfmove_clock == 100
    assert gs.is_fifty_move_rule()

    gs.undo_move()

    assert not gs.is_fifty_move_rule()


def test_seventy_five_move_threshold_after_move():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 149 100"
    )

    assert not gs.is_seventy_five_move_rule()

    move = next(
        move for move in gs.get_valid_moves()
        if move.piece_moved == "wR"
    )

    gs.make_move(move)

    assert gs.halfmove_clock == 150
    assert gs.is_seventy_five_move_rule()

    gs.undo_move()

    assert not gs.is_seventy_five_move_rule()


def test_pawn_move_removes_draw_threshold():
    gs = load_fen(
        "7k/8/8/8/8/8/2P5/K7 w - - 100 100"
    )

    assert gs.is_fifty_move_rule()

    move = next(
        move for move in gs.get_valid_moves()
        if move.piece_moved == "wp"
    )

    gs.make_move(move)

    assert gs.halfmove_clock == 0
    assert not gs.is_fifty_move_rule()

    gs.undo_move()

    assert gs.is_fifty_move_rule()
