"""Recalculate the numerical claims and check the three-history example."""
from pathlib import Path
import itertools,json,pandas as pd
from ablate import policy_masks
root=Path(__file__).parent
r=root/'results'
I=pd.read_csv(r/'instances.csv').set_index('id')
P=pd.read_csv(root/'pair_audit.csv').set_index('id')
assert P.index.is_unique and set(P.index)==set(I[I.bad==0].index)
assert (I.loc[P.index,'K']==P.K).all()
assert (I.loc[P[P.n==16].index,'pair_exact_K']==P[P.n==16].pair).all()
unique={};sample=None
for d in map(json.loads,(r/'certificates.jsonl').open()):
    if d['bad']:continue
    if d['id']=='wheel-0-16-2-1':sample=d
    M=d['masks'];unique[tuple(M)]=d['id']
    row=P.loc[d['id']];labels=json.loads(row.labels)
    assert len(labels)==row.n and len(set(labels))==row.pair
    S=[sum(1<<j for j,m in enumerate(M) if m>>i&1) for i in range(len(labels))]
    assert all(S[i]&S[j] for i,j in itertools.combinations(range(len(S)),2) if labels[i]==labels[j])
P['c']=P.K>P.pair;P['b']=P.bits>P.pair_bits
print('Full grid',len(P),P.c.sum(),P.b.sum())
U=P.loc[list(unique.values())]
print('Unique mask vectors',len(U),U.c.sum(),U.b.sum())
for k in ['n','D']:
    print(P.groupby(k).agg({'K':['size','mean'],'pair':'mean','bits':'mean','c':'sum','b':'sum'}))
B=pd.read_csv(root/'ablation.csv')
print(B.groupby(['disabled','probe']).agg({'feasible':'sum','failure':'sum'}))
print(pd.read_csv(r/'scale.csv').round(3))
print(pd.read_csv(r/'conflicts.csv').groupby('order').id.nunique())
print((r/'summary.json').read_text())
H=[[x,k,-1,l] for x,k,j,l in sample['H']]
M=list(policy_masks(H,2,1))
for i,j in [(0,1),(0,15),(1,15)]:
    print(i,j,sorted(set(p for (p,u,v),s in M if s>>i&1 and s>>j&1)))
assert not any(s&32771==32771 for _,s in M)
assert all(any((p,u,v)==policy and s&mask==mask for (p,u,v),s in M) for policy,mask in [(('effect',8,9),3),(('sign',5,7),32769),(('sign',5,9),32770)])
print('Table 1 verified')
assert (len(I),len(P),P.c.sum(),P.b.sum())==(240,196,128,81)
T=pd.read_csv(root/'tagged.csv')
A=pd.read_csv(root/'probe_cover.csv')
for flag in [0,1]:
    t=T[T.disabled==flag]; a=A[A.disabled==flag]
    assert len(t)==len(a)==52 and set(t.id)==set(a.id)
    totals=t[['valid','false_plain','false_tagged']].sum().tolist()
    gaps=[int((a[x+s]<a['exact'+s]).sum()) for x in ['plain','tagged'] for s in ['','_bits']]
    print('Disabled',flag,'group totals',totals,'code/bit gaps by test',gaps)
    assert totals==[[77737,525325,0],[56697,418616,1770]][flag]
    assert gaps==[[27,23,0,0],[30,16,13,1]][flag]
for method,g in pd.read_csv(root/'profile.csv').groupby('method'):
    assert set(g.id)==set(P.index) and len(g)==196
    extra=sum((int(k)-1).bit_length()>P.loc[i,'bits'] for i,k in zip(g.id,g.k))
    assert extra==dict(DP=0,PB=0,GC=30,FF=43)[method]
    print(method,extra,'extra widths',g[['prepare_ms','solve_ms','wall_ms','peak_MiB']].median().round(3).to_dict())
V=pd.read_csv(root/'verification_cost.csv')
assert set(V.id)==set(P.index) and len(V)==196
print('Verification',V.median(numeric_only=True).round(3).to_dict())
from collections import Counter
counts=Counter(); failures=0
for d in map(json.loads,(root/'streets.jsonl').open()):
    M=d['masks']; labels=d['labels']
    assert d['K']==len(d['selected'])==d['pair']==len(set(labels))
    assert all(any(M[j]>>i&1 for j in d['selected']) for i in range(32))
    groups=[sum(1<<i for i,x in enumerate(labels) if x==j) for j in set(labels)]
    failures+=any(not any(g&m==g for m in M) for g in groups)
    counts[d['K']]+=1
assert counts=={1:2,2:24,3:4}
print('Map counts',counts,'invalid tied assignments (solver dependent)',failures)
