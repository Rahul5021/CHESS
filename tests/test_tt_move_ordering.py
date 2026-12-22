
import pytest

from fen import load_fen, STARTING_FEN

from chess_ai import order_moves

from transposition_table import move_to_key


def find_move(gs, uci):

    files = "abcdefgh"

    start_col = files.index(uci[0])
    start_row = 8 - int(uci[1])

    end_col = files.index(uci[2])
    end_row = 8 - int(uci[3])

    promotion = (
        uci[4].upper()
        if len(uci) == 5
        else None
    )

    for move in gs.get_valid_moves():

        if move_to_key(move) == (
            start_row,
            start_col,
            end_row,
            end_col,
            promotion,
        ):
            return move

    raise ValueError(f"Move not found: {uci}")


def test_none_move_key():

    assert move_to_key(None) is None


def test_normal_move_key():

    gs = load_fen(STARTING_FEN)

    move = find_move(gs, "e2e4")

    assert move_to_key(move) == (
        6, 4, 4, 4, None
    )


def test_move_key_is_hashable():

    gs = load_fen(STARTING_FEN)

    move = find_move(gs, "e2e4")

    assert isinstance(
        hash(move_to_key(move)),
        int,
    )


def test_same_move_has_same_key():

    gs1 = load_fen(STARTING_FEN)
    gs2 = load_fen(STARTING_FEN)

    move1 = find_move(gs1, "e2e4")
    move2 = find_move(gs2, "e2e4")

    assert move_to_key(move1) == move_to_key(move2)


def test_different_moves_have_different_keys():

    gs = load_fen(STARTING_FEN)

    move1 = find_move(gs, "e2e4")
    move2 = find_move(gs, "d2d4")

    assert move_to_key(move1) != move_to_key(move2)


@pytest.mark.parametrize(
    "promotion",
    ["q", "r", "b", "n"],
)
def test_promotion_move_identity(promotion):

    gs = load_fen(
        "7k/P7/8/8/8/8/8/K7 w - - 0 1"
    )

    move = find_move(
        gs,
        f"a7a8{promotion}",
    )

    assert move_to_key(move) == (
        1, 0, 0, 0, promotion.upper()
    )


def test_promotion_keys_are_unique():

    gs = load_fen(
        "7k/P7/8/8/8/8/8/K7 w - - 0 1"
    )

    keys = {
        move_to_key(move)
        for move in gs.get_valid_moves()
        if move.is_pawn_promotion
    }

    assert len(keys) == 4


def test_tt_move_is_searched_first():

    gs = load_fen(STARTING_FEN)

    valid_moves = gs.get_valid_moves()

    tt_move = find_move(gs, "e2e4")

    ordered = order_moves(
        valid_moves,
        tt_move=move_to_key(tt_move),
    )

    assert ordered[0] == tt_move


def test_tt_quiet_move_precedes_capture():

    gs = load_fen(
        "7k/8/8/3q4/8/8/8/K2R4 w - - 0 1"
    )

    quiet_move = find_move(gs, "a1b1")
    capture = find_move(gs, "d1d5")

    valid_moves = gs.get_valid_moves()

    ordered = order_moves(
        valid_moves,
        tt_move=move_to_key(quiet_move),
    )

    assert ordered[0] == quiet_move

    assert ordered.index(quiet_move) < (
        ordered.index(capture)
    )


def test_tt_underpromotion_precedes_queen():

    gs = load_fen(
        "7k/P7/8/8/8/8/8/K7 w - - 0 1"
    )

    knight_promotion = find_move(
        gs, "a7a8n"
    )

    ordered = order_moves(
        gs.get_valid_moves(),
        tt_move=move_to_key(knight_promotion),
    )

    assert ordered[0] == knight_promotion


def test_missing_tt_move_preserves_order():

    gs = load_fen(STARTING_FEN)

    valid_moves = gs.get_valid_moves()

    expected = order_moves(valid_moves)

    ordered = order_moves(
        valid_moves,
        tt_move=(0, 0, 7, 7, None),
    )

    assert ordered == expected


def test_none_tt_move_preserves_order():

    gs = load_fen(STARTING_FEN)

    valid_moves = gs.get_valid_moves()

    assert order_moves(
        valid_moves,
        tt_move=None,
    ) == order_moves(valid_moves)


def test_tt_ordering_preserves_all_moves():

    gs = load_fen(STARTING_FEN)

    valid_moves = gs.get_valid_moves()

    tt_move = find_move(gs, "e2e4")

    ordered = order_moves(
        valid_moves,
        tt_move=move_to_key(tt_move),
    )

    assert len(ordered) == len(valid_moves)

    assert set(ordered) == set(valid_moves)


def test_tt_ordering_preserves_input_list():

    gs = load_fen(STARTING_FEN)

    valid_moves = gs.get_valid_moves()
    original = valid_moves.copy()

    tt_move = find_move(gs, "e2e4")

    order_moves(
        valid_moves,
        tt_move=move_to_key(tt_move),
    )

    assert valid_moves == original


def test_remaining_moves_preserve_relative_order():

    gs = load_fen(STARTING_FEN)

    valid_moves = gs.get_valid_moves()

    tt_move = find_move(gs, "e2e4")

    original = order_moves(valid_moves)

    expected = [
        move
        for move in original
        if move != tt_move
    ]

    ordered = order_moves(
        valid_moves,
        tt_move=move_to_key(tt_move),
    )

    assert ordered[1:] == expected


def test_empty_move_list():

    assert order_moves(
        [],
        tt_move=(6, 4, 4, 4, None),
    ) == []


def test_tt_ordering_preserves_game_state():

    gs = load_fen(STARTING_FEN)

    tt_move = find_move(gs, "e2e4")
    valid_moves = gs.get_valid_moves()

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash
    original_counts = gs.position_counts.copy()
    original_history = gs.position_history.copy()

    order_moves(
        valid_moves,
        tt_move=move_to_key(tt_move),
    )

    assert gs.get_position_key() == original_key
    assert gs.zobrist_hash == original_hash
    assert gs.position_counts == original_counts
    assert gs.position_history == original_history
