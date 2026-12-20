
import pytest

from chess_ai import (
    search_best_move,
    search_best_move_pvs,
    negamax,
    CHECKMATE,
)

from fen import load_fen, STARTING_FEN

from benchmark_evaluation import POSITIONS

from transposition_table import (
    Bound,
    TranspositionTable,
    build_search_key,
    move_to_key,
)


@pytest.mark.parametrize("name", POSITIONS.keys())
@pytest.mark.parametrize("depth", [1, 2, 3])
def test_tt_score_equivalence(name, depth):

    gs_reference = load_fen(POSITIONS[name])
    gs_cached = load_fen(POSITIONS[name])

    _, expected_score, _ = search_best_move(
        gs_reference,
        depth=depth,
    )

    move, score, _ = search_best_move_pvs(
        gs_cached,
        depth=depth,
        use_tt=True,
    )

    assert score == expected_score
    assert type(score) is int
    assert move in gs_cached.get_valid_moves()


def test_disabled_tt_has_no_activity():

    gs = load_fen(STARTING_FEN)

    _, _, stats = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=False,
    )

    for metric in [
        "tt_probes",
        "tt_hits",
        "tt_cutoffs",
        "tt_stores",
        "tt_entries",
    ]:
        assert stats[metric] == 0


def test_enabled_tt_stores_entries():

    gs = load_fen(STARTING_FEN)

    _, _, stats = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=True,
    )

    assert stats["tt_probes"] > 0
    assert stats["tt_stores"] > 0
    assert stats["tt_entries"] > 0


def test_external_table_is_populated():

    gs = load_fen(STARTING_FEN)

    table = TranspositionTable()

    search_best_move_pvs(
        gs,
        depth=3,
        use_tt=True,
        tt=table,
    )

    assert len(table) > 0


def test_root_entry_is_exact():

    gs = load_fen(STARTING_FEN)

    table = TranspositionTable()

    move, score, _ = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=True,
        tt=table,
    )

    entry = table.get(build_search_key(gs))

    assert entry is not None
    assert entry.depth == 3
    assert entry.bound == Bound.EXACT
    assert entry.score == score
    assert entry.best_move == move_to_key(move)


def test_repeated_search_reuses_cache():

    gs = load_fen(STARTING_FEN)

    table = TranspositionTable()

    _, first_score, first_stats = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=True,
        tt=table,
    )

    _, second_score, second_stats = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=True,
        tt=table,
    )

    assert first_score == second_score

    assert second_stats["tt_hits"] > 0
    assert second_stats["tt_cutoffs"] > 0

    assert second_stats["nodes"] < first_stats["nodes"]


@pytest.mark.parametrize("name", POSITIONS.keys())
def test_tt_selected_move_is_optimal(name):

    gs = load_fen(POSITIONS[name])

    move, score, _ = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=True,
    )

    gs.make_move(move)

    try:
        valid_moves = gs.get_valid_moves()

        verified_score = -negamax(
            gs,
            valid_moves,
            2,
            float("-inf"),
            float("inf"),
            1,
            {"nodes": 0, "cutoffs": 0},
        )

        assert verified_score == score

    finally:
        gs.undo_move()


@pytest.mark.parametrize(
    "fen",
    [
        "7k/P7/8/8/8/8/8/K7 w - - 0 1",
        "7k/8/8/8/8/8/p7/7K b - - 0 1",
        "7k/8/8/3pP3/8/8/8/K7 w - d6 0 1",
        "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
    ],
)
def test_tt_special_move_positions(fen):

    gs_reference = load_fen(fen)
    gs_cached = load_fen(fen)

    _, expected_score, _ = search_best_move(
        gs_reference,
        depth=3,
    )

    move, score, _ = search_best_move_pvs(
        gs_cached,
        depth=3,
        use_tt=True,
    )

    assert score == expected_score
    assert move in gs_cached.get_valid_moves()


@pytest.mark.parametrize(
    "fen,expected_score",
    [
        (
            "7k/6Q1/5K2/8/8/8/8/8 b - - 0 1",
            -CHECKMATE,
        ),
        (
            "7k/8/4K1Q1/8/8/8/8/8 b - - 0 1",
            0,
        ),
        (
            "7k/8/8/8/8/8/8/K7 w - - 0 1",
            0,
        ),
        (
            "7k/8/8/8/8/8/8/KR6 w - - 150 76",
            0,
        ),
    ],
)
def test_tt_terminal_positions(fen, expected_score):

    gs = load_fen(fen)

    move, score, stats = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=True,
    )

    assert move is None
    assert score == expected_score
    assert stats["tt_probes"] == 0


def test_tt_preserves_game_state():

    gs = load_fen(POSITIONS["Kiwipete"])

    gs.get_valid_moves()

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash
    original_history = gs.position_history.copy()
    original_counts = gs.position_counts.copy()
    original_hash_log = gs.zobrist_hash_log.copy()
    original_move_log = gs.moveLog.copy()

    original_counters = (
        gs.halfmove_clock,
        gs.fullmove_number,
    )

    search_best_move_pvs(
        gs,
        depth=3,
        use_tt=True,
    )

    assert gs.get_position_key() == original_key
    assert gs.zobrist_hash == original_hash

    assert gs.position_history == original_history
    assert gs.position_counts == original_counts
    assert gs.zobrist_hash_log == original_hash_log
    assert gs.moveLog == original_move_log

    assert (
        gs.halfmove_clock,
        gs.fullmove_number,
    ) == original_counters


def test_tt_respects_capacity():

    gs = load_fen(STARTING_FEN)

    table = TranspositionTable(max_entries=5)

    _, score, stats = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=True,
        tt=table,
    )

    _, expected_score, _ = search_best_move(
        gs,
        depth=3,
    )

    assert score == expected_score
    assert len(table) <= 5
    assert stats["tt_entries"] <= 5


def test_tt_reuse_across_different_depths():

    gs = load_fen(STARTING_FEN)

    table = TranspositionTable()

    for depth in [1, 3, 2]:

        _, expected_score, _ = search_best_move(
            gs,
            depth=depth,
        )

        _, score, _ = search_best_move_pvs(
            gs,
            depth=depth,
            use_tt=True,
            tt=table,
        )

        assert score == expected_score


def test_tt_without_move_ordering():

    gs = load_fen(STARTING_FEN)

    _, expected_score, _ = search_best_move(
        gs,
        depth=3,
        use_move_ordering=False,
    )

    _, score, _ = search_best_move_pvs(
        gs,
        depth=3,
        use_move_ordering=False,
        use_tt=True,
    )

    assert score == expected_score


def test_tt_statistics_are_consistent():

    gs = load_fen(STARTING_FEN)

    _, _, stats = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=True,
    )

    assert stats["tt_cutoffs"] <= stats["tt_hits"]

    assert stats["tt_hits"] <= stats["tt_probes"]

    assert stats["tt_entries"] <= stats["tt_stores"]
