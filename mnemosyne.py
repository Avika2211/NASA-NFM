"""Solve a support family and independently check its minimum cardinality."""
import json, sys
from pathlib import Path
from kernel import exact, maximal
from audit import optimize

def solve(data):
    n,M=data['n'],data['masks']
    if type(n)!=int or n<1 or type(M)!=list or any(type(m)!=int or m<0 or m.bit_length()>n for m in M):
        raise ValueError('Expected n > 0 and an array of nonnegative n-bit masks')
    missing=[i for i in range(n) if not any(m>>i&1 for m in M)]
    if missing:return dict(uncovered=missing)
    cover,_=exact(maximal(M),(1<<n)-1)
    if len(cover)!=len(optimize(M,n)):
        raise RuntimeError('DP and PB optima disagree')
    labels=optimize(M,n,True)
    bad=[]
    for j in sorted(set(labels)):
        g=sum(1<<i for i,x in enumerate(labels) if x==j)
        if not any(m&g==g for m in M):bad.append(j)
    return dict(policy_indices=[M.index(m) for m in cover],
                encoder=[next(j for j,m in enumerate(cover) if m>>i&1) for i in range(n)],
                bits=(len(cover)-1).bit_length(),pair_labels=labels,
                pair_bits=max(labels).bit_length(),incompatible_groups=bad)
if __name__=='__main__':
    print(json.dumps(solve(json.loads(Path(sys.argv[1]).read_text()))))
