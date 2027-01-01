import subprocess,sys,json,time,csv
if len(sys.argv)>1:
    from results.check import verify
    d=json.loads(sys.stdin.readline())
    t=time.perf_counter()
    assert verify(d)=='optimal'
    ms=(time.perf_counter()-t)*1000
    print(ms,int(next(x for x in open('/proc/self/status') if x.startswith('VmHWM:')).split()[1])/1024)
else:
    with open('verification_cost.csv','w') as out:
        w=csv.writer(out);w.writerow(['id','check_ms','peak_MiB','wall_ms'])
        for line in open('results/certificates.jsonl'):
            d=json.loads(line)
            if d['bad']:continue
            t=time.perf_counter()
            ans=subprocess.check_output([sys.executable,'-B',__file__,'child'],input=line,text=True)
            w.writerow([d['id'],*ans.split(),(time.perf_counter()-t)*1000]);out.flush()
