
from statistics import mean, median, stdev
from time import perf_counter

from benchmark_engine import perft
from fen import load_fen, STARTING_FEN


KIWIPETE = (
    "r3k2r/p1ppqpb1/bn2pnp1/3PN3/"
    "1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1"
)

RUNS = 5


def benchmark(name, fen, depth, expected_nodes):
    times = []

    print(f"\n{name} | Depth {depth}")
    print("-" * 55)

    # Warm-up run, excluded from measurements.
    gs = load_fen(fen)
    assert perft(gs, depth) == expected_nodes

    for run in range(1, RUNS + 1):
        gs = load_fen(fen)

        start = perf_counter()
        nodes = perft(gs, depth)
        elapsed = perf_counter() - start

        assert nodes == expected_nodes

        times.append(elapsed)

        print(
            f"Run {run}: "
            f"{elapsed:.4f}s | "
            f"NPS: {nodes / elapsed:,.0f}"
        )

    median_time = median(times)

    print("\nSummary")
    print(f"Mean:       {mean(times):.4f}s")
    print(f"Median:     {median_time:.4f}s")
    print(f"Minimum:    {min(times):.4f}s")
    print(f"Maximum:    {max(times):.4f}s")
    print(f"Std dev:    {stdev(times):.4f}s")
    print(f"Median NPS: {expected_nodes / median_time:,.0f}")


if __name__ == "__main__":
    benchmark(
        "Starting position",
        STARTING_FEN,
        4,
        197281,
    )

    benchmark(
        "Kiwipete",
        KIWIPETE,
        3,
        97862,
    )
