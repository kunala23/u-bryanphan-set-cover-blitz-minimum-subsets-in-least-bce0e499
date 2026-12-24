# Set Cover Blitz: Minimum Subsets in Least CPU

[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) [![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/kunala23/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard) [![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/kunala23/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Entry for the make.fun bounty of the same name. `main.py` (Python 3,
standard library only) reads the batch in the single `<id>.in` file in
`$MAKEFUN_INPUT_DIR` (default `/input`) — `T`, then per instance
`U M` and `M` subsets — and writes the exact minimum cover size per
instance (or `-1` when impossible), one per line, to `<id>.out` in
`$MAKEFUN_OUTPUT_DIR` (default `/output`).

## Approach

Iterative-deepening decision search: with a greedy cover as the cap,
ask "can the rest be covered with d subsets?" for d from a lower bound
upward; the first yes is the optimum.

- Reduction first: empty, duplicate and contained subsets are dropped,
  and redundant elements (whose covering subsets are a superset of
  another element's) leave the universe to be covered.
- The decision search branches on the uncovered element contained in
  the fewest subsets, trying them by decreasing gain and skipping
  gain-dominated candidates.
- Pruning bounds: a packing bound (pairwise incompatible uncovered
  elements each need their own subset) and a top-gains bound (the d
  largest available gains, summed overlap-free, must reach the
  uncovered count). Failed masks are memoised with the greatest d
  proven too small, carrying over between deepening rounds.

## Run

```sh
mkdir -p in out
cp sample.in in/
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 main.py
cat out/sample.out
```

## Tests

All four public kit examples match exactly; 600 randomized small
instances (U ≤ 12) agree with brute-force enumeration, as do edge
cases (empty subsets, whole-universe subset, singletons, impossible
instances).
