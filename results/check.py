"""Standalone checker. Run python check.py in extracted results with z3-solver installed."""
import json,sys,hashlib,itertools,math
from pathlib import Path
import z3
def verify(rec):
    # Independent time-stepped dynamics. Rebuild every candidate from raw histories.
    H,D,L=rec['H'],rec['D'],rec['lag']
    n=len(H);U=(1<<n)-1
    masks={}
    for test,delay in [('none',0),('sign',1),('effect',L),('large',2)]:
        ok=[[0]*15 for _ in range(2)]
        for i,(x,k,blocked,limit) in enumerate(H):
            branches=[[],[]]
            for when in range(L+1):
                pos=x;heat=0
                for t in range(1,delay+1):
                    if t==when:pos+=k
                    heat+=abs(pos)
                bit=int({'none':False,'effect':when>0,'sign':pos>=0,'large':abs(pos)>=6}[test])
                branches[bit].append((when,pos,heat))
            for b,worlds in enumerate(branches):
                for j in range(15):
                    a=2*j-14
                    dur=max(1,math.ceil(abs(a)/5))
                    for when,pos,heat in worlds:
                        if j==blocked or delay+dur>D:break
                        for t in range(delay+1,delay+dur+1):
                            if t==when:pos+=k
                            heat+=abs(pos)
                        pos-=a
                        if abs(pos)>3 or heat>limit:break
                        if when>delay+dur and abs(pos+k)>3:break
                    else:ok[b][j]|=1<<i
        for j,r in itertools.product(range(15),repeat=2):
            if test=='none' and j!=r:continue
            masks[(test,j,r)]=ok[0][j]&ok[1][r]
    assert list(masks.values())==rec['masks']
    covers=sorted(set(masks.values())-{0})
    covers=[x for x in covers if not any(x!=y and x|y==y for y in covers)]
    def compatible(s):return any(s&c==s for c in covers)
    for c in rec['conflicts']:
        assert c and not compatible(c)
        assert all(compatible(c^(1<<i)) for i in range(n) if c>>i&1)
    if rec['bad']:
        assert rec['bad']==[i for i in range(n) if not compatible(1<<i)]
        return 'infeasible'
    chosen=[masks[tuple(p)] for p in rec['policies']]
    assert all(0<=v<len(chosen) and (chosen[v]>>i)&1 for i,v in enumerate(rec['codes']))
    assert len(rec['codes'])==n
    # Any smaller policy book must select at most k-1 distinct support masks.
    # Drop strictly dominated supports by all-pairs comparison. Identical supports can always share one entry.
    v=z3.Bools(' '.join('s%d'%j for j in range(len(covers))))
    s=z3.SolverFor('QF_FD');s.set(timeout=30000)
    for i in range(n):s.add(z3.Or([b for b,c in zip(v,covers) if c>>i&1]))
    s.add(z3.PbLe([(b,1) for b in v],len(chosen)-1))
    result=s.check()
    if result!=z3.unsat:raise RuntimeError(str(result)+' lower bound '+rec['id'])
    return 'optimal'
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    if not __debug__:raise RuntimeError('Run without -O')
    for name,h in json.loads((root/'checksums.json').read_text()).items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
    for i,line in enumerate((root/'certificates.jsonl').open(),1):verify(json.loads(line))
    print(i,'certificates independently checked')
