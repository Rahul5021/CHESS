
import random

from queue import Queue
from statistics import median
from time import perf_counter

import chess_ai

from fen import load_fen, STARTING_FEN
from zobrist import compute_zobrist_hash


RUNS = 3
SEARCH_DEPTH = 3
SEED = 42


POSITIONS = [
    (
        "Starting position",
        STARTING_FEN,
    ),
    (
        "Kiwipete",
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/"
        "1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
    ),
    (
        "White mate in one",
        "7k/8/5KQ1/8/8/8/8/8 w - - 0 1",
    ),
    (
        "Black mate in one",
        "8/8/8/8/8/5kq1/8/7K b - - 0 1",
    ),
    (
        "White material capture",
        "7k/8/8/3q4/8/8/8/K2R4 w - - 0 1",
    ),
    (
        "Black material capture",
        "k2r4/8/8/8/3Q4/8/8/7K b - - 0 1",
    ),
]


def move_to_uci(move):
    if move is None:
        return "None"

    files = "abcdefgh"

    start = (
        files[move.start_cols]
        + str(8 - move.start_row)
    )

    end = (
        files[move.end_cols]
        + str(8 - move.end_row)
    )

    promotion = ""

    if move.is_pawn_promotion:
        promotion = move.promotion_choice.lower()

    return start + end + promotion


def benchmark_position(name, fen):
    print(f"\n{name}")
    print("-" * 65)

    times = []
    nodes = []
    speeds = []

    for run in range(RUNS):
        random.seed(SEED)

        gs = load_fen(fen)
        valid_moves = gs.get_valid_moves()

        original_key = gs.get_position_key()
        original_hash = gs.zobrist_hash
        original_history = gs.position_history[:]
        original_counts = gs.position_counts.copy()
        original_hash_log = gs.zobrist_hash_log[:]

        return_queue = Queue()

        start = perf_counter()

        chess_ai.find_best_move_pvs(
            gs,
            valid_moves.copy(),
            return_queue,
        )

        elapsed = perf_counter() - start

        best_move = return_queue.get_nowait()
        searched_nodes = chess_ai.move_count

        nps = searched_nodes / elapsed

        times.append(elapsed)
        nodes.append(searched_nodes)
        speeds.append(nps)

        # Verify that search preserves engine state.
        assert gs.get_position_key() == original_key
        assert gs.zobrist_hash == original_hash
        assert gs.zobrist_hash == compute_zobrist_hash(gs)

        assert gs.position_history == original_history
        assert gs.position_counts == original_counts
        assert gs.zobrist_hash_log == original_hash_log
        assert len(gs.moveLog) == 0

        legal = best_move in valid_moves

        outcome = "No move"

        if legal:
            gs.make_move(best_move)

            status = gs.get_game_status()

            if status["game_over"]:
                outcome = (
                    f'{status["reason"]}: '
                    f'{status["result"]}'
                )
            else:
                outcome = "Ongoing"

            gs.undo_move()

        print(
            f"Run {run + 1}: "
            f"Move={move_to_uci(best_move)} | "
            f"Time={elapsed:.4f}s | "
            f"Nodes={searched_nodes:,} | "
            f"NPS={nps:,.0f}"
        )

        print(f"Legal move: {legal}")
        print(f"Outcome: {outcome}")

    print("\nSummary")
    print(f"Median time:  {median(times):.4f}s")
    print(f"Median nodes: {median(nodes):,.0f}")
    print(f"Median NPS:   {median(speeds):,.0f}")


def main():
    chess_ai.DEPTH = SEARCH_DEPTH

    print("Original Chess AI Benchmark")
    print("=" * 65)
    print(f"Search depth: {SEARCH_DEPTH}")
    print(f"Runs per position: {RUNS}")
    print(f"Random seed: {SEED}")

    for name, fen in POSITIONS:
        benchmark_position(name, fen)


if __name__ == "__main__":
    main()
