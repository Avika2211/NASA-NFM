from mnemosyne import solve
from itertools import combinations
from functools import reduce
from operator import or_
for subset in range(128):
    M=[i+1 for i in range(7) if subset>>i&1]
    d=solve(dict(n=3,masks=M))
    missing=[i for i in range(3) if not any(m>>i&1 for m in M)]
    if missing:assert d==dict(uncovered=missing)
    else:
        k=next(k for k in range(1,4) if any(reduce(or_,v)==7 for v in combinations(M,k)))
        assert k==len(d['policy_indices'])
        assert all(M[d['policy_indices'][j]]>>i&1 for i,j in enumerate(d['encoder']))
        assert d['pair_bits']<=d['bits']==(k-1).bit_length()
print('128 support families passed')
