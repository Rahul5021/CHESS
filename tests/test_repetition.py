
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


def knight_cycle(gs):
    # Nf3
    play_move(gs, (7, 6), (5, 5))

    # Nf6
    play_move(gs, (0, 6), (2, 5))

    # Ng1
    play_move(gs, (5, 5), (7, 6))

    # Ng8
    play_move(gs, (2, 5), (0, 6))


def test_initial_position_count():
    gs = GameState()

    assert gs.get_repetition_count() == 1
    assert len(gs.position_history) == 1
    assert not gs.is_threefold_repetition()
    assert not gs.is_fivefold_repetition()


def test_twofold_repetition():
    gs = GameState()

    knight_cycle(gs)

    assert gs.get_repetition_count() == 2
    assert not gs.is_threefold_repetition()


def test_threefold_repetition():
    gs = GameState()

    for _ in range(2):
        knight_cycle(gs)

    assert gs.get_repetition_count() == 3
    assert gs.is_threefold_repetition()
    assert not gs.is_fivefold_repetition()


def test_fourfold_repetition():
    gs = GameState()

    for _ in range(3):
        knight_cycle(gs)

    assert gs.get_repetition_count() == 4
    assert gs.is_threefold_repetition()
    assert not gs.is_fivefold_repetition()


def test_fivefold_repetition():
    gs = GameState()

    for _ in range(4):
        knight_cycle(gs)

    assert gs.get_repetition_count() == 5
    assert gs.is_fivefold_repetition()


def test_undo_removes_threefold_repetition():
    gs = GameState()

    for _ in range(2):
        knight_cycle(gs)

    assert gs.is_threefold_repetition()

    gs.undo_move()

    assert not gs.is_threefold_repetition()
    assert gs.get_repetition_count() == 2


def test_undo_removes_fivefold_repetition():
    gs = GameState()

    for _ in range(4):
        knight_cycle(gs)

    assert gs.is_fivefold_repetition()

    gs.undo_move()

    assert not gs.is_fivefold_repetition()
    assert gs.get_repetition_count() == 4


def test_undo_restores_initial_history():
    gs = GameState()

    original_key = gs.get_position_key()

    knight_cycle(gs)

    for _ in range(4):
        gs.undo_move()

    assert gs.position_history == [original_key]
    assert gs.position_counts == {original_key: 1}
    assert gs.get_repetition_count() == 1


def test_fen_initialises_position_history():
    gs = load_fen(
        "7k/8/8/8/8/8/8/K2R4 w - - 42 25"
    )

    key = gs.get_position_key()

    assert gs.position_history == [key]
    assert gs.position_counts == {key: 1}


def test_undo_without_moves_preserves_history():
    gs = GameState()

    original_history = gs.position_history[:]
    original_counts = gs.position_counts.copy()

    gs.undo_move()

    assert gs.position_history == original_history
    assert gs.position_counts == original_counts


def test_history_consistency():
    gs = GameState()

    knight_cycle(gs)
    knight_cycle(gs)

    assert len(gs.position_history) == len(gs.moveLog) + 1

    assert sum(gs.position_counts.values()) == len(
        gs.position_history
    )

    assert gs.position_history[-1] == gs.get_position_key()


def test_simulated_moves_preserve_history():
    gs = GameState()

    original_history = gs.position_history[:]
    original_counts = gs.position_counts.copy()

    for move in gs.get_valid_moves():
        gs.make_move(move)
        gs.undo_move()

    assert gs.position_history == original_history
    assert gs.position_counts == original_counts


def test_repetition_after_different_move():
    gs = GameState()

    knight_cycle(gs)
    knight_cycle(gs)

    assert gs.is_threefold_repetition()

    # e4 creates a new position.
    play_move(gs, (6, 4), (4, 4))

    assert gs.get_repetition_count() == 1
    assert not gs.is_threefold_repetition()

    gs.undo_move()

    assert gs.is_threefold_repetition()


def test_lost_castling_rights_prevent_repetition():
    gs = load_fen(
        "4k3/8/8/8/8/8/8/4K2R w K - 0 1"
    )

    original_key = gs.get_position_key()

    # Move both kings away and back.
    play_move(gs, (7, 4), (7, 5))
    play_move(gs, (0, 4), (0, 5))
    play_move(gs, (7, 5), (7, 4))
    play_move(gs, (0, 5), (0, 4))

    # Same board, but White has lost castling rights.
    assert gs.get_position_key() != original_key
    assert gs.get_repetition_count() == 1
    
    

def test_unique_position_removed_after_undo():
    gs = GameState()

    play_move(gs, (6, 4), (4, 4))

    key = gs.get_position_key()

    assert gs.position_counts[key] == 1

    gs.undo_move()

    assert key not in gs.position_counts


def test_nested_simulated_moves_preserve_history():
    gs = GameState()

    original_history = gs.position_history[:]
    original_counts = gs.position_counts.copy()

    for move in gs.get_valid_moves():
        gs.make_move(move)

        for reply in gs.get_valid_moves():
            gs.make_move(reply)
            gs.undo_move()

        gs.undo_move()

    assert gs.position_history == original_history
    assert gs.position_counts == original_counts


def test_black_castling_rights_restored_after_undo():
    gs = load_fen(
        "r3k3/8/8/8/8/8/8/7K b q - 0 1"
    )

    original_key = gs.get_position_key()

    play_move(gs, (0, 4), (0, 5))

    assert not gs.currentCastleRights.bqs

    gs.undo_move()

    assert gs.currentCastleRights.bqs
    assert gs.get_position_key() == original_key
    assert gs.position_history[-1] == original_key

