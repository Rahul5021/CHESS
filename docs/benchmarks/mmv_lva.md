# MVV-LVA Move Ordering Experiment

## Objective

Evaluate whether capture and promotion ordering reduces the computational cost of Negamax search with alpha-beta pruning while preserving fixed-depth search scores.

## Methodology

- Search algorithm: Negamax with alpha-beta pruning.
- Search depth: 3.
- Repetitions: 3 per configuration.
- Configurations: natural move ordering and MVV-LVA with promotion prioritisation.
- Execution order: alternated between configurations.
- Reported execution times: median.
- Environment: Windows, Python 3.14.2.
- Evaluation function: unchanged between configurations.

## Results

| Position | Baseline nodes | Ordered nodes | Baseline time (s) | Ordered time (s) | Speedup |
|---|---:|---:|---:|---:|---:|
| Starting position | 1751 | 1679 | 0.2227 | 0.2182 | 1.02x |
| Kiwipete | 17374 | 2438 | 5.9803 | 0.4645 | 12.87x |
| White mate in one | 400 | 400 | 0.0840 | 0.0637 | 1.32x |
| Black mate in one | 400 | 400 | 0.1030 | 0.1068 | 0.96x |
| White material capture | 675 | 149 | 0.1038 | 0.0289 | 3.59x |
| Black material capture | 359 | 92 | 0.0689 | 0.0123 | 5.61x |

## Aggregate Results

- Baseline nodes: 20,959.
- Ordered nodes: 5,158.
- Node reduction: 75.39%.
- Sum of baseline median execution times: 6.5627 seconds.
- Sum of ordered median execution times: 0.8944 seconds.
- Aggregate speedup: 7.34x.

## Correctness Validation

- 246 automated tests passed.
- 39 move ordering tests passed.
- 24 search score equivalence tests passed.
- All six benchmark positions retained identical search scores.
- Legal move selection and tested position restoration invariants were preserved.

## Conclusion

MVV-LVA move ordering substantially reduced search complexity in capture-rich positions. The largest observed improvement occurred in Kiwipete, with an 85.97% reduction in searched nodes and a 12.87x execution-time speedup.

The optimisation produced limited improvements in positions without immediate tactical captures.

## Limitations

The experiment used six benchmark positions, a fixed search depth and three repetitions per configuration. Timing measurements may be influenced by system load. Aggregate performance is dominated by Kiwipete. These results do not establish general playing strength or an Elo improvement.

## Reproduction

Run the following commands from the repository root:

    python -m pytest -q
    python benchmark_move_ordering.py