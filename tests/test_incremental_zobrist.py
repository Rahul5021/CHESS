
import pytest

from chess_engine import GameState
from fen import load_fen

from zobrist import (
    compute_zobrist_hash,
    update_piece_hash,
    castling_hash,
    en_passant_hash,
    SIDE_TO_MOVE_KEY,
)


def verify_incremental_update(gs, move):
    original_hash = compute_zobrist_hash(gs)

    updated_hash = original_hash

    # Remove old position metadata.
    updated_hash ^= castling_hash(
        gs.currentCastleRights
    )

    updated_hash ^= en_passant_hash(
        gs.get_legal_en_passant_target()
    )

    # Incrementally update piece placement.
    updated_hash = update_piece_hash(
        updated_hash, move
    )

    # Make the actual move.
    gs.make_move(move)

    # Add new position metadata.
    updated_hash ^= castling_hash(
        gs.currentCastleRights
    )

    updated_hash ^= en_passant_hash(
        gs.get_legal_en_passant_target()
    )

    updated_hash ^= SIDE_TO_MOVE_KEY

    # Compare incremental and full computation.
    assert updated_hash == compute_zobrist_hash(gs)

    gs.undo_move()

    assert compute_zobrist_hash(gs) == original_hash


def test_starting_position_moves():
    gs = GameState()

    for move in gs.get_valid_moves():
        verify_incremental_update(gs, move)


@pytest.mark.parametrize(
    "fen",
    [
        # White castling.
        "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",

        # Black castling.
        "r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 0 1",

        # White promotion.
        "7k/P7/8/8/8/8/8/7K w - - 0 1",

        # Black promotion.
        "7k/8/8/8/8/8/p7/7K b - - 0 1",

        # White capture promotion.
        "1r5k/P7/8/8/8/8/8/7K w - - 0 1",

        # Black capture promotion.
        "7k/8/8/8/8/8/p7/1R5K b - - 0 1",

        # White en passant.
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1",

        # Black en passant.
        "4k3/8/8/8/3Pp3/8/8/7K b - d3 0 1",

        # White can create legal en passant.
        "7k/8/8/8/3p4/8/4P3/4K3 w - - 0 1",

        # Black can create legal en passant.
        "4k3/4p3/8/3P4/8/8/8/7K b - - 0 1",

        # Complex middlegame.
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/"
        "1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
    ],
)
def test_incremental_hash_special_positions(fen):
    gs = load_fen(fen)

    for move in gs.get_valid_moves():
        verify_incremental_update(gs, move)
