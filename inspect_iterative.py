
from fen import load_fen, STARTING_FEN

from chess_ai import iterative_deepening


gs = load_fen(STARTING_FEN)

move, score, stats = iterative_deepening(
    gs,
    max_depth=4,
)

print("\nITERATIVE DEEPENING INSPECTION")
print("=" * 65)

for iteration in stats["iterations"]:

    print(f"\nDepth: {iteration['depth']}")
    print("-" * 40)

    print(f"Move: {iteration['move']}")
    print(f"Score: {iteration['score']}")
    print(f"Nodes: {iteration['nodes']:,}")
    print(f"Cutoffs: {iteration['cutoffs']:,}")
    print(f"Re-searches: {iteration['researches']:,}")
    print(f"TT hits: {iteration['tt_hits']:,}")
    print(f"TT cutoffs: {iteration['tt_cutoffs']:,}")
    print(f"TT entries: {iteration['tt_entries']:,}")

    print(
        f"Time: "
        f"{iteration['elapsed_time']:.4f}s"
    )

print("\nFINAL RESULT")
print("=" * 65)

print(f"Best move: {move}")
print(f"Score: {score}")
print(f"Completed depth: {stats['completed_depth']}")
print(f"Total nodes: {stats['nodes']:,}")
print(f"Total TT hits: {stats['tt_hits']:,}")
print(f"Total TT cutoffs: {stats['tt_cutoffs']:,}")

print(
    f"Total elapsed time: "
    f"{stats['elapsed_time']:.4f}s"
)
