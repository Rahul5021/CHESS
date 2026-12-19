
from time import perf_counter

from fen import load_fen
from benchmark_engine import perft


KIWIPETE = (
    "r3k2r/p1ppqpb1/bn2pnp1/3PN3/"
    "1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1"
)


def benchmark():
    expected_results = {
        1: 48,
        2: 2039,
        3: 97862,
    }

    for depth, expected in expected_results.items():
        gs = load_fen(KIWIPETE)

        start = perf_counter()
        nodes = perft(gs, depth)
        elapsed = perf_counter() - start

        status = "PASS" if nodes == expected else "FAIL"

        print(
            f"Depth: {depth} | "
            f"Nodes: {nodes:,} | "
            f"Expected: {expected:,} | "
            f"Time: {elapsed:.4f}s | "
            f"{status}"
        )


if __name__ == "__main__":
    benchmark()
