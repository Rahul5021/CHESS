
from statistics import median
from time import perf_counter

from chess_ai import iterative_deepening
from fen import load_fen
from benchmark_evaluation import POSITIONS


TIME_LIMITS = [
    0,
    0.01,
    0.05,
    0.1,
    0.25,
    0.5,
    1.0,
    2.0,
]

MAX_DEPTH = 8
REPETITIONS = 3

TEST_POSITIONS = [
    "Starting position",
    "Kiwipete",
    "White mate in one",
    "Black mate in one",
]


def snapshot(gs):

    return (
        gs.get_position_key(),
        gs.zobrist_hash,
        gs.position_history.copy(),
        gs.position_counts.copy(),
        gs.zobrist_hash_log.copy(),
        gs.moveLog.copy(),
        gs.halfmove_clock,
        gs.fullmove_number,
    )


def run_search(fen, time_limit):

    gs = load_fen(fen)

    original = snapshot(gs)

    start = perf_counter()

    move, score, stats = iterative_deepening(
        gs,
        max_depth=MAX_DEPTH,
        time_limit=time_limit,
        use_tt=True,
    )

    elapsed = perf_counter() - start

    assert snapshot(gs) == original
    assert move in gs.get_valid_moves()

    if stats["fallback_used"]:
        assert stats["completed_depth"] == 0
        assert score is None

    if stats["completed_depth"] > 0:
        assert score is not None

    overrun = max(0, elapsed - time_limit)

    return {
        "move": str(move),
        "score": score,
        "elapsed": elapsed,
        "overrun": overrun,
        "depth": stats["completed_depth"],
        "timed_out": stats["timed_out"],
        "fallback": stats["fallback_used"],
        "nodes": stats["nodes"],
    }


def main():

    all_results = []

    for name in TEST_POSITIONS:

        print("\n" + "=" * 75)
        print(name.upper())
        print("=" * 75)

        fen = POSITIONS[name]

        for time_limit in TIME_LIMITS:

            results = [
                run_search(fen, time_limit)
                for _ in range(REPETITIONS)
            ]

            all_results.extend(results)

            elapsed = median(
                r["elapsed"] for r in results
            )

            overrun = median(
                r["overrun"] for r in results
            )

            max_overrun = max(
                r["overrun"] for r in results
            )

            depths = [
                r["depth"] for r in results
            ]

            moves = [
                r["move"] for r in results
            ]

            fallback_count = sum(
                r["fallback"] for r in results
            )

            timeout_count = sum(
                r["timed_out"] for r in results
            )

            print(
                f"\nBudget: "
                f"{time_limit * 1000:,.0f} ms"
            )

            print(
                f"Median elapsed: "
                f"{elapsed * 1000:.3f} ms"
            )

            print(
                f"Median overrun: "
                f"{overrun * 1000:.3f} ms"
            )

            print(
                f"Maximum overrun: "
                f"{max_overrun * 1000:.3f} ms"
            )

            print(f"Completed depths: {depths}")
            print(f"Selected moves: {moves}")

            print(
                f"Timeouts: "
                f"{timeout_count}/{REPETITIONS}"
            )

            print(
                f"Fallbacks: "
                f"{fallback_count}/{REPETITIONS}"
            )

    print("\n" + "=" * 75)
    print("AGGREGATE TIME CONTROL RESULTS")
    print("=" * 75)

    print(f"Total searches: {len(all_results)}")

    print(
        "Median overrun: "
        f"{median(r['overrun'] for r in all_results) * 1000:.3f} ms"
    )

    print(
        "Maximum overrun: "
        f"{max(r['overrun'] for r in all_results) * 1000:.3f} ms"
    )

    print(
        "Timeouts: "
        f"{sum(r['timed_out'] for r in all_results)}"
    )

    print(
        "Fallbacks: "
        f"{sum(r['fallback'] for r in all_results)}"
    )

    print("Legal move validation: PASS")
    print("Game state restoration: PASS")


if __name__ == "__main__":
    main()
