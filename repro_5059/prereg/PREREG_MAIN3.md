# Pre-registration 3: "keep NoOverlap + more root cut rounds" on main. Written 2026-12-06T03:21:43+02:00

Binary: baseline/bin/sat_runner (main 8dc64bbc6, own Release build; sha256 f2654843b81daf02). 8 workers, 20 s limit, solver seeds 1,2, arms interleaved (rotating order). Other load: a kaggle process + an old python (~30 % of one core), reported as limitation.
Instances: fresh seeds 401..410 (never run). Families/sizes as before: rel1 26, rel2 46, feas 150, late 500, lmax 800, queens 200, perm 45; plus perm 70 (exploratory, reported but not part of the tests). Files repro/main3/*_b0.pbtxt.
Arms: ON = infer_all_diffs=true (current default). OFF = infer_all_diffs=false. R20 = infer_all_diffs=false + max_cut_rounds_at_level_zero=20.
Unit = instance; value = geo-mean over the 2 seeds of max(wall, 0.05 s); not OPTIMAL/INFEASIBLE (feas: any answer) counts as 20 s. Exact two-sided Wilcoxon on per-instance log ratios. Data seen before (seeds 201-206, 301-310, and the 3 perm / 7 other screening runs with rounds=20) are NOT pooled.
Tests (alpha = 0.05/5 = 0.01; min p with n=10 is 0.00195):
 T1..T4: OFF faster than ON by >= 1.5x geo-mean with p<0.01 in rel1, rel2, lmax, queens (replication of PREREG_MAIN2).
 T5: R20 faster than OFF by >= 1.5x with p<0.01 in perm 45.
Non-inferiority (no test, rule): for every other family F in {rel1, rel2, feas, late, lmax, queens}: geo-mean R20/OFF <= 1.10 and nOptimal(R20) >= nOptimal(OFF). If R20 violates it in any family, the rule "raise the rounds" is NOT safe and is reported as such.
Correctness: OPTIMAL objectives of any two arms of the same instance+seed must agree, else STOP and report.
Reported only: R20 vs ON in all families; perm 70.
Claim wording allowed: only for the families where the corresponding test/rule passes.
