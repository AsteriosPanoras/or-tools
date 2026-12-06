import math, collections
rows=[l.rstrip("\n").split("\t") for l in open("results_main3.tsv") if l.strip() not in("","DONE")]
d=collections.defaultdict(lambda: collections.defaultdict(dict))
for r in rows:
    fam,n,i,s,arm,res=r[:6]
    st=res.split("status: ")[1].split()[0]; w=float(res.split("walltime: ")[1].split()[0])
    ob=res.split("objective: ")[1].split()[0] if "objective:" in res else None
    d[(fam,n)][i][(arm,s)]=(st,w,ob)
def ok(fam,st): return st in("OPTIMAL","INFEASIBLE") or (fam=="feas" and st=="FEASIBLE")
def inst_val(fam,i_d,arm):
    xs=[(min(w,20.0) if ok(fam,st) else 20.0) for (a,s),(st,w,ob) in i_d.items() if a==arm]
    return math.exp(sum(math.log(max(x,0.05)) for x in xs)/len(xs))
def nopt(fam,fi,arm): return sum(1 for i_d in fi.values() for (a,s),(st,w,ob) in i_d.items() if a==arm and ok(fam,st))
def wil(diffs):
    diffs=[x for x in diffs if x!=0]; n=len(diffs)
    if n==0: return 1.0
    o=sorted(range(n),key=lambda i:abs(diffs[i])); r=[0]*n
    for k,i in enumerate(o): r[i]=k+1
    W=sum(r[i] for i in range(n) if diffs[i]>0); tot=n*(n+1)//2; obs=min(W,tot-W); c=0
    for m in range(1<<n):
        s=sum(r[i] for i in range(n) if m>>i&1)
        if min(s,tot-s)<=obs: c+=1
    return c/(1<<n)
gm=lambda xs:math.exp(sum(math.log(x) for x in xs)/len(xs))
bad=0
for key,fi in d.items():
    for i,i_d in fi.items():
        for s in (1,2):
            objs={ob for (a,ss),(st,w,ob) in i_d.items() if ss==str(s) and st=="OPTIMAL"}
            if len(objs)>1: bad+=1
print("objective disagreements:",bad)
print(f"{'family':10s} nOpt(ON/OFF/R20) of 20 | OFF/ON  p     | R20/OFF  p     | R20/ON  p")
for key in [("rel1","26"),("rel2","46"),("feas","150"),("late","500"),("lmax","800"),("queens","200"),("perm","45"),("perm","70")]:
    fam,n=key; fi=d[key]; ks=sorted(fi)
    v={a:[inst_val(fam,fi[i],a) for i in ks] for a in("ON","OFF","R20")}
    def cmp(a,b): 
        lr=[math.log(x/y) for x,y in zip(v[a],v[b])]; return math.exp(sum(lr)/len(lr)), wil(lr)
    c1,c2,c3=cmp("OFF","ON"),cmp("R20","OFF"),cmp("R20","ON")
    print(f"{fam+str(n):10s} {nopt(fam,fi,'ON'):2d}/{nopt(fam,fi,'OFF'):2d}/{nopt(fam,fi,'R20'):2d}            | {c1[0]:7.3f} {c1[1]:.4f} | {c2[0]:7.3f} {c2[1]:.4f} | {c3[0]:7.3f} {c3[1]:.4f}")
