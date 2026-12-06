"""One CP-SAT solve of a CpModelProto text file; prints one JSON line.

usage: run_one.py MODEL.txt INFER_ALL_DIFFS(0/1) SEED WORKERS TLIMIT [LOG(0/1)] [extra params as k=v ...]
"""
import json
import sys
import time

from ortools.sat.python import cp_model

path, infer, seed, workers, tlimit = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
log = len(sys.argv) > 6 and sys.argv[6] == "1"
extra = sys.argv[7:]

model = cp_model.CpModel()
with open(path) as f:
    model.proto.parse_text_format(f.read())
solver = cp_model.CpSolver()
p = solver.parameters
p.infer_all_diffs = bool(infer)
p.random_seed = seed
p.num_workers = workers
p.max_time_in_seconds = tlimit
p.log_search_progress = log
for kv in extra:
    k, v = kv.split("=")
    cur = getattr(p, k)
    setattr(p, k, type(cur)(v) if not isinstance(cur, bool) else v in ("1", "true", "True"))

t0 = time.time()
status = solver.solve(model)
wall = time.time() - t0
print(json.dumps({
    "infer": infer, "seed": seed, "workers": workers, "extra": extra,
    "status": solver.status_name(status), "wall": round(wall, 2),
    "det": round(solver.response_proto.deterministic_time, 2),
    "conflicts": solver.num_conflicts, "branches": solver.num_branches,
}), flush=True)
