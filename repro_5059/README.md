# Material for google/or-tools#5059 (NoOverlap -> AllDifferent conversion)

Everything here backs the comment on https://github.com/google/or-tools/issues/5059. Measured on main
`8dc64bbc6`, own Release build, 8 workers, 20 s limit.

## Quick reproducer

```
python gen_unit_scheduling.py 22 306 > rel1_n22_s306.pbtxt     # same file as rel1_n22_s306.pbtxt here
sat_runner --input rel1_n22_s306.pbtxt --params=infer_all_diffs:false   # OPTIMAL in ~0.1 s
sat_runner --input rel1_n22_s306.pbtxt --params=infer_all_diffs:true    # no proof after 20 s
```

## Results (campaign 3: 10 fresh instances per family, 2 solver seeds, arms interleaved)

ON = default (conversion), OFF = `infer_all_diffs:false`, R20 = OFF + `max_cut_rounds_at_level_zero:20`.
Median wall time and number of runs proved optimal (of 20); the analysis rule (exact two-sided Wilcoxon on the
per-instance geometric mean over seeds, Bonferroni alpha 0.01) was fixed in `prereg/PREREG_MAIN3.md` before the runs.

| family (n) | description | ON | OFF | R20 |
|---|---|---|---|---|
| rel1 (26) | 1 machine, release dates, sparse DAG, weighted sum of starts | 9.75 s (15) | 0.036 s (20) | 0.026 s (20) |
| rel2 (46) | 2 machines, same | 20.0 s (4) | 0.093 s (20) | 0.072 s (20) |
| lmax (800) | minimise max lateness | 20.4 s (0) | 0.449 s (20) | 0.469 s (20) |
| queens (200) | rows via unit NoOverlap, diagonals AllDifferent | 4.13 s (20) | 0.469 s (20) | 0.704 s (20) |
| late (500) | weighted number of late tasks | 1.54 s (20) | 0.501 s (20) | 0.521 s (20) |
| feas (150) | satisfaction only | 0.017 s (20) | 0.016 s (20) | 0.016 s (20) |
| perm (45) | unit NoOverlap on `[0,n-1]`, `x_i - x_j != d`, sum of positions | 20.0 s (0) | 20.0 s (1) | 3.36 s (20) |
| perm (70, exploratory) | same, larger | 20.0 s (0) | 20.0 s (0) | 20.0 s (8) |

OFF/ON geometric-mean ratios: rel1 0.009, rel2 0.007, lmax 0.022, queens 0.124, late 0.311, feas 1.000, perm 1.000.
p = 0.0020 (the minimum with 10 instances) for rel1, rel2, lmax, queens, late. R20/OFF on perm45: 0.164, p = 0.0020.
Where R20 is slower than OFF: queens 1.33 (p = 0.23), lmax 1.09; the other families are within 4 %. No objective
disagreements between arms when both proved optimality. Campaign 2 (`prereg/PREREG_MAIN2.md`, seeds 301-310) shows the
same OFF/ON picture.

## Ablation (exploratory, `10.0.0rc1`, rel1, 10 instances, 30 s)

| change | effect on the NoOverlap arm |
|---|---|
| `cut_level:0` | 0/10 optimal, advantage gone |
| `use_precedences_in_disjunctive_constraint:false`, `max_size_to_create_precedence_literals_in_disjunctive:0` | no change |
| `linearization_level:0` | no change |

On the converted arm `expand_alldiff_constraints:true` is ~30x faster than the default conversion, still ~13x slower
than keeping the NoOverlap. In the LP log the NoOverlap arm uses `NoOverlapCompletionTime*` and
`NoOverlapDisjunctionOnStart/End` cuts; the AllDifferent arm has only `AllDiff_*` plus generic CG/MIR cuts.

## perm and the root cut loop

For `perm` the optimum equals the pure sorted assignment, so the proof only needs the permutahedron bound. One LP
worker at level 0 raises the bound round by round (2992 -> 3391 -> ... -> 3710 after ~27 rounds, optimum 3730) with some
non-improving rounds in between; the default `max_cut_rounds_at_level_zero` is 1. The prototype of an adaptive loop is
the single commit on branch `adaptive-root-cut-rounds-5059` of this fork (+30/-3 lines in
`ortools/sat/linear_programming_constraint.cc`). It solves 3/3 tuning instances (8-16 s) vs. 0/3 by default, is
slower than a fixed 20 rounds (2-3 s), and only `sat_linear_programming_constraint_test` was run on it.

## Limitations

All instances are synthetic and no difference was seen on the model attached to the issue. 10 instances per family,
8 workers, one machine with a small background load (~30 % of a core). The ablation was done on `10.0.0rc1` and not
repeated on main. In `10.0.0rc1` the conversion helped on `perm` only because the AllDifferent was auto-expanded into
assignment Booleans; the expansion rule changed in `a0a61a07`.

## Files

- `gen_unit_scheduling.py`, `rel1_n22_s306.pbtxt`: reproducer.
- `scripts/`: generators of the other families (`phase0.py`, `phase2b.py`, `phase3b.py`; `phase*b.py` read `BOTH=1`
  to add an explicit AllDifferent, not used in the final comparison), `export_main3.py` (writes the text protos),
  `analyze_main2.py` / `analyze_main3.py` (the analysis), `run_one.py`.
- `results/results_main2.tsv`, `results/results_main3.tsv`: one line per run; `results/instances_main3.tar.gz`: the
  80 instances of campaign 3 as text protos.
- `prereg/`: the analysis plans written before running campaigns 2 and 3.

Scripts and text prepared with help from Claude Code.
