"""Phase 3 (exploratory): permutation-style unit-interval models where the conversion could help.
usage: phase3.py FAMILY N INST_SEED INFER SOLVER_SEED WORKERS TLIMIT
families: queens  n-queens, rows via no_overlap of unit intervals, diagonals via all_different
          perm    pure permutation of n unit tasks with random 'x_i != x_j + d' side constraints and a linear objective on positions
"""
import json
import os, random, sys, time
from ortools.sat.python import cp_model
fam, n, iseed, infer, sseed, workers, tlimit = (sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), float(sys.argv[7]))
rnd = random.Random(iseed * 104729 + n)
m = cp_model.CpModel()
if fam == "queens":
    q = [m.new_int_var(0, n - 1, f"q{i}") for i in range(n)]
    m.add_no_overlap([m.new_interval_var(q[i], 1, q[i] + 1, f"i{i}") for i in range(n)])
    if os.environ.get("BOTH") == "1":
        m.add_all_different(q)
    m.add_all_different([q[i] + i for i in range(n)])
    m.add_all_different([q[i] - i for i in range(n)])
    # break the trivial symmetry-free shuffle: random fixed first queen so seeds differ
    m.add(q[0] == rnd.randint(0, n - 1))
elif fam == "perm":
    x = [m.new_int_var(0, n - 1, f"x{i}") for i in range(n)]
    m.add_no_overlap([m.new_interval_var(x[i], 1, x[i] + 1, f"i{i}") for i in range(n)])
    if os.environ.get("BOTH") == "1":
        m.add_all_different(x)
    for _ in range(n):
        i, j = rnd.sample(range(n), 2)
        m.add(x[i] - x[j] != rnd.randint(1, 4))
    m.minimize(sum(rnd.randint(1, 9) * x[i] for i in range(n)))
else:
    raise SystemExit("unknown")
s = cp_model.CpSolver(); p = s.parameters
p.infer_all_diffs = bool(infer); p.random_seed = sseed; p.num_workers = workers; p.max_time_in_seconds = tlimit
t0 = time.time(); st = s.solve(m); w = time.time() - t0
print(json.dumps({"fam": fam, "n": n, "iseed": iseed, "infer": infer, "sseed": sseed, "status": s.status_name(st), "wall": round(w, 2), "obj": s.objective_value if fam == "perm" and st in (cp_model.OPTIMAL, cp_model.FEASIBLE) else None}), flush=True)
