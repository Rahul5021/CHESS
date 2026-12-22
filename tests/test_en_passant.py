
from fen import load_fen


def get_en_passant_moves(gs):
    return [
        move for move in gs.get_valid_moves()
        if move.is_en_passant_move
    ]


def test_white_en_passant():
    gs = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1"
    )

    moves = get_en_passant_moves(gs)

    assert len(moves) == 1

    gs.make_move(moves[0])

    assert gs.board[2][3] == "wp"
    assert gs.board[3][3] == "--"
    assert gs.board[3][4] == "--"


def test_black_en_passant():
    gs = load_fen(
        "4k3/8/8/8/3Pp3/8/8/7K b - d3 0 1"
    )

    moves = get_en_passant_moves(gs)

    assert len(moves) == 1

    gs.make_move(moves[0])

    assert gs.board[5][3] == "bp"
    assert gs.board[4][3] == "--"
    assert gs.board[4][4] == "--"


def test_en_passant_undo():
    gs = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1"
    )

    original_board = [row.copy() for row in gs.board]
    original_target = gs.enPassantPossible

    move = get_en_passant_moves(gs)[0]

    gs.make_move(move)
    gs.undo_move()

    assert gs.board == original_board
    assert gs.enPassantPossible == original_target
    assert gs.whiteToMove
    assert len(gs.moveLog) == 0


def test_en_passant_expires():
    gs = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1"
    )

    king_move = next(
        move for move in gs.get_valid_moves()
        if move.piece_moved == "wK"
    )

    gs.make_move(king_move)

    assert gs.enPassantPossible == ()


def test_illegal_en_passant_exposes_king():
    gs = load_fen(
        "7k/8/8/r4pPK/8/8/8/8 w - f6 0 1"
    )

    assert len(get_en_passant_moves(gs)) == 0


def test_en_passant_removes_check():
    gs = load_fen(
        "7k/8/8/3pP3/4K3/8/8/8 w - d6 0 1"
    )

    moves = get_en_passant_moves(gs)

    assert gs.inCheck
    assert len(moves) == 1

    gs.make_move(moves[0])

    assert not gs.is_square_attacked(
        *gs.whiteKingLocation, "b"
    )


def test_en_passant_without_target():
    gs = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - - 0 1"
    )

    assert len(get_en_passant_moves(gs)) == 0
    


def test_black_en_passant_removes_check():
    gs = load_fen(
        "8/8/8/4k3/3Pp3/8/8/7K b - d3 0 1"
    )

    moves = get_en_passant_moves(gs)

    assert gs.inCheck
    assert len(moves) == 1

    gs.make_move(moves[0])

    assert not gs.is_square_attacked(
        *gs.blackKingLocation, "w"
    )


def test_en_passant_simulation_preserves_state():
    gs = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1"
    )

    move = get_en_passant_moves(gs)[0]

    board_before = [row.copy() for row in gs.board]
    turn_before = gs.whiteToMove
    target_before = gs.enPassantPossible
    history_before = gs.moveLog.copy()

    assert gs.is_en_passant_safe(move)

    assert gs.board == board_before
    assert gs.whiteToMove == turn_before
    assert gs.enPassantPossible == target_before
    assert gs.moveLog == history_before

