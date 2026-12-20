
from fen import load_fen, STARTING_FEN

from chess_ai import search_best_move_pvs

from transposition_table import TranspositionTable

from time import perf_counter


gs = load_fen(STARTING_FEN)

table = TranspositionTable()

for name, use_tt in [
    ("PVS without TT", False),
    ("PVS with cold TT", True),
    ("PVS with warm TT", True),
]:

    start = perf_counter()

    move, score, stats = search_best_move_pvs(
        gs,
        depth=3,
        use_tt=use_tt,
        tt=table,
    )

    elapsed = perf_counter() - start

    print(f"\n{name}")
    print("-" * 45)

    print(f"Move: {move}")
    print(f"Score: {score}")
    print(f"Time: {elapsed:.4f}s")

    for metric, value in stats.items():
        print(f"{metric}: {value:,}")

    if stats["tt_probes"]:

        hit_rate = (
            stats["tt_hits"]
            / stats["tt_probes"]
        ) * 100

        print(f"TT hit rate: {hit_rate:.2f}%")
