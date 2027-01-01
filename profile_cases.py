"""Linux cold-process comparison. Run from the artifact root."""
import sys,time
if len(sys.argv)>1:
    import json,resource
    from kernel import world,policy_masks,maximal,exact,indices
    method,seed,n,D,L=sys.argv[1:];seed,n,D,L=map(int,(seed,n,D,L))
    if method=='PB':import z3
    t=time.perf_counter()
    H=world(seed,n);raw=dict(policy_masks(H,D,L));C=maximal(raw.values());U=(1<<n)-1
    assert all(any(m>>i&1 for m in C) for i in range(n))
    t1=time.perf_counter()
    if method=='DP':cover,_=exact(C,U)
    elif method=='GC':
        cover=[];remain=U
        while remain:
            m=max(C,key=lambda s:(s&remain).bit_count())
            cover.append(m);remain&=~m
    elif method=='FF':
        bins=[]
        for i in range(n):
            for j,b in enumerate(bins):
                if any(m&(b|1<<i)==b|1<<i for m in C):
                    bins[j]|=1<<i;break
            else:bins.append(1<<i)
        cover=[next(m for m in C if m&b==b) for b in bins]
    else:
        v=z3.Bools(' '.join('c%d'%i for i in range(len(C))))
        s=z3.SolverFor('QF_FD')
        for i in range(n):s.add(z3.Or([x for x,m in zip(v,C) if m>>i&1]))
        for k in range(1,n+1):
            s.push();s.add(z3.PbLe([(x,1) for x in v],k));state=s.check()
            if state==z3.sat:
                model=s.model();cover=[m for x,m in zip(v,C) if z3.is_true(model[x])];break
            assert state==z3.unsat;s.pop()
    enc=[next(j for j,c in enumerate(cover) if c>>i&1) for i in range(n)]
    table={m:k for k,m in raw.items()}
    policies=[table[c] for c in cover]
    t2=time.perf_counter()
    peak=int(next(x for x in open('/proc/self/status') if x.startswith('VmHWM:')).split()[1])/1024
    print(json.dumps([len(cover),peak,(t1-t)*1000,(t2-t1)*1000]))
else:
    import json,subprocess,csv,random,platform
    jobs=[]
    for line in open('results/certificates.jsonl'):
        d=json.loads(line)
        if d['bad']:continue
        for m in ['DP','PB','FF']:jobs.append((d['id'],len(d['policies']),m))
    extra=[(i,k,'GC') for i,k,m in jobs if m=='DP']
    random.Random(97).shuffle(jobs)
    random.Random(97).shuffle(extra);jobs.extend(extra)
    with open('profile.csv','w') as f:
        w=csv.writer(f);w.writerow(['id','method','n','k','peak_MiB','prepare_ms','solve_ms','wall_ms'])
        for id,k,m in jobs:
            _,seed,n,D,L=id.split('-')
            t=time.perf_counter()
            v=subprocess.check_output([sys.executable,__file__,m,seed,n,D,L])
            duration=(time.perf_counter()-t)*1000
            count,*stats=json.loads(v)
            assert (m in ('GC','FF') and count>=k) or count==k
            w.writerow([id,m,n,count,*stats,duration]);f.flush()
    json.dump(dict(python=platform.python_version(),system=platform.system(),cpu=next((x.strip() for x in open('/proc/cpuinfo') if x.startswith('model name')),'unknown')),open('host.json','w'))
