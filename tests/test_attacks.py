
from fen import load_fen


def test_pawn_attacks_empty_diagonal_squares():
    gs = load_fen(
        "7k/8/8/3p4/8/8/8/7K w - - 0 1"
    )

    assert gs.square_under_attack(4, 2)
    assert gs.square_under_attack(4, 4)


def test_pawn_does_not_attack_forward():
    gs = load_fen(
        "7k/8/8/3p4/8/8/8/7K w - - 0 1"
    )

    assert not gs.square_under_attack(4, 3)


def test_knight_attack():
    gs = load_fen(
        "7k/8/8/3n4/8/8/8/7K w - - 0 1"
    )

    assert gs.square_under_attack(5, 4)
    assert not gs.square_under_attack(4, 3)


def test_rook_attack_blocked_by_piece():
    gs = load_fen(
        "r6k/8/p7/8/8/8/8/7K w - - 0 1"
    )

    assert gs.square_under_attack(1, 0)
    assert not gs.square_under_attack(3, 0)


def test_pinned_piece_still_attacks():
    gs = load_fen(
        "4k3/4n3/8/8/8/8/8/K3R3 w - - 0 1"
    )

    assert gs.square_under_attack(3, 5)


def test_castling_through_pawn_attack():
    gs = load_fen(
        "k7/8/8/8/8/8/4p3/4K2R w K - 0 1"
    )

    moves = gs.get_valid_moves()

    assert not any(
        move.is_castle_move for move in moves
    )


def test_attack_detection_preserves_turn():
    gs = load_fen(
        "7k/8/8/3p4/8/8/8/7K w - - 0 1"
    )

    original_turn = gs.whiteToMove

    gs.square_under_attack(4, 2)

    assert gs.whiteToMove == original_turn
    


def test_white_pawn_attacks():
    gs = load_fen(
        "7k/8/8/8/3P4/8/8/7K b - - 0 1"
    )

    assert gs.square_under_attack(3, 2)
    assert gs.square_under_attack(3, 4)
    assert not gs.square_under_attack(3, 3)


def test_king_attacks_adjacent_square():
    gs = load_fen(
        "8/8/8/3k4/8/8/8/7K w - - 0 1"
    )

    assert gs.square_under_attack(4, 3)
    assert gs.square_under_attack(4, 4)
    assert not gs.square_under_attack(5, 3)


def test_bishop_attacks():
    gs = load_fen(
        "7k/8/8/3b4/8/8/8/7K w - - 0 1"
    )

    assert gs.square_under_attack(5, 5)
    assert gs.square_under_attack(1, 1)
    assert not gs.square_under_attack(4, 3)


def test_queen_attacks():
    gs = load_fen(
        "7k/8/8/3q4/8/8/8/7K w - - 0 1"
    )

    assert gs.square_under_attack(3, 0)
    assert gs.square_under_attack(0, 3)
    assert gs.square_under_attack(5, 5)


def test_legal_castling_remains_available():
    gs = load_fen(
        "k7/8/8/8/8/8/8/4K2R w K - 0 1"
    )

    castles = [
        move for move in gs.get_valid_moves()
        if move.is_castle_move
    ]

    assert len(castles) == 1
    assert castles[0].end_cols == 6


def test_attack_detection_preserves_state():
    gs = load_fen(
        "4k3/4n3/8/8/8/8/8/K3R3 w - - 0 1"
    )

    board_before = [row.copy() for row in gs.board]
    pins_before = gs.pins.copy()
    checks_before = gs.checks.copy()
    turn_before = gs.whiteToMove

    gs.square_under_attack(3, 5)

    assert gs.board == board_before
    assert gs.pins == pins_before
    assert gs.checks == checks_before
    assert gs.whiteToMove == turn_before

