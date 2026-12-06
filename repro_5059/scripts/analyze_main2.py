import math, collections, itertools
rows=[l.rstrip("\n").split("\t") for l in open("results_main2.tsv") if l.strip() and l.strip()!="DONE"]
d=collections.defaultdict(dict)  # (fam,is)->arm->list of (status,wall)
for r in rows:
    fam,n,iss,ss,arm,res=r[:6]
    st=res.split("status: ")[1].split()[0]; w=float(res.split("walltime: ")[1].split()[0])
    d[(fam,iss)].setdefault(arm,[]).append((st,w))
def val(fam,lst):
    out=[]
    for st,w in lst:
        ok = st in("OPTIMAL","INFEASIBLE") if fam!="feas" else st in("OPTIMAL","FEASIBLE","INFEASIBLE")
        out.append(min(w,20.0) if ok else 20.0)
    return math.exp(sum(math.log(max(x,0.01)) for x in out)/len(out)), sum(1 for st,_ in lst if st in("OPTIMAL","INFEASIBLE") or (fam=="feas" and st=="FEASIBLE"))
def wilcoxon_exact(diffs):
    diffs=[x for x in diffs if x!=0]; n=len(diffs)
    if n==0: return 1.0
    ranks=sorted(range(n),key=lambda i:abs(diffs[i])); r=[0]*n
    for k,i in enumerate(ranks): r[i]=k+1
    W=sum(r[i] for i in range(n) if diffs[i]>0); tot=n*(n+1)//2; obs=min(W,tot-W)
    cnt=0
    for m in range(1<<n):
        s=sum(r[i] for i in range(n) if m>>i&1)
        if min(s,tot-s)<=obs: cnt+=1
    return cnt/(1<<n)
fams=["rel1","rel2","feas","late","lmax","queens","perm"]
print("fam   n_inst  geo(OFF/ON)  p(OFF vs ON)  nOpt ON/OFF/BOTHX   geo(BOTHX/ON) geo(BOTHX/OFF) geo(BOTHX/min(ON,OFF)) max-inst-ratio")
for fam in fams:
    keys=[k for k in d if k[0]==fam]
    on=[];off=[];bx=[];cnt=[0,0,0]
    for k in sorted(keys):
        a=d[k]
        v_on,c1=val(fam,a["ON"]);v_off,c2=val(fam,a["OFF"]);on.append(v_on);off.append(v_off);cnt[0]+=c1;cnt[1]+=c2
        if "BOTHX" in a: v,c3=val(fam,a["BOTHX"]);bx.append(v);cnt[2]+=c3
    gm=lambda xs:math.exp(sum(math.log(x) for x in xs)/len(xs))
    r_off_on=gm([o/n for o,n in zip(off,on)])
    p=wilcoxon_exact([math.log(o/n) for o,n in zip(off,on)])
    line=f"{fam:6s}{len(keys):4d}   {r_off_on:9.3f}   {p:8.4f}   {cnt}"
    if bx:
        best=[min(a,b) for a,b in zip(on,off)]
        line+=f"   {gm([b/a for b,a in zip(bx,on)]):8.3f} {gm([b/a for b,a in zip(bx,off)]):8.3f} {gm([b/m for b,m in zip(bx,best)]):8.3f} {max(b/m for b,m in zip(bx,best)):8.2f}"
    print(line)
