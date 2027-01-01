"""Enumerate every maximal pair-compatible group for 16-history cases."""
import csv,json,itertools
from pathlib import Path
def policy_masks(H,D,L):
    for sensor,wait in [('none',0),('sign',1),('effect',L),('large',2)]:
        valid=[[0]*15 for _ in range(2)]
        for i,(x,k,ban,lim) in enumerate(H):
            for j in range(15):
                a=2*j-14;end=wait+max(1,(abs(a)+4)//5)
                yes=[True,True]
                for t in range(L+1): # 0 = dropped, t>0 = completes at tick t
                    at=x+k*int(0<t<=wait)
                    z=int({'none':0,'sign':at>=0,'effect':t!=0,'large':abs(at)>=6}[sensor])
                    q=max(0,end-t+1) if t else 0
                    load=(end-q)*abs(x)+q*abs(x+k)
                    last=x+(k if t else 0)-a
                    if (end>D or j==ban or load>lim or abs(last)>3 or
                        (t>end and abs(x-a)>3)):yes[z]=False
                for b in range(2):
                    if yes[b]:valid[b][j]|=1<<i
        for u,v in itertools.product(range(15),repeat=2):
            if sensor!='none' or u==v:yield (sensor,u,v),valid[0][u]&valid[1][v]
def groups(masks,n):
    adj=[set() for _ in range(n)]
    for m in masks:
        S={i for i in range(n) if m>>i&1}
        for i in S:adj[i]|=S-{i}
    def expand(R,P,X):
        if not P and not X:yield R;return
        u=max(P|X,key=lambda i:len(P&adj[i]))
        for i in sorted(P-adj[u]):
            yield from expand(R|(1<<i),P&adj[i],X&adj[i])
            P.remove(i);X.add(i)
    yield from expand(0,set(range(n)),set())
def test(row,blocked,sensor):
    H,D,L=row['H'],row['D'],row['lag']
    if not blocked:H=[[x,k,-1,l] for x,k,j,l in H]
    M=dict(policy_masks(H,D,L))
    if blocked:assert list(M.values())==row['masks']
    A={s for (p,u,v),s in M.items() if p==sensor or sensor=='all'}
    feasible=all(any(s>>i&1 for s in A) for i in range(16))
    fail=None;example=None
    if feasible:
        fail=False
        for c in groups(A,16):
            if any(s&c==c for s in A):continue
            fail=True
            for i in range(16):
                r=c&~(1<<i)
                if not any(s&r==r for s in A):c=r
            example=[i for i in range(16) if c>>i&1]
            break
    return [row['id'],blocked,sensor,feasible,fail,example]
if __name__=='__main__':
    root=Path(__file__).parent
    with (root/'ablation.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['id','disabled','probe','feasible','failure','example'])
        for row in map(json.loads,(root/'results/certificates.jsonl').open()):
            if len(row['H'])==16:
                for b,p in itertools.product([True,False],['all','none','effect','sign','large']):
                    w.writerow(test(row,b,p))
