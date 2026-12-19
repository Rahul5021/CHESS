
from fen import load_fen


def test_identical_positions():
    fen = "7k/8/8/8/8/8/8/K2R4 w - - 0 1"

    gs1 = load_fen(fen)
    gs2 = load_fen(fen)

    assert gs1.get_position_key() == gs2.get_position_key()


def test_different_piece_placement():
    gs1 = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/8/8/8/8/K3R3 w - - 0 1"
    )

    assert gs1.get_position_key() != gs2.get_position_key()


def test_different_side_to_move():
    gs1 = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/8/8/8/8/K2R4 b - - 0 1"
    )

    assert gs1.get_position_key() != gs2.get_position_key()


def test_different_castling_rights():
    gs1 = load_fen(
        "k7/8/8/8/8/8/8/4K2R w K - 0 1"
    )

    gs2 = load_fen(
        "k7/8/8/8/8/8/8/4K2R w - - 0 1"
    )

    assert gs1.get_position_key() != gs2.get_position_key()


def test_move_counters_do_not_affect_identity():
    gs1 = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 42 25"
    )

    assert gs1.get_position_key() == gs2.get_position_key()


def test_legal_en_passant_affects_identity():
    gs1 = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - - 0 1"
    )

    assert gs1.get_position_key() != gs2.get_position_key()


def test_unavailable_en_passant_ignored():
    gs1 = load_fen(
        "7k/8/8/3p4/8/8/8/4K3 w - d6 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/3p4/8/8/8/4K3 w - - 0 1"
    )

    assert gs1.get_position_key() == gs2.get_position_key()


def test_illegal_en_passant_ignored():
    gs1 = load_fen(
        "7k/8/8/r4pPK/8/8/8/8 w - f6 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/r4pPK/8/8/8/8 w - - 0 1"
    )

    assert gs1.get_position_key() == gs2.get_position_key()


def test_position_key_is_hashable():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 0 1"
    )

    key = gs.get_position_key()

    positions = {key: 1}

    assert positions[key] == 1


def test_undo_restores_position_key():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 0 1"
    )

    original_key = gs.get_position_key()

    move = gs.get_valid_moves()[0]
    gs.make_move(move)

    assert gs.get_position_key() != original_key

    gs.undo_move()

    assert gs.get_position_key() == original_key


def test_position_key_preserves_state():
    gs = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 1"
    )

    original_board = [row[:] for row in gs.board]
    original_turn = gs.whiteToMove
    original_ep = gs.enPassantPossible
    original_log = gs.moveLog[:]

    gs.get_position_key()

    assert gs.board == original_board
    assert gs.whiteToMove == original_turn
    assert gs.enPassantPossible == original_ep
    assert gs.moveLog == original_log


def test_black_legal_en_passant_affects_identity():
    gs1 = load_fen(
        "4k3/8/8/8/3Pp3/8/8/7K b - d3 0 1"
    )

    gs2 = load_fen(
        "4k3/8/8/8/3Pp3/8/8/7K b - - 0 1"
    )

    assert gs1.get_position_key() != gs2.get_position_key()


def test_en_passant_removing_check_affects_identity():
    gs1 = load_fen(
        "7k/8/8/3pP3/4K3/8/8/8 w - d6 0 1"
    )

    gs2 = load_fen(
        "7k/8/8/3pP3/4K3/8/8/8 w - - 0 1"
    )

    assert gs1.get_position_key() != gs2.get_position_key()


def test_position_key_is_immutable_snapshot():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 0 1"
    )

    original_key = gs.get_position_key()
    original_hash = hash(original_key)

    move = gs.get_valid_moves()[0]
    gs.make_move(move)

    assert hash(original_key) == original_hash
    assert original_key != gs.get_position_key()

    gs.undo_move()

    assert original_key == gs.get_position_key()


def test_black_queenside_castling_rights_affect_identity():
    gs1 = load_fen(
        "r3k3/8/8/8/8/8/8/7K b q - 0 1"
    )

    gs2 = load_fen(
        "r3k3/8/8/8/8/8/8/7K b - - 0 1"
    )

    assert gs1.get_position_key() != gs2.get_position_key()
