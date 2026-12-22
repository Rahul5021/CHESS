
from statistics import median
from time import perf_counter

from chess_ai import search_best_move
from fen import load_fen, STARTING_FEN


DEPTH = 3
RUNS = 3

POSITIONS = {
    "Starting position": STARTING_FEN,

    "Kiwipete":
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",

    "White mate in one":
        "7k/8/5KQ1/8/8/8/8/8 w - - 0 1",

    "Black mate in one":
        "8/8/8/8/8/5kq1/8/7K b - - 0 1",

    "White material capture":
        "7k/8/8/3q4/8/8/8/K2R4 w - - 0 1",

    "Black material capture":
        "k2r4/8/8/8/3Q4/8/8/7K b - - 0 1",
}


def benchmark_position(fen, use_ordering):
    gs = load_fen(fen)

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash

    start = perf_counter()

    move, score, stats = search_best_move(
        gs,
        depth=DEPTH,
        use_move_ordering=use_ordering,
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
    }


def main():
    print("MVV-LVA Comparative Benchmark")
    print("=" * 65)
    print(f"Depth: {DEPTH}")
    print(f"Runs per configuration: {RUNS}")

    for name, fen in POSITIONS.items():
        print(f"\n{name}")
        print("-" * 65)

        results = {
            False: [],
            True: [],
        }

        # Alternate execution order to reduce bias.
        for run in range(RUNS):
            modes = (
                [False, True]
                if run % 2 == 0
                else [True, False]
            )

            for mode in modes:
                result = benchmark_position(fen, mode)
                results[mode].append(result)

        baseline = results[False]
        ordered = results[True]

        baseline_time = median(
            r["time"] for r in baseline
        )

        ordered_time = median(
            r["time"] for r in ordered
        )

        baseline_nodes = median(
            r["nodes"] for r in baseline
        )

        ordered_nodes = median(
            r["nodes"] for r in ordered
        )

        node_reduction = (
            1 - ordered_nodes / baseline_nodes
        ) * 100

        speedup = baseline_time / ordered_time

        for label, records in [
            ("Unordered", baseline),
            ("MVV-LVA", ordered),
        ]:
            print(
                f"{label:12} | "
                f"Time={median(r['time'] for r in records):.4f}s | "
                f"Nodes={median(r['nodes'] for r in records):,} | "
                f"Cutoffs={median(r['cutoffs'] for r in records):,} | "
                f"Score={records[0]['score']:.4f}"
            )

        scores = [
            r["score"]
            for records in results.values()
            for r in records
        ]

        assert max(scores) - min(scores) < 1e-8

        print(f"Node reduction: {node_reduction:.2f}%")
        print(f"Speedup: {speedup:.2f}x")
        print("Score equivalence: PASS")


if __name__ == "__main__":
    main()
