# diff-algorithm-myers

Two diff algorithms side by side: an LCS table you can read in one screen, and Myers' O(ND) search
that gets the same minimal edit script in a fraction of the time on large inputs.

## Layout

```
myers/diff.py        lcs_diff, myers_diff, edit_distance, apply_edits
tests/test_diff.py   7 tests: both scripts rebuild the target, minimal edit counts, validation
demo.py             the runs whose output is below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
 length  changes  edits   lcs ms  myers ms  speedup
    100        5      7      1.3       0.0    34.0x
    500       20     31     31.7       0.2   135.2x
   2000       50     73    503.6       1.1   451.6x
   5000      100    137   3196.9       3.5   923.9x

when the sequences are unrelated, both degenerate to n + m edits
  length 200: 400 edits in 17.3 ms
  length 1000: 2000 edits in 457.7 ms

a line diff, as you would see in a terminal
  - def total(items):
  + def total(items, tax=0.0):
        result = 0
        for item in items:
            result += item.price
  -     return result
  +     result *= 1 + tax
  +     return round(result, 2)
  5 edits across 5 and 6 lines
```

`python -m pytest -q`:

```
7 passed in 0.01s
```

## What the numbers say

- Both algorithms return the same minimal edit count on every case, verified against the LCS-based
  minimum rather than against difflib, which is greedy and not always minimal.
- Myers wins as the sequences grow: 34x faster at length 100, 135x at 500, 452x at 2,000 and 924x at
  5,000 with 100 edits. The LCS table is quadratic in time and memory; Myers is O((n+m)D).
- When the sequences have nothing in common the edit count is n+m by definition, and Myers degrades
  to 17 ms at length 200 and 458 ms at length 1,000, which is the known worst case of the algorithm.
- The line diff of a small Python function shows 5 edits across 5 and 6 lines, printed in the usual
  marker style.

## Limits

- Myers here is the basic greedy version with a full trace, so memory grows with D. The linear-space
  refinement (divide and conquer) is not implemented.
- No patience or histogram heuristics, so large files with repeated boilerplate produce noisy diffs.
- Token-level only: the demo splits lines itself, and there is no hunk grouping or unified-diff
  output format.
- `apply_edits` is a consistency check for the tests, not an incremental patcher.
