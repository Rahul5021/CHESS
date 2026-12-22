# Integer Centipawn Evaluation

## Objective

Convert the chess engine's fractional pawn-based evaluation into integer centipawn scores while preserving existing evaluation weights and search behaviour.

This conversion establishes a suitable numerical representation for Principal Variation Search and integer null-window searches.

## Implementation

- Converted material values into centipawns.
- Precomputed integer piece-square tables during module initialisation.
- Implemented validated conversion of fractional positional weights.
- Converted pawn structure bonuses and penalties into integers.
- Converted check bonuses and penalties into centipawns.
- Increased the checkmate constant from 1,000 to 100,000.
- Retained a one-unit mate-distance adjustment per ply.
- Removed an unused ninth row from the black pawn piece-square table.
- Preserved the existing positional evaluation heuristics.

## Experimental Results

Search depth: 3

| Position | Original search score | Integer search score | Original nodes | Integer nodes |
|---|---:|---:|---:|---:|
| Starting position | 1.00 | 100 | 1679 | 1659 |
| White pawn advantage | 1.10 | 110 | 41 | 41 |
| Black pawn advantage | 1.00 | 100 | 65 | 63 |
| White queen advantage | 9.85 | 985 | 1063 | 1063 |
| Black queen advantage | 9.85 | 985 | 834 | 817 |
| Kiwipete | 6.10 | 610 | 2438 | 2438 |
| White mate in one | 999 | 99999 | 400 | 400 |
| Black mate in one | 999 | 99999 | 400 | 400 |
| White material capture | 5.80 | 580 | 149 | 149 |
| Black material capture | 5.80 | 580 | 92 | 92 |
| Total | — | — | 7161 | 7122 |

## Results Summary

- Static evaluation equivalence: 10/10.
- Search evaluation equivalence: 10/10.
- Best move preservation: 10/10.
- Total searched node reduction: 0.54%.
- New evaluation tests: 41.
- Full automated regression suite: 287/287 passed.
- Kiwipete perft validation: 3/3 passed.

## Limitations

The existing pawn structure heuristics and positional asymmetries remain unchanged.

The duplicated active row in the black pawn table was deliberately retained to preserve existing evaluation behaviour.

The node reduction is consistent with the elimination of floating-point rounding differences, but its exact cause has not been independently established.

No controlled execution-time or playing-strength improvement is claimed.

The benchmark covers a limited set of ten positions and does not establish universal search equivalence.

## Reproduction

```bash
python benchmark_evaluation.py
python -m pytest tests/test_evaluation.py -v
python -m pytest -q
python benchmark_engine.py
python benchmark_positions.py
```

## Conclusion

The active evaluation system now uses integer centipawn scores. The tested positions retain their intended evaluation values and selected moves, establishing the foundation for implementing Principal Variation Search.