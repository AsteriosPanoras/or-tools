"""Phase 2: unit-interval scheduling with objectives NOT equal to a weighted sum of starts.

usage: phase2.py FAMILY N INST_SEED INFER(0/1) SOLVER_SEED WORKERS TLIMIT
families: feas  satisfaction only: release dates + deadlines (tight), sparse DAG, one machine
          late  minimise weighted number of late tasks (reified start > due), release dates
          lmax  minimise maximum lateness (start - due), release dates, sparse DAG
"""
import json
import os
import random
import sys
import time

from ortools.sat.python import cp_model

fam, n, iseed, infer, sseed, workers, tlimit = (
    sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]),
    int(sys.argv[5]), int(sys.argv[6]), float(sys.argv[7]))

rnd = random.Random(iseed * 7919 + n)
m = cp_model.CpModel()
H = 3 * n
rel = [rnd.randint(0, n // 2) for _ in range(n)]
slack = rnd.randint(2, 6)
# planted order guarantees feasibility for 'feas'; due = planted slot + noise
perm = sorted(range(n), key=lambda i: rel[i] + rnd.random())
slot = {}
t = 0
for i in perm:
    t = max(t, rel[i])
    slot[i] = t
    t += 1
if fam == "feas":
    due = [slot[i] + rnd.randint(0, slack) for i in range(n)]
else:
    due = [slot[i] + rnd.randint(-3, slack) for i in range(n)]

if fam == "feas":
    starts = [m.new_int_var(rel[i], min(H, due[i]), f"s{i}") for i in range(n)]
else:
    starts = [m.new_int_var(rel[i], H, f"s{i}") for i in range(n)]
ivs = [m.new_interval_var(starts[i], 1, starts[i] + 1, f"i{i}") for i in range(n)]
m.add_no_overlap(ivs)
if os.environ.get("BOTH") == "1":
    m.add_all_different(starts)
order = perm  # edges go from earlier to later planted slot, so the planted solution stays feasible
for pos in range(1, n):
    if rnd.random() < 0.4:
        a = order[rnd.randint(max(0, pos - 10), pos - 1)]
        m.add(starts[order[pos]] >= starts[a] + 1)

if fam == "late":
    late = [m.new_bool_var(f"l{i}") for i in range(n)]
    for i in range(n):
        m.add(starts[i] <= due[i]).only_enforce_if(late[i].negated())
        m.add(starts[i] >= due[i] + 1).only_enforce_if(late[i])
    m.minimize(sum(rnd.randint(1, 9) * late[i] for i in range(n)))
elif fam == "lmax":
    lm = m.new_int_var(-H, H, "lmax")
    for i in range(n):
        m.add(lm >= starts[i] - due[i])
    m.minimize(lm)
elif fam != "feas":
    raise SystemExit("unknown family")

solver = cp_model.CpSolver()
p = solver.parameters
p.infer_all_diffs = bool(infer)
p.random_seed = sseed
p.num_workers = workers
p.max_time_in_seconds = tlimit
t0 = time.time()
status = solver.solve(m)
wall = time.time() - t0
print(json.dumps({
    "fam": fam, "n": n, "iseed": iseed, "infer": infer, "sseed": sseed,
    "status": solver.status_name(status), "wall": round(wall, 2),
    "obj": solver.objective_value if status in (cp_model.OPTIMAL, cp_model.FEASIBLE) and fam != "feas" else None,
    "bound": solver.best_objective_bound if fam != "feas" else None,
}), flush=True)
