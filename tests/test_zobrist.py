
from chess_engine import GameState
from fen import load_fen

from zobrist import (
    PIECE_KEYS,
    SIDE_TO_MOVE_KEY,
    CASTLING_KEYS,
    EN_PASSANT_KEYS,
    compute_zobrist_hash,
)


def test_hash_table_size():
    assert len(PIECE_KEYS) == 12

    assert all(
        len(keys) == 64
        for keys in PIECE_KEYS.values()
    )

    assert len(CASTLING_KEYS) == 4
    assert len(EN_PASSANT_KEYS) == 8


def test_keys_are_64_bit():
    keys = [
        key
        for piece_keys in PIECE_KEYS.values()
        for key in piece_keys
    ]

    keys.append(SIDE_TO_MOVE_KEY)
    keys.extend(CASTLING_KEYS.values())
    keys.extend(EN_PASSANT_KEYS)

    assert len(keys) == 781

    assert all(
        0 <= key < 2**64
        for key in keys
    )


def test_identical_positions():
    assert (
        compute_zobrist_hash(GameState())
        == compute_zobrist_hash(GameState())
    )


def test_different_piece_placement():
    gs1 = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/8/8/8/8/K3R3 w - - 0 1"
    )

    assert (
        compute_zobrist_hash(gs1)
        != compute_zobrist_hash(gs2)
    )


def test_side_to_move():
    gs1 = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/8/8/8/8/K2R4 b - - 0 1"
    )

    assert (
        compute_zobrist_hash(gs1)
        ^ compute_zobrist_hash(gs2)
    ) == SIDE_TO_MOVE_KEY


def test_castling_rights():
    gs1 = load_fen(
        "4k3/8/8/8/8/8/8/4K2R w K - 0 1"
    )

    gs2 = load_fen(
        "4k3/8/8/8/8/8/8/4K2R w - - 0 1"
    )

    assert (
        compute_zobrist_hash(gs1)
        ^ compute_zobrist_hash(gs2)
    ) == CASTLING_KEYS["wks"]


def test_move_counters_ignored():
    gs1 = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 42 25"
    )

    assert (
        compute_zobrist_hash(gs1)
        == compute_zobrist_hash(gs2)
    )


def test_legal_en_passant():
    gs1 = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - - 0 1"
    )

    assert (
        compute_zobrist_hash(gs1)
        ^ compute_zobrist_hash(gs2)
    ) == EN_PASSANT_KEYS[3]


def test_unavailable_en_passant_ignored():
    gs1 = load_fen(
        "7k/8/8/3p4/8/8/8/4K3 w - d6 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/3p4/8/8/8/4K3 w - - 0 1"
    )

    assert (
        compute_zobrist_hash(gs1)
        == compute_zobrist_hash(gs2)
    )


def test_illegal_en_passant_ignored():
    gs1 = load_fen(
        "7k/8/8/r4pPK/8/8/8/8 w - f6 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/r4pPK/8/8/8/8 w - - 0 1"
    )

    assert (
        compute_zobrist_hash(gs1)
        == compute_zobrist_hash(gs2)
    )


def test_make_and_undo_restores_hash():
    gs = GameState()
    original_hash = compute_zobrist_hash(gs)

    for move in gs.get_valid_moves():
        gs.make_move(move)

        assert (
            compute_zobrist_hash(gs)
            != original_hash
        )

        gs.undo_move()

        assert (
            compute_zobrist_hash(gs)
            == original_hash
        )


def test_hash_computation_preserves_state():
    gs = GameState()

    original_key = gs.get_position_key()
    original_history = gs.position_history[:]
    original_counts = gs.position_counts.copy()

    compute_zobrist_hash(gs)

    assert gs.get_position_key() == original_key
    assert gs.position_history == original_history
    assert gs.position_counts == original_counts
