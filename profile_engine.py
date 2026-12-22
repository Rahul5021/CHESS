
import cProfile
import pstats

from chess_engine import GameState
from benchmark_engine import perft


def run_profile():
    gs = GameState()

    profiler = cProfile.Profile()

    profiler.enable()

    nodes = perft(gs, 4)

    profiler.disable()

    assert nodes == 197281

    print(f"\nTotal nodes: {nodes:,}")

    print("\nTop 25 functions by cumulative time:")

    stats = pstats.Stats(profiler)
    stats.strip_dirs()
    stats.sort_stats("cumulative")
    stats.print_stats(25)

    print("\nTop 25 functions by internal time:")

    stats.sort_stats("tottime")
    stats.print_stats(25)


if __name__ == "__main__":
    run_profile()
