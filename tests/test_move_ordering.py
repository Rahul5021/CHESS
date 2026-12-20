
import pytest

from chess_ai import (
    move_ordering_score,
    order_moves,
    search_best_move,
)
from chess_engine import GameState
from fen import load_fen


def test_quiet_move_score():
    gs = GameState()

    moves = gs.get_valid_moves()

    for move in moves:
        assert move_ordering_score(move) == 0


@pytest.mark.parametrize(
    "fen",
    [
        "7k/8/8/3q4/8/8/8/K2R4 w - - 0 1",
        "k2r4/8/8/8/3Q4/8/8/7K b - - 0 1",
    ],
)
def test_captures_before_quiet_moves(fen):
    gs = load_fen(fen)

    moves = order_moves(gs.get_valid_moves())

    assert moves[0].is_piece_capture

    scores = [
        move_ordering_score(move)
        for move in moves
    ]

    assert scores == sorted(
        scores, reverse=True
    )


def test_most_valuable_victim():
    gs = load_fen(
        "7k/8/2q1r3/3P4/8/8/8/K7 w - - 0 1"
    )

    captures = [
        move for move in gs.get_valid_moves()
        if move.is_piece_capture
    ]

    ordered = order_moves(captures)

    assert len(ordered) == 2
    assert ordered[0].piece_captured == "bQ"
    assert ordered[1].piece_captured == "bR"


def test_least_valuable_attacker():
    gs = load_fen(
        "7k/8/8/3q4/2P5/8/8/K2R4 w - - 0 1"
    )

    captures = [
        move for move in gs.get_valid_moves()
        if move.is_piece_capture
    ]

    ordered = order_moves(captures)

    assert len(ordered) == 2
    assert ordered[0].piece_moved == "wp"
    assert ordered[1].piece_moved == "wR"


@pytest.mark.parametrize(
    "fen",
    [
        "7k/P7/8/8/8/8/8/7K w - - 0 1",
        "7k/8/8/8/8/8/p7/7K b - - 0 1",
    ],
)
def test_promotion_ordering(fen):
    gs = load_fen(fen)

    ordered = order_moves(gs.get_valid_moves())

    assert ordered[0].is_pawn_promotion
    assert ordered[0].promotion_choice == "Q"

    promotions = [
        move for move in ordered
        if move.is_pawn_promotion
    ]

    choices = [
        move.promotion_choice
        for move in promotions
    ]

    assert choices[0] == "Q"
    assert choices[1] == "R"
    assert set(choices[2:]) == {"B", "N"}


def test_capture_promotion_priority():
    gs = load_fen(
        "1r5k/P7/8/8/8/8/8/7K w - - 0 1"
    )

    ordered = order_moves(gs.get_valid_moves())

    best = ordered[0]

    assert best.is_piece_capture
    assert best.is_pawn_promotion
    assert best.promotion_choice == "Q"


def test_en_passant_ordering():
    gs = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1"
    )

    ordered = order_moves(gs.get_valid_moves())

    assert ordered[0].is_en_passant_move
    assert move_ordering_score(ordered[0]) == 1009


def test_ordering_preserves_all_moves():
    gs = GameState()

    original = gs.get_valid_moves()
    ordered = order_moves(original)

    assert len(ordered) == len(original)
    assert set(ordered) == set(original)


def test_ordering_does_not_modify_input():
    gs = load_fen(
        "7k/8/8/3q4/8/8/8/K2R4 w - - 0 1"
    )

    original = gs.get_valid_moves()
    snapshot = original[:]

    ordered = order_moves(original)

    assert original == snapshot
    assert ordered is not original


def test_ordering_preserves_engine_state():
    gs = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1"
    )

    moves = gs.get_valid_moves()

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash
    original_history = gs.position_history[:]
    original_counts = gs.position_counts.copy()

    order_moves(moves)

    assert gs.get_position_key() == original_key
    assert gs.zobrist_hash == original_hash
    assert gs.position_history == original_history
    assert gs.position_counts == original_counts
    assert len(gs.moveLog) == 0


def test_empty_move_list():
    assert order_moves([]) == []
    
    


SEARCH_POSITIONS = [
    # Starting position.
    "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",

    # Kiwipete.
    "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",

    # White mate in one.
    "7k/8/5KQ1/8/8/8/8/8 w - - 0 1",

    # Black mate in one.
    "8/8/8/8/8/5kq1/8/7K b - - 0 1",

    # White material capture.
    "7k/8/8/3q4/8/8/8/K2R4 w - - 0 1",

    # Black material capture.
    "k2r4/8/8/8/3Q4/8/8/7K b - - 0 1",

    # Pawn promotion.
    "7k/P7/8/8/8/8/8/7K w - - 0 1",

    # En passant.
    "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1",
]


@pytest.mark.parametrize("fen", SEARCH_POSITIONS)
@pytest.mark.parametrize("depth", [1, 2, 3])
def test_ordered_search_score_equivalence(fen, depth):
    unordered_gs = load_fen(fen)
    ordered_gs = load_fen(fen)

    unordered_move, unordered_score, _ = search_best_move(
        unordered_gs,
        depth=depth,
        use_move_ordering=False,
    )

    ordered_move, ordered_score, _ = search_best_move(
        ordered_gs,
        depth=depth,
        use_move_ordering=True,
    )

    assert ordered_score == pytest.approx(
        unordered_score
    )

    assert unordered_move in unordered_gs.get_valid_moves()
    assert ordered_move in ordered_gs.get_valid_moves()


def test_ordered_search_reduces_capture_nodes():
    fen = "7k/8/8/3q4/8/8/8/K2R4 w - - 0 1"

    _, _, unordered_stats = search_best_move(
        load_fen(fen),
        depth=3,
        use_move_ordering=False,
    )

    _, _, ordered_stats = search_best_move(
        load_fen(fen),
        depth=3,
        use_move_ordering=True,
    )

    assert ordered_stats["nodes"] < unordered_stats["nodes"]


def test_ordered_search_preserves_state():
    gs = GameState()

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash
    original_history = gs.position_history[:]
    original_counts = gs.position_counts.copy()
    original_hash_log = gs.zobrist_hash_log[:]

    search_best_move(
        gs,
        depth=3,
        use_move_ordering=True,
    )

    assert gs.get_position_key() == original_key
    assert gs.zobrist_hash == original_hash
    assert gs.position_history == original_history
    assert gs.position_counts == original_counts
    assert gs.zobrist_hash_log == original_hash_log
    assert len(gs.moveLog) == 0

