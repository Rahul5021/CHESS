
import pytest

from fen import load_fen


@pytest.mark.parametrize(
    "fen, colour, start_row, end_row",
    [
        ("7k/P7/8/8/8/8/8/7K w - - 0 1", "w", 1, 0),
        ("7k/8/8/8/8/8/p7/7K b - - 0 1", "b", 6, 7),
    ],
)
def test_promotion(fen, colour, start_row, end_row):
    gs = load_fen(fen)

    promotions = [
        move
        for move in gs.get_valid_moves()
        if move.is_pawn_promotion
    ]

    assert len(promotions) == 4

    assert {m.promotion_choice for m in promotions} == {
        "Q", "R", "B", "N"
    }

    assert len(set(promotions)) == 4

    for move in promotions:
        gs.make_move(move)

        assert gs.board[end_row][0] == (
            colour + move.promotion_choice
        )

        gs.undo_move()

        assert gs.board[start_row][0] == colour + "p"
        assert gs.board[end_row][0] == "--"


def test_capture_promotion():
    gs = load_fen(
        "1r5k/P7/8/8/8/8/8/7K w - - 0 1"
    )

    promotions = [
        move
        for move in gs.get_valid_moves()
        if move.is_pawn_promotion
    ]

    assert len(promotions) == 8

    captures = [
        move for move in promotions
        if move.is_piece_capture
    ]

    assert len(captures) == 4

    for move in captures:
        gs.make_move(move)

        assert gs.board[0][1] == (
            "w" + move.promotion_choice
        )

        gs.undo_move()

        assert gs.board[1][0] == "wp"
        assert gs.board[0][1] == "bR"
