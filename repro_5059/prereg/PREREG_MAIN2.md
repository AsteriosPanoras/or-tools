# Pre-registration 2: confirmation on main, 10 fresh instances per family. Written 2026-12-06T02:36:34+02:00

Binary: baseline/bin/sat_runner (main 8dc64bbc6, Release, own build). 8 workers, limit 20 s, machine idle, arms interleaved (order alternates), solver seeds 1,2.
Instances: instance seeds 301..310 (never seen before this note), same generators/sizes as PREREG_MAIN.md: rel1 26, rel2 46, feas 150, late 500, lmax 800, queens 200, perm 45. Models in repro/main2/*_b0.pbtxt.
Arms: ON = infer_all_diffs=true (conversion, current default), OFF = infer_all_diffs=false (NoOverlap kept). No BOTHX arm.
Unit = instance; value = geo-mean over 2 seeds of wall, unsolved (not OPTIMAL/INFEASIBLE; for feas any answer) counted as 20 s. Data of seeds 201-206 (results_main.tsv) were seen and are NOT pooled.
Test: two-sided exact Wilcoxon signed-rank on log(OFF/ON) per instance, 7 families => Bonferroni alpha = 0.05/7 = 0.00714 (reachable with n=10: min p = 0.00195).
Hypotheses (fixed now): H1 OFF faster than ON by >=1.5x geo-mean AND p<0.00714 in rel1, rel2, lmax, queens, late. H0 (no difference) for feas and perm; for these two I only report numbers (a result either way is informative). 
Decision: the claim "on main, the conversion hurts in family F" is made only for families where H1 is met. Everything else is reported as not confirmed. Optimal values of OFF vs ON must agree whenever both are OPTIMAL (otherwise STOP and report a correctness issue).
