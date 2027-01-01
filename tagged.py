"""Enumerate all groups via downward closures and probe-specific clique extensions."""
import csv,json
from pathlib import Path
from ablate import policy_masks
def count(M):
    full=(1<<16)-1
    assert all(any(m>>i&1 for m in M.values()) for i in range(16))
    adj=[[0]*16 for _ in range(4)]
    ok=bytearray(full+1)
    for (p,a,b),m in M.items():
        ok[m]=1
        j=('none','sign','effect','large').index(p)
        for i in range(16):
            if m>>i&1:adj[j][i]|=m
    for m in range(full,0,-1):
        if ok[m]:
            s=m
            while s:
                b=s&-s;ok[m-b]=1;s-=b
    union=[a|b|c|d for a,b,c,d in zip(*adj)]
    def clique(A):
        q=bytearray(full+1);q[0]=1
        for m in range(1,full+1):
            b=m&-m
            if q[m-b] and m&A[b.bit_length()-1]==m:q[m]=1
        return q
    raw=clique(union)
    tags=list(map(any,zip(*(clique(A) for A in adj))))
    assert all(a<=b<=c for a,b,c in zip(ok,tags,raw))
    return sum(ok)-1,sum(raw)-sum(ok),sum(tags)-sum(ok),sum(raw)-sum(tags)
if __name__=='__main__':
    root=Path(__file__).parent
    with open(root/'tagged.csv','w') as f:
        w=csv.writer(f);w.writerow(['id','disabled','valid','false_plain','false_tagged','removed'])
        for d in map(json.loads,open(root/'results/certificates.jsonl')):
            if len(d['H'])!=16:continue
            for disabled in [0,1]:
                h=d['H'] if disabled else [[x,k,-1,b] for x,k,j,b in d['H']]
                M=dict(policy_masks(h,d['D'],d['lag']))
                if not all(any(m>>i&1 for m in M.values()) for i in range(16)):continue
                w.writerow([d['id'],disabled,*count(M)])
