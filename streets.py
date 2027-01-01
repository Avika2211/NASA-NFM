"""Moving AI city maps. Original grid inputs, adapted one-step reset objective."""
from pathlib import Path
from zipfile import ZipFile
from collections import deque
from itertools import product
from kernel import exact,maximal
from audit import optimize
import csv,sys,hashlib,json,subprocess
cache=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'.cache'/'mnemo_street'
cache.mkdir(parents=True,exist_ok=True)
def fetch(name,sha):
    file=cache/('street-'+name+'.zip')
    if not file.exists():subprocess.run(['curl','-fLsS','--retry','3','https://movingai.com/benchmarks/street/'+file.name,'-o',str(file)],check=True)
    if hashlib.sha256(file.read_bytes()).hexdigest()!=sha:raise ValueError(file)
    return ZipFile(file)
maps=fetch('map','588442dee46ae99c4194831baafca2b121fe0b037de7a4c57f142e4fa55e1da8')
scen=fetch('scen','fed6a54c370a4041e07ec94f02aca9416d5149037151418f2908ebae28b4b6d2')
moves=[(1,0),(0,1),(-1,0),(0,-1)]
def nxt(p,a):
    x,y=p;dx,dy=moves[a];return x+dx,y+dy
def instance(name):
    grid=maps.read(name).decode().splitlines()[4:]
    assert len(grid)==256
    free={(x,y) for y,line in enumerate(grid) for x,c in enumerate(line) if c in '.GS'}
    cases=[list(map(int,line.split()[4:8])) for line in scen.read(name+'.scen').decode().splitlines()[1:] if line.strip()]
    goal=tuple(cases[-1][2:])
    assert goal in free
    dist={goal:0};Q=deque([goal])
    while Q:
        p=Q.popleft()
        for a in range(4):
            q=nxt(p,a)
            if q in free and q not in dist:dist[q]=dist[p]+1;Q.append(q)
    starts=[]
    for x,y,_,_ in cases:
        p=(x,y);q=nxt(p,0)
        if p in dist and q in dist and p!=goal and q!=goal and p not in starts:starts.append(p)
        if len(starts)==32:break
    assert len(starts)==32
    policies={}
    for probe in range(5):
        for a,b in product(range(4),repeat=2):
            mask=0
            for i,p in enumerate(starts):
                for delivered in (0,1):
                    q=nxt(p,0) if delivered else p
                    z=delivered if probe==4 else int(nxt(q,probe) not in free)
                    if dist.get(nxt(q,(a,b)[z]),-1)!=dist[q]-1:break
                else:mask|=1<<i
            policies[(probe,a,b)]=mask
    M=list(policies.values());C=maximal(M)
    P,_=exact(C,2**32-1)
    independent=optimize(M,32);labels=optimize(M,32,True)
    assert len(independent)==len(P)
    for i,j in product(range(32),repeat=2):
        assert labels[i]!=labels[j] or any(m>>i&1 and m>>j&1 for m in M)
    return dict(name=name,n=32,goal=goal,starts=starts,masks=M,selected=independent,labels=labels,K=len(P),pair=1+max(labels),bits=(len(P)-1).bit_length(),pair_bits=max(labels).bit_length())
with open('streets.jsonl','w') as f:
    for name in sorted(n for n in maps.namelist() if n.endswith('_256.map')):
        d=instance(name);f.write(json.dumps(d)+'\n');f.flush()
