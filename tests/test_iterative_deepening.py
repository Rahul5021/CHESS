
import pytest

from chess_ai import (
    iterative_deepening,
    search_best_move_pvs,
    CHECKMATE,
)

from fen import load_fen, STARTING_FEN

from benchmark_evaluation import POSITIONS

from transposition_table import (
    TranspositionTable,
    build_search_key,
)


@pytest.mark.parametrize("name", POSITIONS.keys())
@pytest.mark.parametrize("depth", [1, 2, 3])
def test_iterative_score_equivalence(name, depth):

    gs_reference = load_fen(POSITIONS[name])
    gs_iterative = load_fen(POSITIONS[name])

    _, expected_score, _ = search_best_move_pvs(
        gs_reference,
        depth=depth,
        use_tt=True,
    )

    move, score, stats = iterative_deepening(
        gs_iterative,
        max_depth=depth,
    )

    assert score == expected_score
    assert move in gs_iterative.get_valid_moves()
    assert stats["completed_depth"] == depth


@pytest.mark.parametrize("depth", [0, -1, -5])
def test_invalid_max_depth(depth):

    gs = load_fen(STARTING_FEN)

    with pytest.raises(ValueError):
        iterative_deepening(gs, max_depth=depth)


def test_iterations_are_sequential():

    gs = load_fen(STARTING_FEN)

    _, _, stats = iterative_deepening(
        gs,
        max_depth=3,
    )

    depths = [
        iteration["depth"]
        for iteration in stats["iterations"]
    ]

    assert depths == [1, 2, 3]


def test_final_score_matches_last_iteration():

    gs = load_fen(STARTING_FEN)

    _, score, stats = iterative_deepening(
        gs,
        max_depth=3,
    )

    assert score == stats["iterations"][-1]["score"]


@pytest.mark.parametrize(
    "metric",
    [
        "nodes",
        "cutoffs",
        "null_window_searches",
        "researches",
        "tt_probes",
        "tt_hits",
        "tt_cutoffs",
        "tt_stores",
    ],
)
def test_cumulative_statistics(metric):

    gs = load_fen(STARTING_FEN)

    _, _, stats = iterative_deepening(
        gs,
        max_depth=3,
    )

    expected = sum(
        iteration[metric]
        for iteration in stats["iterations"]
    )

    assert stats[metric] == expected


def test_external_table_is_reused():

    gs = load_fen(STARTING_FEN)

    table = TranspositionTable()

    _, _, stats = iterative_deepening(
        gs,
        max_depth=3,
        tt=table,
    )

    assert len(table) > 0

    assert stats["tt_entries"] == len(table)

    entry = table.get(build_search_key(gs))

    assert entry is not None
    assert entry.depth == 3


def test_previous_iterations_produce_tt_hits():

    gs = load_fen(STARTING_FEN)

    _, _, stats = iterative_deepening(
        gs,
        max_depth=3,
    )

    assert stats["iterations"][1]["tt_hits"] > 0
    assert stats["iterations"][2]["tt_hits"] > 0


def test_iterative_without_tt():

    gs = load_fen(STARTING_FEN)

    _, expected_score, _ = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=False,
    )

    move, score, stats = iterative_deepening(
        gs,
        max_depth=3,
        use_tt=False,
    )

    assert score == expected_score
    assert move in gs.get_valid_moves()

    assert stats["tt_hits"] == 0
    assert stats["tt_probes"] == 0
    assert stats["tt_entries"] == 0


def test_iterative_without_move_ordering():

    gs = load_fen(STARTING_FEN)

    _, expected_score, _ = search_best_move_pvs(
        gs,
        depth=3,
        use_move_ordering=False,
    )

    _, score, _ = iterative_deepening(
        gs,
        max_depth=3,
        use_move_ordering=False,
    )

    assert score == expected_score


@pytest.mark.parametrize(
    "fen, expected_score",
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
def test_terminal_positions(fen, expected_score):

    gs = load_fen(fen)

    move, score, stats = iterative_deepening(
        gs,
        max_depth=3,
    )

    assert move is None
    assert score == expected_score

    assert stats["completed_depth"] == 0
    assert len(stats["iterations"]) == 1


def test_game_state_preservation():

    gs = load_fen(POSITIONS["Kiwipete"])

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

    iterative_deepening(gs, max_depth=3)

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


def test_elapsed_time_statistics():

    gs = load_fen(STARTING_FEN)

    _, _, stats = iterative_deepening(
        gs,
        max_depth=3,
    )

    assert stats["elapsed_time"] > 0

    iteration_time = sum(
        iteration["elapsed_time"]
        for iteration in stats["iterations"]
    )

    assert stats["elapsed_time"] >= iteration_time
