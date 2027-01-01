"""Exact audit of the pairwise relaxation and a generic policy-support tool."""
from pathlib import Path
import itertools, math, z3, json, csv, sys
def optimize(masks,n,pair=False):
    """Return minimum partition and labels. A verifier may replay the lower bound."""
    support=[sum(1<<j for j,m in enumerate(masks) if m>>i&1) for i in range(n)]
    if 0 in support:return None
    if not pair:
        keep=[m for m in set(masks) if m and not any(m!=x and m|x==x for x in masks)]
        v=z3.Bools(' '.join('p%d'%i for i in range(len(keep))))
        base=[z3.Or([x for x,m in zip(v,keep) if m>>i&1]) for i in range(n)]
        for k in range(1,n+1):
            solver=z3.SolverFor('QF_FD');solver.add(*base,z3.PbLe([(x,1) for x in v],k))
            r=solver.check()
            if r==z3.unknown:raise RuntimeError(solver.reason_unknown())
            if r==z3.sat:
                model=solver.model()
                return [masks.index(m) for x,m in zip(v,keep) if z3.is_true(model[x])]
    adj=[{j for j,t in enumerate(support) if not t&s} for s in support]
    clique=[];left=set(range(n))
    while left:
        i=max(sorted(left),key=lambda i:len(adj[i]&left))
        clique.append(i);left&=adj[i]
    for k in range(len(clique),n+1):
        s=z3.SolverFor('QF_FD')
        v=[[z3.Bool('x%d_%d'%(i,a)) for a in range(k)] for i in range(n)]
        for a,i in enumerate(clique):s.add(v[i][a])
        # At least one label suffices. Adjacent histories cannot share any.
        for i in range(n):
            s.add(z3.Or(v[i]))
            for j in adj[i]:
                if i<j:
                    for a in range(k):s.add(z3.Or(~v[i][a],~v[j][a]))
        r=s.check()
        if r==z3.unknown:raise RuntimeError(s.reason_unknown())
        if r==z3.sat:
            model=s.model()
            return [next(a for a,x in enumerate(row) if z3.is_true(model[x])) for row in v]
def run():
    root=Path(__file__).resolve().parent
    if len(sys.argv)>1:
        d=json.loads(Path(sys.argv[1]).read_text());n=d['n'];M=d['masks']
        assert n>0 and all(0<=x<2**n for x in M)
        ans=optimize(M,n)
        if ans is None:
            print(json.dumps(dict(uncovered=[i for i in range(n) if not any(m>>i&1 for m in M)])))
            return
        codes=[next(j for j,a in enumerate(ans) if M[a]>>i&1) for i in range(n)]
        labels=optimize(M,n,True)
        groups=[sum(1<<i for i,l in enumerate(labels) if l==k) for k in range(max(labels)+1)]
        incompatible=[k for k,g in enumerate(groups) if not any(g&m==g for m in M)]
        print(json.dumps(dict(policy_indices=ans,encoder=codes,bits=(len(ans)-1).bit_length(),
                             pair_labels=labels,pair_bits=max(labels).bit_length(),incompatible_groups=incompatible)))
        return
    with (root/'pair_audit.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['id','n','D','lag','K','pair','bits','pair_bits','labels'])
        for line in (root/'results/certificates.jsonl').open():
            d=json.loads(line)
            if d['bad']:continue
            n=len(d['H']);M=d['masks'];K=len(d['policies'])
            v=optimize(sorted(set(M)),n,True);p=max(v)+1
            assert p<=K
            assert all(v[i]!=v[j] or any(m>>i&1 and m>>j&1 for m in M) for i,j in itertools.combinations(range(n),2))
            w.writerow([d['id'],n,d['D'],d['lag'],K,p,(K-1).bit_length(),(p-1).bit_length(),json.dumps(v)])
            f.flush()
if __name__=='__main__':run()
