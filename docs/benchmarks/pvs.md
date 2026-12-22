# Principal Variation Search

## Objective

Implement Principal Variation Search (PVS) and compare its correctness and computational efficiency against the existing Negamax alpha-beta search.

## Implementation

- Full-window search for the first ordered move.
- Integer null-window search for subsequent moves.
- Conditional full-window re-search.
- Alpha-beta pruning.
- MVV-LVA move ordering.
- Terminal evaluation and mate-distance scoring.
- Undo-safe recursive state management.
- Search instrumentation for nodes, cutoffs, null-window searches and re-searches.
- Independent Negamax reference implementation.

## Experimental Methodology

- Search depth: 3.
- Benchmark positions: 10.
- Measured repetitions: 3 per algorithm per position.
- Total measured searches: 60.
- Warm-up searches: 20.
- Timing statistic: median.
- Alternating algorithm execution order.
- Identical evaluation and move ordering configurations.

## Results

| Position | Negamax nodes | PVS nodes | Node reduction | Speedup |
|---|---:|---:|---:|---:|
| Starting position | 1659 | 1553 | 6.39% | 1.51x |
| White pawn advantage | 41 | 46 | -12.20% | 0.96x |
| Black pawn advantage | 63 | 101 | -60.32% | 0.62x |
| White queen advantage | 1063 | 924 | 13.08% | 1.00x |
| Black queen advantage | 817 | 853 | -4.41% | 1.00x |
| Kiwipete | 2438 | 2391 | 1.93% | 1.00x |
| White mate in one | 400 | 401 | -0.25% | 1.09x |
| Black mate in one | 400 | 406 | -1.50% | 1.30x |
| White material capture | 149 | 170 | -14.09% | 0.92x |
| Black material capture | 92 | 94 | -2.17% | 0.76x |
| Overall | 7122 | 6939 | 2.57% | 1.11x |

## Summary

- Negamax total nodes: 7,122.
- PVS total nodes: 6,939.
- Nodes eliminated: 183.
- Overall node reduction: 2.57%.
- Negamax sum of median execution times: 1.2307 seconds.
- PVS sum of median execution times: 1.1041 seconds.
- Measured overall speedup: 1.11x.
- Null-window searches: 6,256.
- Full-window re-searches: 69.
- Benchmark score equivalence: 10/10.
- Benchmark best move preservation: 10/10.

## Correctness Validation

The implementation passed 82 PVS-specific tests and the complete 369-test regression suite before compatibility-wrapper integration.

Validation included search score equivalence, terminal positions, mate-distance scoring, special moves, deterministic behaviour, state restoration, move ordering interaction, re-search execution and selected move optimality.

## Limitations

PVS reduced node counts in three of the ten benchmark positions and increased node counts in the remaining seven.

Performance depends on move ordering quality. Re-search overhead can make PVS less efficient in individual positions.

The experiment uses a small benchmark suite and shallow search depth. Timing measurements may be affected by system load.

No universal performance improvement, playing-strength improvement or Elo gain is claimed.

## Conclusion

PVS preserved the tested search results while reducing aggregate search effort by 2.57%. It was selected for integration as the default search algorithm, while retaining Negamax for future comparative experiments.

Further improvements will investigate transposition tables, iterative deepening and advanced move ordering.