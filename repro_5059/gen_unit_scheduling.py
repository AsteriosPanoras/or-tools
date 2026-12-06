"""Unit-interval single-machine scheduling with release dates, a sparse precedence DAG and a
weighted sum-of-starts objective. NoOverlap over unit-size intervals => converted to AllDifferent
by the presolve unless infer_all_diffs=false.

usage: python gen_unit_scheduling.py N INSTANCE_SEED > model.pbtxt
"""
import random
import sys

from ortools.sat.python import cp_model

n, iseed = int(sys.argv[1]), int(sys.argv[2])
rnd = random.Random(iseed * 1000003 + n)
m = cp_model.CpModel()
H = 4 * n

starts = [m.new_int_var(rnd.randint(0, n // 2), H, f"s{i}") for i in range(n)]
m.add_no_overlap([m.new_interval_var(starts[i], 1, starts[i] + 1, f"i{i}") for i in range(n)])
for j in range(1, n):  # sparse DAG: at most one predecessor within the last 10 tasks
    for i in rnd.sample(range(max(0, j - 10), j), min(rnd.randint(0, 1), j - max(0, j - 10))):
        m.add(starts[j] >= starts[i] + rnd.choice([1, 2]))
m.minimize(sum(rnd.randint(1, 9) * starts[i] for i in range(n)))
print(m.proto)
