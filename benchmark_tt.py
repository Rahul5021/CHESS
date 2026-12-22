
from statistics import median
from time import perf_counter

from fen import load_fen

from chess_ai import search_best_move_pvs

from benchmark_evaluation import POSITIONS

from transposition_table import (
    TranspositionTable,
    move_to_key,
)


DEPTHS = [3, 4]
REPETITIONS = 3


def run_search(fen, depth, use_tt):

    gs = load_fen(fen)

    original_key = gs.get_position_key()
    original_hash = gs.zobrist_hash
    original_counts = gs.position_counts.copy()
    original_history = gs.position_history.copy()

    table = (
        TranspositionTable()
        if use_tt
        else None
    )

    start = perf_counter()

    move, score, stats = search_best_move_pvs(
        gs,
        depth=depth,
        use_tt=use_tt,
        tt=table,
    )

    elapsed = perf_counter() - start

    # Verify state preservation.
    assert gs.get_position_key() == original_key
    assert gs.zobrist_hash == original_hash
    assert gs.position_counts == original_counts
    assert gs.position_history == original_history

    if move is not None:
        assert move in gs.get_valid_moves()

    return {
        "move": str(move),
        "move_key": move_to_key(move),
        "score": score,
        "time": elapsed,
        **stats,
    }


def summarise(results):

    scores = {
        result["score"]
        for result in results
    }

    assert len(scores) == 1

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
        "tt_stores",
        "tt_entries",
    ]:
        summary[metric] = median(
            result[metric]
            for result in results
        )

    return summary


def benchmark_position(name, fen, depth):

    results = {
        False: [],
        True: [],
    }

    # Warm up both configurations.
    run_search(fen, depth, False)
    run_search(fen, depth, True)

    for repetition in range(REPETITIONS):

        # Alternate execution order.
        configurations = (
            [False, True]
            if repetition % 2 == 0
            else [True, False]
        )

        for use_tt in configurations:

            result = run_search(
                fen,
                depth,
                use_tt,
            )

            results[use_tt].append(result)

    baseline = summarise(results[False])
    cached = summarise(results[True])

    assert baseline["score"] == cached["score"], (
        f"Score mismatch: {name}, depth {depth}"
    )

    node_reduction = (
        1 - cached["nodes"] / baseline["nodes"]
    ) * 100

    speedup = (
        baseline["time"] / cached["time"]
    )

    hit_rate = (
        cached["tt_hits"] / cached["tt_probes"] * 100
        if cached["tt_probes"]
        else 0
    )

    print(f"\n{name} | Depth {depth}")
    print("-" * 55)

    print(
        f"Without TT: "
        f"{baseline['move']} | "
        f"score={baseline['score']} | "
        f"{baseline['time']:.4f}s | "
        f"{baseline['nodes']:,.0f} nodes"
    )

    print(
        f"With TT:    "
        f"{cached['move']} | "
        f"score={cached['score']} | "
        f"{cached['time']:.4f}s | "
        f"{cached['nodes']:,.0f} nodes"
    )

    print(f"Node reduction: {node_reduction:.2f}%")
    print(f"Speedup: {speedup:.3f}x")
    print(f"TT hit rate: {hit_rate:.2f}%")
    print(f"TT cutoffs: {cached['tt_cutoffs']:,.0f}")
    print(f"TT entries: {cached['tt_entries']:,.0f}")

    return baseline, cached


def main():

    for depth in DEPTHS:

        print("\n" + "=" * 65)
        print(f"TRANSPOSITION TABLE BENCHMARK | DEPTH {depth}")
        print("=" * 65)

        baseline_time = 0
        cached_time = 0

        baseline_nodes = 0
        cached_nodes = 0

        total_probes = 0
        total_hits = 0
        total_tt_cutoffs = 0

        faster_positions = 0
        fewer_node_positions = 0

        for name, fen in POSITIONS.items():

            baseline, cached = benchmark_position(
                name,
                fen,
                depth,
            )

            baseline_time += baseline["time"]
            cached_time += cached["time"]

            baseline_nodes += baseline["nodes"]
            cached_nodes += cached["nodes"]

            total_probes += cached["tt_probes"]
            total_hits += cached["tt_hits"]

            total_tt_cutoffs += cached["tt_cutoffs"]

            if cached["time"] < baseline["time"]:
                faster_positions += 1

            if cached["nodes"] < baseline["nodes"]:
                fewer_node_positions += 1

        print("\n" + "=" * 65)
        print(f"AGGREGATE RESULTS | DEPTH {depth}")
        print("=" * 65)

        print(
            f"Without TT time: {baseline_time:.4f}s"
        )

        print(
            f"With TT time: {cached_time:.4f}s"
        )

        print(
            f"Overall speedup: "
            f"{baseline_time / cached_time:.3f}x"
        )

        print(
            f"Without TT nodes: {baseline_nodes:,.0f}"
        )

        print(
            f"With TT nodes: {cached_nodes:,.0f}"
        )

        reduction = (
            1 - cached_nodes / baseline_nodes
        ) * 100

        print(f"Node reduction: {reduction:.2f}%")

        print(f"Total TT probes: {total_probes:,.0f}")
        print(f"Total TT hits: {total_hits:,.0f}")

        if total_probes:
            print(
                f"Overall hit rate: "
                f"{total_hits / total_probes * 100:.2f}%"
            )

        print(
            f"Total TT cutoffs: {total_tt_cutoffs:,.0f}"
        )

        print(
            f"Faster positions: "
            f"{faster_positions}/{len(POSITIONS)}"
        )

        print(
            f"Fewer-node positions: "
            f"{fewer_node_positions}/{len(POSITIONS)}"
        )


if __name__ == "__main__":
    main()
