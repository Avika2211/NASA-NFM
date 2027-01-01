import random,itertools,functools
def indices(s):
    while s:
        b=s&-s;yield b.bit_length()-1;s-=b
def world(seed,n):
    g=random.Random(seed)
    rows=[]
    while len(rows)<n:
        x=g.randint(-12,12)
        k=g.choice([-3,-2,2,3])
        h=[x,k,g.randrange(15),g.randint(63, 90)]
        if h not in rows:rows.append(h)
    return rows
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
def maximal(M):
    keep=[]
    for m in sorted(set(M)-{0},key=lambda x:(-x.bit_count(),x)):
        if not any(m&k==m for k in keep):keep.append(m)
    return keep
def exact(C,U):
    by=[[v for v in C if v>>i&1] for i in range(U.bit_length())]
    @functools.lru_cache(None)
    def search(s):
        if not s:return ()
        i=min(indices(s),key=lambda i:len(by[i]))
        best=None
        for v in maximal([m&s for m in by[i]]):
            full=next(m for m in by[i] if m&v==v)
            rem=s&~full
            if best and rem and len(best)==2:continue
            sub=(full,)+search(rem)
            if best is None or len(sub)<len(best):best=sub
            if len(best)==1:break
        return best
    r=search(U)
    return list(r),search.cache_info().misses
def compatible(C,s):return any(m&s==s for m in C)
