
import pytest

from chess_ai import (
    piece_score,
    piece_position_scores,
    CHECKMATE,
    STALEMATE,
    score_board,
    evaluate_pawn_structure,
    search_best_move,
    piece_position_scores_cp,
    convert_position_tables_to_centipawns,
)

from fen import load_fen
from benchmark_evaluation import POSITIONS


EXPECTED_STATIC_SCORES = {
    "Starting position": 0,
    "White pawn advantage": 90,
    "Black pawn advantage": -90,
    "White queen advantage": 930,
    "Black queen advantage": -930,
    "Kiwipete": 90,
    "White mate in one": 940,
    "Black mate in one": -940,
    "White material capture": -390,
    "Black material capture": 390,
}


EXPECTED_SEARCH_SCORES = {
    "Starting position": 100,
    "White pawn advantage": 110,
    "Black pawn advantage": 100,
    "White queen advantage": 985,
    "Black queen advantage": 985,
    "Kiwipete": 610,
    "White mate in one": 99999,
    "Black mate in one": 99999,
    "White material capture": 580,
    "Black material capture": 580,
}


def test_material_values():
    assert piece_score == {
        "K": 0,
        "Q": 900,
        "R": 500,
        "B": 300,
        "N": 300,
        "p": 100,
    }


def test_terminal_constants():
    assert CHECKMATE == 100000
    assert STALEMATE == 0


def test_piece_square_table_integer_values():
    for table in piece_position_scores_cp.values():
        for row in table:
            for value in row:
                assert type(value) is int


@pytest.mark.parametrize("name", POSITIONS.keys())
def test_static_evaluation_equivalence(name):
    gs = load_fen(POSITIONS[name])

    gs.get_valid_moves()

    score = score_board(gs)

    assert type(score) is int
    assert score == EXPECTED_STATIC_SCORES[name]


@pytest.mark.parametrize("name", POSITIONS.keys())
def test_search_evaluation_equivalence(name):
    gs = load_fen(POSITIONS[name])

    move, score, stats = search_best_move(
        gs,
        depth=3,
    )

    assert type(score) is int
    assert score == EXPECTED_SEARCH_SCORES[name]
    assert move in gs.get_valid_moves()


@pytest.mark.parametrize("name", POSITIONS.keys())
def test_pawn_structure_integer_score(name):
    gs = load_fen(POSITIONS[name])

    score = evaluate_pawn_structure(gs)

    assert type(score) is int


@pytest.mark.parametrize(
    "fen,expected_score",
    [
        (
            "7k/6Q1/5K2/8/8/8/8/8 b - - 0 1",
            100000,
        ),
        (
            "8/8/8/8/8/5k2/6q1/7K w - - 0 1",
            -100000,
        ),
        (
            "7k/8/4K1Q1/8/8/8/8/8 b - - 0 1",
            0,
        ),
    ],
)
def test_static_terminal_scores(fen, expected_score):
    gs = load_fen(fen)

    gs.get_valid_moves()

    score = score_board(gs)

    assert type(score) is int
    assert score == expected_score
    


def test_position_table_conversion_preserves_values():
    for piece, table in piece_position_scores.items():
        for row_index, row in enumerate(table):
            for col_index, value in enumerate(row):
                converted_value = piece_position_scores_cp[
                    piece
                ][row_index][col_index]

                assert converted_value == value * 10


def test_position_table_conversion_preserves_dimensions():
    assert (
        piece_position_scores.keys()
        == piece_position_scores_cp.keys()
    )

    for table in piece_position_scores_cp.values():
        assert len(table) == 8

        for row in table:
            assert len(row) == 8


def test_fractional_position_table_conversion():
    tables = {
        "N": [[0, 0.5, 1, 1.5, -0.5, -1.5]]
    }

    converted = convert_position_tables_to_centipawns(
        tables
    )

    assert converted == {
        "N": [[0, 5, 10, 15, -5, -15]]
    }


def test_position_table_conversion_preserves_original():
    tables = {"N": [[0, 1.5, -1.5]]}

    convert_position_tables_to_centipawns(tables)

    assert tables == {"N": [[0, 1.5, -1.5]]}


def test_position_table_rejects_inexact_conversion():
    tables = {"N": [[0.125]]}

    with pytest.raises(ValueError):
        convert_position_tables_to_centipawns(tables)

