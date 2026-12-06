"""Export instances of each family (BOTH=0/1) as pbtxt for sat_runner. usage: export_main.py"""
import os, sys, subprocess
V = "venv_parent/v/bin/python"
specs = [("phase0b.py", "rel1", 26), ("phase0.py", "rel2", 46), ("phase2b.py", "feas", 150), ("phase2b.py", "late", 500),
         ("phase2b.py", "lmax", 800), ("phase3b.py", "queens", 200), ("phase3b.py", "perm", 45), ("phase3b.py", "perm", 70)]
code = '''
import sys, os
sys.argv=["g", "{fam}", "{n}", "{iseed}", "0", "1", "8", "10"]
src=open("scripts/{gen}").read()
marker = "s = cp_model.CpSolver()" if "{gen}".startswith("phase3") else "solver = cp_model.CpSolver()"
src=src.split(marker)[0]
ns={{}}; exec(compile(src,"gen","exec"),ns)
open("repro/main3/{fam}_{n}_{iseed}_b{b}.pbtxt","w").write(str(ns["m"].proto))
'''
for gen, fam, n in specs:
    for iseed in range(401, 411):
        for b in (0,):
            if b == 1 and fam == "rel2": continue
            env = dict(os.environ, BOTH=str(b))
            r = subprocess.run([V, "-I", "-c", code.format(gen=gen, fam=fam, n=n, iseed=iseed, b=b)], env=env, capture_output=True, text=True)
            if r.returncode: print("FAIL", gen, fam, iseed, b, r.stderr[-200:]); sys.exit(1)
print("exported", len(os.listdir("repro/main3")))
