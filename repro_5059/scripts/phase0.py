"""Phase 0: synthetic unit-interval scheduling families; one solve per process, prints one JSON line.

usage: phase0.py FAMILY N INST_SEED INFER(0/1) SOLVER_SEED WORKERS TLIMIT
families: pipe1  single machine, unit tasks, DAG with latencies, min makespan
          pipe2  two typed machines (two no_overlap), DAG with latencies, min makespan
          multi  3 machines, optional unit intervals (exactly one), DAG with latencies, min makespan
          wct    single machine, unit tasks, release dates + sparse DAG, min weighted sum of starts
"""
import json
import random
import sys
import time

from ortools.sat.python import cp_model

fam, n, iseed, infer, sseed, workers, tlimit = (
    sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]),
    int(sys.argv[5]), int(sys.argv[6]), float(sys.argv[7]))

weighted = fam.endswith("w")
if weighted:
    fam = fam[:-1]
rnd = random.Random(iseed * 1000003 + n)
m = cp_model.CpModel()
H = 4 * n


def dag(n, window, maxpred, lat_choices):
    edges = []
    for j in range(1, n):
        k = rnd.randint(0, maxpred)
        lo = max(0, j - window)
        preds = rnd.sample(range(lo, j), min(k, j - lo))
        for i in preds:
            edges.append((i, j, rnd.choice(lat_choices)))
    return edges


if fam in ("pipe1", "pipe2"):
    starts = [m.new_int_var(0, H, f"s{i}") for i in range(n)]
    ivs = [m.new_interval_var(starts[i], 1, starts[i] + 1, f"i{i}") for i in range(n)]
    if fam == "pipe1":
        m.add_no_overlap(ivs)
    else:
        typ = [rnd.randint(0, 1) for _ in range(n)]
        for t in (0, 1):
            m.add_no_overlap([ivs[i] for i in range(n) if typ[i] == t])
    for i, j, lat in dag(n, 6, 3, [2, 3, 4, 5, 6]):
        m.add(starts[j] >= starts[i] + lat)
    if weighted:
        m.minimize(sum(rnd.randint(1, 9) * starts[i] for i in range(n)))
    else:
        mk = m.new_int_var(0, H, "mk")
        for i in range(n):
            m.add(mk >= starts[i] + 1)
        m.minimize(mk)
elif fam == "multi":
    K = 3
    starts = [m.new_int_var(0, H, f"s{i}") for i in range(n)]
    per = [[] for _ in range(K)]
    for i in range(n):
        pres = [m.new_bool_var(f"p{i}_{k}") for k in range(K)]
        m.add_exactly_one(pres)
        for k in range(K):
            per[k].append(m.new_optional_interval_var(starts[i], 1, starts[i] + 1, pres[k], f"i{i}_{k}"))
    for k in range(K):
        m.add_no_overlap(per[k])
    for i, j, lat in dag(n, 6, 3, [2, 3, 4]):
        m.add(starts[j] >= starts[i] + lat)
    if weighted:
        m.minimize(sum(rnd.randint(1, 9) * starts[i] for i in range(n)))
    else:
        mk = m.new_int_var(0, H, "mk")
        for i in range(n):
            m.add(mk >= starts[i] + 1)
        m.minimize(mk)
elif fam == "wct":
    starts = []
    for i in range(n):
        r = rnd.randint(0, n // 2)
        starts.append(m.new_int_var(r, H, f"s{i}"))
    ivs = [m.new_interval_var(starts[i], 1, starts[i] + 1, f"i{i}") for i in range(n)]
    m.add_no_overlap(ivs)
    for i, j, lat in dag(n, 10, 1, [1, 2]):
        m.add(starts[j] >= starts[i] + lat)
    m.minimize(sum(rnd.randint(1, 9) * starts[i] for i in range(n)))
elif fam in ("rel1", "rel2", "rel3"):
    K = int(fam[3])
    starts = []
    for i in range(n):
        r = rnd.randint(0, n // (2 * K))
        starts.append(m.new_int_var(r, H, f"s{i}"))
    if K == 1:
        m.add_no_overlap([m.new_interval_var(starts[i], 1, starts[i] + 1, f"i{i}") for i in range(n)])
    elif K == 2:
        typ = [rnd.randint(0, 1) for _ in range(n)]
        ivs = [m.new_interval_var(starts[i], 1, starts[i] + 1, f"i{i}") for i in range(n)]
        for t in (0, 1):
            m.add_no_overlap([ivs[i] for i in range(n) if typ[i] == t])
    else:
        per = [[] for _ in range(K)]
        for i in range(n):
            pres = [m.new_bool_var(f"p{i}_{k}") for k in range(K)]
            m.add_exactly_one(pres)
            for k in range(K):
                per[k].append(m.new_optional_interval_var(starts[i], 1, starts[i] + 1, pres[k], f"i{i}_{k}"))
        for k in range(K):
            m.add_no_overlap(per[k])
    for i, j, lat in dag(n, 10, 1, [1, 2]):
        m.add(starts[j] >= starts[i] + lat)
    m.minimize(sum(rnd.randint(1, 9) * starts[i] for i in range(n)))
else:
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
    "fam": fam + ("w" if weighted else ""), "n": n, "iseed": iseed, "infer": infer, "sseed": sseed,
    "status": solver.status_name(status), "wall": round(wall, 2),
    "obj": solver.objective_value if status in (cp_model.OPTIMAL, cp_model.FEASIBLE) else None,
    "bound": solver.best_objective_bound,
    "conflicts": solver.num_conflicts,
}), flush=True)
