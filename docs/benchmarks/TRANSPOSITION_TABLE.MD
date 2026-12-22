# Transposition Table Implementation and Benchmark

## Objective

Improve Principal Variation Search efficiency by reusing previously calculated search results while preserving fixed-depth search correctness.

## Implementation

The transposition table supports:

- Bounded storage with FIFO eviction.
- Depth-preferred entry replacement.
- Exact, lower and upper search bounds.
- Mate-distance score normalisation.
- Equal-depth cached-score reuse.
- Draw-history-aware composite search keys.
- Exact position identity for Zobrist collision protection.
- Immutable cached move identities.
- Legal transposition table move ordering.
- Optional integration with Principal Variation Search.
- Cache activity instrumentation.

## Experimental Methodology

Ten benchmark positions were evaluated at search depths 3 and 4.

Each configuration used three measured repetitions following warm-up searches. Execution order alternated between configurations, and cached searches used fresh transposition tables.

Median execution times were recorded for each position. Search scores and tracked game-state preservation were verified.

The experiment comprised 120 measured searches and 40 warm-up searches.

## Aggregate Results

| Metric | Depth 3 | Depth 4 |
|---|---:|---:|
| Baseline execution time | 1.0084s | 5.2231s |
| TT execution time | 0.9083s | 4.1263s |
| Speedup | 1.110x | 1.266x |
| Baseline nodes | 6,939 | 24,820 |
| TT nodes | 6,692 | 21,014 |
| Node reduction | 3.56% | 15.33% |
| TT probes | 601 | 6,605 |
| TT hits | 65 | 296 |
| TT hit rate | 10.82% | 4.48% |
| TT cutoffs | 23 | 187 |
| Faster positions | 4/10 | 7/10 |

## Starting Position Results

At depth 4, the transposition table reduced search nodes from 12,753 to 9,107, representing a 28.59% reduction.

Execution time decreased from 1.9730 seconds to 1.3572 seconds, corresponding to a 1.454x speedup.

## Warm Cache Experiment

An exploratory repeated search of the starting position at depth 3 produced the following results:

| Configuration | Nodes | Execution time |
|---|---:|---:|
| Without TT | 1,553 | 0.3391s |
| Cold TT | 1,332 | 0.4889s |
| Warm TT | 21 | 0.0045s |

The warm cache reduced search nodes by 98.65% relative to the uncached search.

This experiment demonstrates repeated-search reuse but should not be interpreted as representative of normal gameplay performance.

## Correctness

All 20 position-depth benchmark cases produced identical evaluation scores and selected moves with and without the transposition table.

Both white and black mate-in-one positions remained correctly evaluated.

## Limitations

- Composite cache keys introduce additional hashing and memory overhead.
- Conservative repetition-history matching limits transposition reuse.
- Equal-depth score reuse prioritises fixed-depth correctness over more aggressive caching.
- Terminal positions and depth-zero evaluations are not cached.
- Memory consumption has not yet been measured.
- Timing measurements remain susceptible to system-level variability.
- Results do not establish an improvement in playing strength or Elo.
- Browser-based performance remains untested.

## Conclusion

The transposition table demonstrated reduced search effort and improved aggregate execution time, with greater benefits observed at depth 4 than at depth 3.

The active engine will enable transposition table support while retaining an uncached reference configuration for future experiments.

Future work includes iterative deepening, time-controlled search and more realistic gameplay benchmarks.