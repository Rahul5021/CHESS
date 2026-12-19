
import pytest

from fen import load_fen


@pytest.mark.parametrize(
    "fen",
    [
        # King vs King
        "7k/8/8/8/8/8/8/K7 w - - 0 1",

        # King and Bishop vs King
        "7k/8/8/8/8/8/2B5/K7 w - - 0 1",

        # King and Knight vs King
        "7k/8/8/8/8/8/2N5/K7 w - - 0 1",

        # King vs King and Bishop
        "6bk/8/8/8/8/8/8/K7 w - - 0 1",

        # King vs King and Knight
        "6nk/8/8/8/8/8/8/K7 w - - 0 1",

        # Bishops on same-coloured squares
        "7k/5b2/8/8/8/8/2B5/K7 w - - 0 1",
    ],
)
def test_insufficient_material(fen):
    gs = load_fen(fen)

    assert gs.is_insufficient_material()


@pytest.mark.parametrize(
    "fen",
    [
        # King and Pawn vs King
        "7k/8/8/8/8/8/2P5/K7 w - - 0 1",

        # King and Rook vs King
        "7k/8/8/8/8/8/2R5/K7 w - - 0 1",

        # King and Queen vs King
        "7k/8/8/8/8/8/2Q5/K7 w - - 0 1",

        # King, Bishop and Knight vs King
        "7k/8/8/8/8/8/2BN4/K7 w - - 0 1",

        # King and two Knights vs King
        "7k/8/8/8/8/8/2NN4/K7 w - - 0 1",

        # Bishops on opposite-coloured squares
        "7k/4b3/8/8/8/8/2B5/K7 w - - 0 1",

        # Knight vs Knight
        "7k/5n2/8/8/8/8/2N5/K7 w - - 0 1",

        # Bishop vs Knight
        "7k/5n2/8/8/8/8/2B5/K7 w - - 0 1",
    ],
)
def test_sufficient_material(fen):
    gs = load_fen(fen)

    assert not gs.is_insufficient_material()
