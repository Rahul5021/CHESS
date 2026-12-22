
from chess_engine import GameState
from fen import load_fen


def play_move(gs, start, end):
    move = next(
        move for move in gs.get_valid_moves()
        if (move.start_row, move.start_cols) == start
        and (move.end_row, move.end_cols) == end
    )

    gs.make_move(move)
    return move


def test_initial_counters():
    gs = GameState()

    assert gs.halfmove_clock == 0
    assert gs.fullmove_number == 1


def test_fen_counters():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K7 w - - 42 25"
    )

    assert gs.halfmove_clock == 42
    assert gs.fullmove_number == 25


def test_white_quiet_move():
    gs = GameState()

    # Nf3
    play_move(gs, (7, 6), (5, 5))

    assert gs.halfmove_clock == 1
    assert gs.fullmove_number == 1


def test_black_quiet_move():
    gs = GameState()

    # Nf3 Nf6
    play_move(gs, (7, 6), (5, 5))
    play_move(gs, (0, 6), (2, 5))

    assert gs.halfmove_clock == 2
    assert gs.fullmove_number == 2


def test_pawn_move_resets_clock():
    gs = GameState()

    play_move(gs, (7, 6), (5, 5))
    play_move(gs, (0, 6), (2, 5))

    # e4
    play_move(gs, (6, 4), (4, 4))

    assert gs.halfmove_clock == 0
    assert gs.fullmove_number == 2


def test_capture_resets_clock():
    gs = load_fen(
        "7k/8/8/3n4/8/8/8/K2R4 w - - 25 10"
    )

    # Rxd5
    play_move(gs, (7, 3), (3, 3))

    assert gs.halfmove_clock == 0
    assert gs.fullmove_number == 10


def test_en_passant_resets_clock():
    gs = load_fen(
        "7k/8/8/3pP3/8/8/8/4K3 w - d6 0 10"
    )

    play_move(gs, (3, 4), (2, 3))

    assert gs.halfmove_clock == 0
    assert gs.fullmove_number == 10


def test_undo_restores_counters():
    gs = GameState()

    play_move(gs, (7, 6), (5, 5))
    play_move(gs, (0, 6), (2, 5))
    play_move(gs, (6, 4), (4, 4))

    gs.undo_move()

    assert gs.halfmove_clock == 2
    assert gs.fullmove_number == 2

    gs.undo_move()

    assert gs.halfmove_clock == 1
    assert gs.fullmove_number == 1

    gs.undo_move()

    assert gs.halfmove_clock == 0
    assert gs.fullmove_number == 1


def test_undo_restores_loaded_fen_counters():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K7 b - - 42 25"
    )

    play_move(gs, (0, 7), (1, 7))

    assert gs.halfmove_clock == 43
    assert gs.fullmove_number == 26

    gs.undo_move()

    assert gs.halfmove_clock == 42
    assert gs.fullmove_number == 25


def test_castling_increments_clock():
    gs = load_fen(
        "k7/8/8/8/8/8/8/4K2R w K - 15 10"
    )

    play_move(gs, (7, 4), (7, 6))

    assert gs.halfmove_clock == 16
    assert gs.fullmove_number == 10
    


def test_undo_without_moves():
    gs = GameState()

    gs.undo_move()

    assert gs.halfmove_clock == 0
    assert gs.fullmove_number == 1
    assert len(gs.move_counter_log) == 1


def test_counter_history_consistency():
    gs = GameState()

    play_move(gs, (7, 6), (5, 5))
    play_move(gs, (0, 6), (2, 5))
    play_move(gs, (6, 4), (4, 4))

    assert gs.move_counter_log == [
        (0, 1),
        (1, 1),
        (2, 2),
        (0, 2),
    ]

    gs.undo_move()

    assert len(gs.move_counter_log) == len(gs.moveLog) + 1
    assert gs.move_counter_log[-1] == (2, 2)


def test_promotion_resets_clock():
    gs = load_fen(
        "7k/P7/8/8/8/8/8/7K w - - 25 10"
    )

    play_move(gs, (1, 0), (0, 0))

    assert gs.halfmove_clock == 0
    assert gs.fullmove_number == 10

    gs.undo_move()

    assert gs.halfmove_clock == 25
    assert gs.fullmove_number == 10

