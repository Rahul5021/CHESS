
from statistics import median
from time import perf_counter

from chess_ai import (
    iterative_deepening,
    search_best_move_pvs,
    negamax,
)

from fen import load_fen

from benchmark_evaluation import POSITIONS


DEPTHS = [3, 4]
REPETITIONS = 3


def run_search(fen, depth, use_iterative):

    gs = load_fen(fen)

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash
    original_history = gs.position_history.copy()
    original_counts = gs.position_counts.copy()
    original_move_log = gs.moveLog.copy()
    original_hash_log = gs.zobrist_hash_log.copy()

    start = perf_counter()

    if use_iterative:

        move, score, stats = iterative_deepening(
            gs,
            max_depth=depth,
            use_tt=True,
        )

        assert stats["completed_depth"] == depth

    else:

        move, score, stats = search_best_move_pvs(
            gs,
            depth=depth,
            use_tt=True,
        )

    elapsed = perf_counter() - start

    assert gs.get_position_key() == original_key
    assert gs.zobrist_hash == original_hash
    assert gs.position_history == original_history
    assert gs.position_counts == original_counts
    assert gs.moveLog == original_move_log
    assert gs.zobrist_hash_log == original_hash_log

    assert move in gs.get_valid_moves()

    return {
        "move": move,
        "score": score,
        "time": elapsed,
        **stats,
    }


def summarise(results):

    assert len({
        result["score"]
        for result in results
    }) == 1

    summary = {
        "move": results[0]["move"],
        "score": results[0]["score"],
    }

    for metric in [
        "time",
        "nodes",
        "cutoffs",
        "researches",
        "tt_probes",
        "tt_hits",
        "tt_cutoffs",
        "tt_entries",
    ]:

        summary[metric] = median(
            result[metric]
            for result in results
        )

    return summary


def verify_selected_move(fen, move, score, depth):

    gs = load_fen(fen)

    assert move in gs.get_valid_moves()

    gs.make_move(move)

    try:

        verified_score = -negamax(
            gs,
            gs.get_valid_moves(),
            depth - 1,
            float("-inf"),
            float("inf"),
            1,
            {
                "nodes": 0,
                "cutoffs": 0,
            },
        )

        assert verified_score == score

    finally:
        gs.undo_move()


def benchmark_position(name, fen, depth):

    results = {
        False: [],
        True: [],
    }

    # Warm up both configurations.
    run_search(fen, depth, False)
    run_search(fen, depth, True)

    for repetition in range(REPETITIONS):

        configurations = (
            [False, True]
            if repetition % 2 == 0
            else [True, False]
        )

        for use_iterative in configurations:

            result = run_search(
                fen,
                depth,
                use_iterative,
            )

            results[use_iterative].append(result)

    fixed = summarise(results[False])
    iterative = summarise(results[True])

    assert fixed["score"] == iterative["score"], (
        f"Score mismatch: {name}, depth {depth}"
    )

    # Verify both selected moves independently.
    # These checks are outside measured search time.
    for result in [fixed, iterative]:

        verify_selected_move(
            fen,
            result["move"],
            result["score"],
            depth,
        )

    speedup = fixed["time"] / iterative["time"]

    node_reduction = (
        1 - iterative["nodes"] / fixed["nodes"]
    ) * 100

    print(f"\n{name} | Depth {depth}")
    print("-" * 60)

    print(
        f"Fixed PVS:  "
        f"{fixed['move']} | "
        f"score={fixed['score']} | "
        f"{fixed['time']:.4f}s | "
        f"{fixed['nodes']:,.0f} nodes"
    )

    print(
        f"Iterative:  "
        f"{iterative['move']} | "
        f"score={iterative['score']} | "
        f"{iterative['time']:.4f}s | "
        f"{iterative['nodes']:,.0f} nodes"
    )

    print(f"Speedup: {speedup:.3f}x")
    print(f"Node reduction: {node_reduction:.2f}%")

    print(
        f"TT hits: "
        f"{fixed['tt_hits']:,.0f} -> "
        f"{iterative['tt_hits']:,.0f}"
    )

    print(
        f"TT cutoffs: "
        f"{fixed['tt_cutoffs']:,.0f} -> "
        f"{iterative['tt_cutoffs']:,.0f}"
    )

    print(
        f"Re-searches: "
        f"{fixed['researches']:,.0f} -> "
        f"{iterative['researches']:,.0f}"
    )

    return fixed, iterative


def main():

    for depth in DEPTHS:

        print("\n" + "=" * 65)
        print(f"ITERATIVE DEEPENING | DEPTH {depth}")
        print("=" * 65)

        metrics = [
            "time",
            "nodes",
            "researches",
            "tt_probes",
            "tt_hits",
            "tt_cutoffs",
        ]

        fixed_totals = {
            metric: 0 for metric in metrics
        }

        iterative_totals = {
            metric: 0 for metric in metrics
        }

        faster_positions = 0
        fewer_node_positions = 0
        same_move_positions = 0

        for name, fen in POSITIONS.items():

            fixed, iterative = benchmark_position(
                name,
                fen,
                depth,
            )

            for metric in metrics:

                fixed_totals[metric] += fixed[metric]

                iterative_totals[metric] += (
                    iterative[metric]
                )

            if iterative["time"] < fixed["time"]:
                faster_positions += 1

            if iterative["nodes"] < fixed["nodes"]:
                fewer_node_positions += 1

            if iterative["move"] == fixed["move"]:
                same_move_positions += 1

        speedup = (
            fixed_totals["time"]
            / iterative_totals["time"]
        )

        node_reduction = (
            1
            - iterative_totals["nodes"]
            / fixed_totals["nodes"]
        ) * 100

        print("\n" + "=" * 65)
        print(f"AGGREGATE RESULTS | DEPTH {depth}")
        print("=" * 65)

        print(
            f"Fixed PVS time: "
            f"{fixed_totals['time']:.4f}s"
        )

        print(
            f"Iterative time: "
            f"{iterative_totals['time']:.4f}s"
        )

        print(f"Overall speedup: {speedup:.3f}x")

        print(
            f"Fixed PVS nodes: "
            f"{fixed_totals['nodes']:,.0f}"
        )

        print(
            f"Iterative nodes: "
            f"{iterative_totals['nodes']:,.0f}"
        )

        print(
            f"Node reduction: "
            f"{node_reduction:.2f}%"
        )

        for metric in [
            "researches",
            "tt_probes",
            "tt_hits",
            "tt_cutoffs",
        ]:

            print(
                f"{metric}: "
                f"{fixed_totals[metric]:,.0f} -> "
                f"{iterative_totals[metric]:,.0f}"
            )

        print(
            f"Faster positions: "
            f"{faster_positions}/{len(POSITIONS)}"
        )

        print(
            f"Fewer-node positions: "
            f"{fewer_node_positions}/{len(POSITIONS)}"
        )

        print(
            f"Identical best moves: "
            f"{same_move_positions}/{len(POSITIONS)}"
        )

        print(
            f"Score equivalence: "
            f"{len(POSITIONS)}/{len(POSITIONS)}"
        )


if __name__ == "__main__":
    main()
