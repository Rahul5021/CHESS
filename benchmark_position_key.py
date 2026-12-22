
from statistics import median
from timeit import repeat

from chess_engine import GameState


gs = GameState()
board = gs.board


def generator_key():
    return tuple(tuple(row) for row in board)


def map_key():
    return tuple(map(tuple, board))


def benchmark():
    assert generator_key() == map_key()

    runs = 7
    iterations = 200_000

    generator_times = []
    map_times = []

    for run in range(runs):
        # Alternate execution order to reduce order bias.
        methods = [
            (generator_key, generator_times),
            (map_key, map_times),
        ]

        if run % 2:
            methods.reverse()

        for method, results in methods:
            elapsed = repeat(
                method,
                repeat=1,
                number=iterations,
            )[0]

            results.append(elapsed)

    generator_median = median(generator_times)
    map_median = median(map_times)

    print("Position key microbenchmark")
    print("-" * 45)

    print(f"Runs: {runs}")
    print(f"Iterations per run: {iterations:,}")

    print(
        f"Generator median: "
        f"{generator_median:.6f}s"
    )

    print(
        f"Map median: "
        f"{map_median:.6f}s"
    )

    print(
        f"Generator per call: "
        f"{generator_median / iterations * 1e6:.3f} us"
    )

    print(
        f"Map per call: "
        f"{map_median / iterations * 1e6:.3f} us"
    )

    print(
        f"Speedup: "
        f"{generator_median / map_median:.2f}x"
    )

    print(
        f"Time reduction: "
        f"{(1 - map_median / generator_median) * 100:.2f}%"
    )


if __name__ == "__main__":
    benchmark()
