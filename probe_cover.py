"""Minimum group count when the chosen probe must work for every pair."""
import json,csv,itertools
from kernel import maximal,exact,policy_masks
from ablate import groups
def partition(masks,n):
    U=(1<<n)-1
    C=maximal(masks)
    if any(not any(s>>i&1 for s in C) for i in range(n)):return None
    return exact(C,U)[0]
def cliques(M,n):
    legal=0
    for m in M:legal|=m
    return [s for s in groups(M,n) if s&legal==s]
def evaluate(d,disabled):
    n=len(d['H'])
    h=d['H'] if disabled else [[x,k,-1,b] for x,k,j,b in d['H']]
    M=dict(policy_masks(h,d['D'],d['lag']))
    ref=partition(M.values(),n)
    if not ref:return
    plain=partition(cliques(set(M.values()),n),n)
    tagged=[]
    for probe in ('none','sign','effect','large'):
        tagged.extend(cliques({m for (p,j,r),m in M.items() if p==probe},n))
    approx=partition(tagged,n)
    a,b,c=map(len,(plain,approx,ref))
    assert a<=b<=c and (disabled or b==c)
    if disabled:assert len(ref)==len(d['policies'])
    return [d['id'],disabled,a,b,c,*[(i-1).bit_length() for i in (a,b,c)]]
if __name__=='__main__':
    with open('probe_cover.csv','w') as f:
        w=csv.writer(f);w.writerow(['id','disabled','plain','tagged','exact','plain_bits','tagged_bits','exact_bits'])
        for d in map(json.loads,open('results/certificates.jsonl')):
            if len(d['H'])!=16:continue
            for flag in [0,1]:
                row=evaluate(d,flag)
                if row:w.writerow(row)
