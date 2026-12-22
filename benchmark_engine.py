
from time import perf_counter
from chess_engine import GameState


def perft(game_state, depth):
    if depth == 0:
        return 1

    nodes = 0
    valid_moves = game_state.get_valid_moves()

    for move in valid_moves:
        game_state.make_move(move)
        nodes += perft(game_state, depth - 1)
        game_state.undo_move()

    return nodes


def benchmark():
    expected_results = {
        1: 20,
        2: 400,
        3: 8902,
        4: 197281,
    }

    for depth, expected in expected_results.items():
        game_state = GameState()

        start = perf_counter()
        nodes = perft(game_state, depth)
        elapsed = perf_counter() - start

        status = "PASS" if nodes == expected else "FAIL"

        print(
            f"Depth: {depth} | "
            f"Nodes: {nodes:,} | "
            f"Expected: {expected:,} | "
            f"Time: {elapsed:.4f}s | "
            f"NPS: {nodes / elapsed:,.0f} | "
            f"{status}"
        )


if __name__ == "__main__":
    benchmark()
