
from statistics import median
from time import perf_counter

from chess_ai import (
    search_best_move,
    search_best_move_pvs,
)

from fen import load_fen
from benchmark_evaluation import POSITIONS


DEPTH = 3
REPETITIONS = 3

ALGORITHMS = {
    "Negamax": search_best_move,
    "PVS": search_best_move_pvs,
}


def benchmark_search(search_function, fen):

    gs = load_fen(fen)

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash

    start = perf_counter()

    move, score, stats = search_function(
        gs,
        depth=DEPTH,
    )

    elapsed = perf_counter() - start

    assert gs.get_position_key() == original_key
    assert gs.zobrist_hash == original_hash
    assert move in gs.get_valid_moves()

    return {
        "time": elapsed,
        "nodes": stats["nodes"],
        "cutoffs": stats["cutoffs"],
        "score": score,
        "move": str(move),
        "researches": stats.get("researches", 0),
        "null_windows": stats.get(
            "null_window_searches", 0
        ),
    }


def main():

    print("Negamax vs Principal Variation Search")
    print("=" * 75)

    print(f"Search depth: {DEPTH}")
    print(f"Repetitions: {REPETITIONS}")

    total_negamax_nodes = 0
    total_pvs_nodes = 0

    total_negamax_time = 0
    total_pvs_time = 0

    for name, fen in POSITIONS.items():

        print(f"\n{name}")
        print("-" * 75)

        results = {
            "Negamax": [],
            "PVS": [],
        }

        # Warm up both algorithms.
        for function in ALGORITHMS.values():
            benchmark_search(function, fen)

        for repetition in range(REPETITIONS):

            order = (
                ["Negamax", "PVS"]
                if repetition % 2 == 0
                else ["PVS", "Negamax"]
            )

            for algorithm in order:

                result = benchmark_search(
                    ALGORITHMS[algorithm],
                    fen,
                )

                results[algorithm].append(result)

        scores = {
            result["score"]
            for runs in results.values()
            for result in runs
        }

        assert len(scores) == 1, (
            f"Score mismatch: {name}"
        )

        summary = {}

        for algorithm, runs in results.items():

            summary[algorithm] = {
                metric: median(
                    run[metric] for run in runs
                )
                for metric in [
                    "time",
                    "nodes",
                    "cutoffs",
                    "researches",
                    "null_windows",
                ]
            }

            data = summary[algorithm]

            print(f"\n{algorithm}")
            print(f"Move: {runs[0]['move']}")
            print(f"Score: {runs[0]['score']}")
            print(f"Time: {data['time']:.4f}s")
            print(f"Nodes: {data['nodes']:,.0f}")
            print(f"Cutoffs: {data['cutoffs']:,.0f}")

            print(
                f"NPS: "
                f"{data['nodes'] / data['time']:,.0f}"
            )

            if algorithm == "PVS":

                print(
                    f"Null windows: "
                    f"{data['null_windows']:,.0f}"
                )

                print(
                    f"Re-searches: "
                    f"{data['researches']:,.0f}"
                )

        negamax = summary["Negamax"]
        pvs = summary["PVS"]

        reduction = (
            1 - pvs["nodes"] / negamax["nodes"]
        ) * 100

        speedup = negamax["time"] / pvs["time"]

        print("\nComparison")
        print(f"Node reduction: {reduction:.2f}%")
        print(f"Speedup: {speedup:.2f}x")
        print("Score equivalence: PASS")

        total_negamax_nodes += negamax["nodes"]
        total_pvs_nodes += pvs["nodes"]

        total_negamax_time += negamax["time"]
        total_pvs_time += pvs["time"]

    print("\n" + "=" * 75)
    print("OVERALL RESULTS")
    print("=" * 75)

    print(
        f"Negamax nodes: "
        f"{total_negamax_nodes:,.0f}"
    )

    print(
        f"PVS nodes: "
        f"{total_pvs_nodes:,.0f}"
    )

    print(
        f"Overall node reduction: "
        f"{(1 - total_pvs_nodes / total_negamax_nodes) * 100:.2f}%"
    )

    print(
        f"Negamax total median time: "
        f"{total_negamax_time:.4f}s"
    )

    print(
        f"PVS total median time: "
        f"{total_pvs_time:.4f}s"
    )

    print(
        f"Overall speedup: "
        f"{total_negamax_time / total_pvs_time:.2f}x"
    )


if __name__ == "__main__":
    main()
