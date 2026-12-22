
from fen import load_fen, STARTING_FEN

from transposition_table import (
    Bound,
    TTEntry,
    TranspositionTable,
    build_search_key,
)


def play_move(gs, uci):

    files = "abcdefgh"

    start_col = files.index(uci[0])
    start_row = 8 - int(uci[1])

    end_col = files.index(uci[2])
    end_row = 8 - int(uci[3])

    for move in gs.get_valid_moves():

        if (
            move.start_row == start_row
            and move.start_cols == start_col
            and move.end_row == end_row
            and move.end_cols == end_col
        ):
            gs.make_move(move)
            return

    raise ValueError(f"Illegal move: {uci}")


def play_knight_cycle(gs):

    for move in [
        "g1f3",
        "g8f6",
        "f3g1",
        "f6g8",
    ]:
        play_move(gs, move)


def test_search_key_is_hashable():

    gs = load_fen(STARTING_FEN)

    key = build_search_key(gs)

    assert isinstance(hash(key), int)


def test_identical_positions_have_equal_keys():

    gs1 = load_fen(STARTING_FEN)
    gs2 = load_fen(STARTING_FEN)

    assert build_search_key(gs1) == build_search_key(gs2)


def test_search_key_is_deterministic():

    gs = load_fen(STARTING_FEN)

    assert build_search_key(gs) == build_search_key(gs)


def test_different_board_positions():

    gs1 = load_fen(STARTING_FEN)
    gs2 = load_fen(STARTING_FEN)

    play_move(gs2, "e2e4")

    assert build_search_key(gs1) != build_search_key(gs2)


def test_different_halfmove_clocks():

    gs1 = load_fen(
        "7k/8/8/8/8/8/8/KR6 w - - 10 20"
    )

    gs2 = load_fen(
        "7k/8/8/8/8/8/8/KR6 w - - 150 80"
    )

    assert gs1.zobrist_hash == gs2.zobrist_hash

    assert build_search_key(gs1) != build_search_key(gs2)


def test_fullmove_number_does_not_affect_key():

    gs1 = load_fen(
        "7k/8/8/8/8/8/8/KR6 w - - 10 20"
    )

    gs2 = load_fen(
        "7k/8/8/8/8/8/8/KR6 w - - 10 50"
    )

    assert build_search_key(gs1) == build_search_key(gs2)


def test_different_repetition_histories():

    gs1 = load_fen(STARTING_FEN)

    play_knight_cycle(gs1)

    gs2 = load_fen(
        STARTING_FEN.rsplit(" ", 2)[0] + " 4 3"
    )

    assert gs1.zobrist_hash == gs2.zobrist_hash

    assert gs1.get_position_key() == gs2.get_position_key()

    assert gs1.halfmove_clock == gs2.halfmove_clock

    assert gs1.get_repetition_count() == 2
    assert gs2.get_repetition_count() == 1

    assert build_search_key(gs1) != build_search_key(gs2)


def test_different_previous_position_counts():

    gs1 = load_fen(STARTING_FEN)
    gs2 = load_fen(STARTING_FEN)

    play_knight_cycle(gs1)

    for move in [
        "b1c3",
        "b8c6",
        "c3b1",
        "c6b8",
    ]:
        play_move(gs2, move)

    assert gs1.zobrist_hash == gs2.zobrist_hash

    assert gs1.halfmove_clock == gs2.halfmove_clock

    assert (
        gs1.get_repetition_count()
        == gs2.get_repetition_count()
    )

    assert build_search_key(gs1) != build_search_key(gs2)


def test_history_dictionary_order_is_irrelevant():

    gs1 = load_fen(STARTING_FEN)
    gs2 = load_fen(STARTING_FEN)

    play_knight_cycle(gs1)
    play_knight_cycle(gs2)

    gs2.position_counts = dict(
        reversed(list(gs2.position_counts.items()))
    )

    assert build_search_key(gs1) == build_search_key(gs2)


def test_search_key_restored_after_undo():

    gs = load_fen(STARTING_FEN)

    original_key = build_search_key(gs)

    play_move(gs, "e2e4")

    assert build_search_key(gs) != original_key

    gs.undo_move()

    assert build_search_key(gs) == original_key


def test_search_key_restored_after_multiple_undos():

    gs = load_fen(STARTING_FEN)

    original_key = build_search_key(gs)

    play_knight_cycle(gs)

    for _ in range(4):
        gs.undo_move()

    assert build_search_key(gs) == original_key


def test_existing_key_remains_immutable():

    gs = load_fen(STARTING_FEN)

    original_key = build_search_key(gs)
    original_hash = hash(original_key)

    play_move(gs, "e2e4")

    assert hash(original_key) == original_hash


def test_zobrist_collision_protection():

    gs1 = load_fen(STARTING_FEN)
    gs2 = load_fen(STARTING_FEN)

    play_move(gs2, "e2e4")

    # Artificially simulate a hash collision.
    gs2.zobrist_hash = gs1.zobrist_hash

    assert gs1.zobrist_hash == gs2.zobrist_hash

    assert build_search_key(gs1) != build_search_key(gs2)


def test_composite_key_storage():

    gs = load_fen(STARTING_FEN)

    table = TranspositionTable()

    key = build_search_key(gs)

    entry = TTEntry(
        key=key,
        depth=3,
        score=100,
        bound=Bound.EXACT,
    )

    table.store(entry)

    assert table.get(key) == entry


def test_cache_does_not_mix_draw_contexts():

    gs1 = load_fen(
        "7k/8/8/8/8/8/8/KR6 w - - 10 20"
    )

    gs2 = load_fen(
        "7k/8/8/8/8/8/8/KR6 w - - 150 80"
    )

    table = TranspositionTable()

    table.store(
        TTEntry(
            key=build_search_key(gs1),
            depth=3,
            score=500,
            bound=Bound.EXACT,
        )
    )

    assert table.get(build_search_key(gs2)) is None


def test_cache_does_not_mix_repetition_contexts():

    gs1 = load_fen(STARTING_FEN)

    play_knight_cycle(gs1)

    gs2 = load_fen(
        STARTING_FEN.rsplit(" ", 2)[0] + " 4 3"
    )

    table = TranspositionTable()

    table.store(
        TTEntry(
            key=build_search_key(gs1),
            depth=3,
            score=100,
            bound=Bound.EXACT,
        )
    )

    assert table.get(build_search_key(gs2)) is None


def test_build_search_key_preserves_state():

    gs = load_fen(STARTING_FEN)

    original_position = gs.get_position_key()
    original_hash = gs.zobrist_hash

    original_counts = gs.position_counts.copy()
    original_history = gs.position_history.copy()

    original_turn = gs.whiteToMove

    build_search_key(gs)

    assert gs.get_position_key() == original_position
    assert gs.zobrist_hash == original_hash

    assert gs.position_counts == original_counts
    assert gs.position_history == original_history

    assert gs.whiteToMove == original_turn
