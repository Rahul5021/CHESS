
import random

import pytest

from chess_engine import GameState
from fen import load_fen
from zobrist import compute_zobrist_hash


def assert_hash_consistency(gs):
    assert (
        gs.zobrist_hash
        == compute_zobrist_hash(gs)
    )

    assert (
        gs.zobrist_hash_log[-1]
        == gs.zobrist_hash
    )

    assert (
        len(gs.zobrist_hash_log)
        == len(gs.moveLog) + 1
    )


def test_initial_hash():
    gs = GameState()

    assert_hash_consistency(gs)


def test_fen_initialises_hash():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 42 25"
    )

    assert_hash_consistency(gs)

    assert len(gs.zobrist_hash_log) == 1


def test_all_starting_moves():
    gs = GameState()

    original_hash = gs.zobrist_hash

    for move in gs.get_valid_moves():
        gs.make_move(move)

        assert_hash_consistency(gs)

        gs.undo_move()

        assert_hash_consistency(gs)

        assert gs.zobrist_hash == original_hash


@pytest.mark.parametrize(
    "fen",
    [
        # White and black castling.
        "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
        "r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 0 1",

        # White and black promotion.
        "7k/P7/8/8/8/8/8/7K w - - 0 1",
        "7k/8/8/8/8/8/p7/7K b - - 0 1",

        # Capture promotions.
        "1r5k/P7/8/8/8/8/8/7K w - - 0 1",
        "7k/8/8/8/8/8/p7/1R5K b - - 0 1",

        # En passant.
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1",
        "4k3/8/8/8/3Pp3/8/8/7K b - d3 0 1",

        # Creation of legal en passant.
        "7k/8/8/8/3p4/8/4P3/4K3 w - - 0 1",
        "4k3/4p3/8/3P4/8/8/8/7K b - - 0 1",

        # Kiwipete.
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/"
        "1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
    ],
)
def test_special_position_hashes(fen):
    gs = load_fen(fen)

    original_hash = gs.zobrist_hash

    for move in gs.get_valid_moves():
        gs.make_move(move)

        assert_hash_consistency(gs)

        gs.undo_move()

        assert_hash_consistency(gs)

        assert gs.zobrist_hash == original_hash


def test_undo_without_moves():
    gs = GameState()

    original_hash = gs.zobrist_hash

    gs.undo_move()

    assert_hash_consistency(gs)

    assert gs.zobrist_hash == original_hash


def test_move_generation_preserves_hash():
    gs = GameState()

    original_hash = gs.zobrist_hash
    original_log = gs.zobrist_hash_log[:]

    for _ in range(10):
        gs.get_valid_moves()

    assert gs.zobrist_hash == original_hash
    assert gs.zobrist_hash_log == original_log

    assert_hash_consistency(gs)


def test_repeated_position_has_same_hash():
    gs = GameState()

    original_hash = gs.zobrist_hash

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

        assert_hash_consistency(gs)

    assert gs.zobrist_hash == original_hash


@pytest.mark.parametrize("seed", [42, 123, 2027])
def test_random_game_and_complete_undo(seed):
    rng = random.Random(seed)

    gs = GameState()

    original_hash = gs.zobrist_hash
    original_key = gs.get_position_key()

    moves_played = 0

    for _ in range(100):
        if gs.get_game_status()["game_over"]:
            break

        moves = gs.get_valid_moves()

        if not moves:
            break

        move = rng.choice(moves)

        gs.make_move(move)

        moves_played += 1

        assert_hash_consistency(gs)

    for _ in range(moves_played):
        gs.undo_move()

        assert_hash_consistency(gs)

    assert gs.zobrist_hash == original_hash
    assert gs.get_position_key() == original_key

    assert len(gs.zobrist_hash_log) == 1
    assert gs.get_repetition_count() == 1


def test_make_move_calculates_en_passant_once(
    monkeypatch,
):
    gs = GameState()

    move = gs.get_valid_moves()[0]

    original_method = (
        gs.get_legal_en_passant_target
    )

    calls = 0

    def counted_method():
        nonlocal calls

        calls += 1

        return original_method()

    monkeypatch.setattr(
        gs,
        "get_legal_en_passant_target",
        counted_method,
    )

    gs.make_move(move)

    assert calls == 1


def test_cached_en_passant_metadata():
    gs = load_fen(
        "7k/8/8/8/3p4/8/4P3/4K3 w - - 0 1"
    )

    original_hash = gs.zobrist_hash

    # White plays e2-e4, creating legal en passant.
    move = next(
        move for move in gs.get_valid_moves()
        if (move.start_row, move.start_cols) == (6, 4)
        and (move.end_row, move.end_cols) == (4, 4)
    )

    gs.make_move(move)

    assert gs.position_history[-1][3] == (5, 4)

    assert_hash_consistency(gs)

    # Black captures en passant.
    move = next(
        move for move in gs.get_valid_moves()
        if move.is_en_passant_move
    )

    gs.make_move(move)

    assert gs.position_history[-1][3] == ()

    assert_hash_consistency(gs)

    gs.undo_move()

    assert gs.position_history[-1][3] == (5, 4)

    assert_hash_consistency(gs)

    gs.undo_move()

    assert gs.zobrist_hash == original_hash

    assert_hash_consistency(gs)
