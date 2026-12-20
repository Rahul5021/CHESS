# Iterative Deepening and Time-Controlled Search

## Objective

Implement interruptible chess search using iterative deepening, Principal Variation Search (PVS), and a shared draw-aware transposition table.

## Implementation

- Progressive depth-based search.
- Shared transposition table across iterations.
- Cooperative deadline enforcement using a monotonic performance counter.
- Exception-based recursive search interruption.
- Preservation of the last completed search result.
- Legal fallback move selection.
- Undo-safe interruption handling.
- Protection against storing incomplete search results.

## Fixed-Depth Performance

Ten benchmark positions were evaluated at depths 3 and 4 using three measured repetitions per configuration.

| Metric | Depth 3 | Depth 4 |
|---|---:|---:|
| Fixed PVS time | 0.9609 s | 2.8093 s |
| Iterative search time | 0.9497 s | 3.5088 s |
| Speedup | 1.012x | 0.801x |
| Fixed PVS nodes | 6,692 | 21,014 |
| Iterative nodes | 6,790 | 25,812 |
| Node reduction | -1.46% | -22.83% |
| Score equivalence | 10/10 | 10/10 |
| Best move equivalence | 10/10 | 10/10 |

Iterative deepening did not consistently improve fixed-depth performance. Its primary benefit is the ability to retain completed search results under a limited thinking-time budget.

## Time-Control Experiment

Four chess positions were evaluated using eight time budgets ranging from 0 to 2,000 milliseconds, with three repetitions per configuration.

| Metric | Result |
|---|---:|
| Total searches | 96 |
| Median deadline overrun | 0.738 ms |
| Maximum deadline overrun | 11.218 ms |
| Timeout events | 96 |
| Legal fallback events | 14 |
| Searches completing at least one iteration | 82 |
| Legal move validation | 96/96 |
| Game state restoration | 96/96 |

Twelve fallback events occurred under deliberately configured zero-time budgets. Two occurred in the Kiwipete position under a 10 ms budget.

All searches with budgets of at least 50 ms completed one or more iterations.

## Correctness Validation

All regression tests passed. Starting-position perft results matched reference counts through depth 4, and Kiwipete results matched reference counts through depth 3.

## Limitations

- Cooperative deadlines do not provide hard real-time guarantees.
- Interrupted-iteration nodes are excluded from cumulative search statistics.
- Early forced-mate termination is not implemented.
- Conservative transposition-table identity and depth restrictions limit cache reuse.
- Benchmark positions are insufficient to establish Elo or general playing-strength improvements.
- Results were obtained in a native Python environment and do not establish browser performance.

## Conclusion

Time-controlled iterative deepening provides a validated foundation for responsive interactive chess gameplay. Fixed-depth PVS remains available for controlled experiments and comparative benchmarking.

The next development milestone is browser integration using the existing Python chess engine.