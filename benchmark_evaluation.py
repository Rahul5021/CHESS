
from chess_ai import score_board, search_best_move
from fen import load_fen, STARTING_FEN


POSITIONS = {
    "Starting position": STARTING_FEN,

    "White pawn advantage":
        "7k/8/8/8/4P3/8/8/K7 w - - 0 1",

    "Black pawn advantage":
        "7k/8/8/4p3/8/8/8/K7 b - - 0 1",

    "White queen advantage":
        "7k/8/8/8/4Q3/8/8/K7 w - - 0 1",

    "Black queen advantage":
        "7k/8/8/4q3/8/8/8/K7 b - - 0 1",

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


def main():
    print("Chess Evaluation Benchmark")
    print("=" * 75)

    for name, fen in POSITIONS.items():
        gs = load_fen(fen)

        gs.get_valid_moves()

        static_score = score_board(gs)

        move, search_score, stats = search_best_move(
            gs,
            depth=3,
        )

        print(f"\n{name}")
        print("-" * 75)
        print(f"Static score: {static_score:.8f}")
        print(f"Search score: {search_score:.8f}")
        print(f"Best move: {move}")
        print(f"Nodes: {stats['nodes']:,}")
        print(f"Score type: {type(static_score).__name__}")


if __name__ == "__main__":
    main()
