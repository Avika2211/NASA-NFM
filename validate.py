"""Check the archived evidence or a fresh output directory, without network access."""
import csv, hashlib, json, sys, subprocess
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O")
home = Path(__file__).resolve().parent
base = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else home
r = base / "results"
def rows(file):
    with file.open(newline="") as stream:
        return list(csv.DictReader(stream))
def sha(b):
    return hashlib.sha256(b).hexdigest()

if (base/"SHA256SUMS").exists():
    for line in (base/"SHA256SUMS").read_text().splitlines():
        digest, path = line.split("  ",1)
        assert sha((base/path).read_bytes())==digest,path
    print("Release manifest passed",flush=True)

for script in ["test_tool.py","results/check.py","report.py"]:
    subprocess.run([sys.executable,"-B",str(base/script)],cwd=base,check=True)

summary=json.loads((r/"summary.json").read_text())
assert summary["native_cfs"]=="passed"
records={item["id"]:item for item in map(json.loads,(r/"certificates.jsonl").read_text().splitlines())}
assert len(records)==240
valid={i for i,d in records.items() if not d["bad"]}
assert len(valid)==196
cases=rows(base/"profile.csv")
assert len(cases)==784 and {(d["method"],d["id"]) for d in cases}=={(m,i) for m in ("PB","DP","GC","FF") for i in valid}
for d in cases:
    k=len(records[d["id"]]["policies"])
    assert int(d["k"])>=k
    if d["method"] in ("DP","PB"):assert int(d["k"])==k
    assert all(float(d[a])>0 for a in ("peak_MiB","wall_ms","prepare_ms","solve_ms"))
orders=rows(r/"orders.csv")
assert len(orders)==6272 and {(d["id"],int(d["order"])) for d in orders}=={(i,j) for i in valid for j in range(32)}
assert sum(int(d["unsafe_pair_groups"])>0 for d in orders)==summary["pair_unsafe_orders"]
print("784 measured solver runs and 6272 ordering trials passed")
meta=json.loads((r/"checkpoint.json").read_text())
rec=records[meta["case"]]
bits=(len(rec["policies"])-1).bit_length()
assert bits==meta["bits"]==3
checkpoint=(r/"checkpoint.bin").read_bytes()
with (r/"cds_trace.csv").open() as stream:
    traces=list(csv.reader(stream))
resets=rows(r/"resets.csv")
assert len(resets)==len(traces)==27
for j,mode in enumerate(["PO","PR","PR"]):
    log=(r/f"boot{j}_{mode}.log").read_text(errors="replace")
    assert "entering OPERATIONAL state" in log
    assert ("Starting the cFE with a PROCESSOR reset." if j else "Starting the cFE with a POWER ON reset.") in log
    offset=0
    for k,size in enumerate([1,2,4,8,16,32,64,128,1024]):
        d=resets[9*j+k]
        n,reg,rc,value=traces[9*j+k]
        data=bytes.fromhex(value)
        assert len(data)==int(n)==size==int(d["bytes"])
        assert int(reg)==int(d["register_rc"])==(1140850701 if j else 0)
        assert int(rc)==int(d["copy_or_restore_rc"])==0
        assert d["mode"]==mode and int(d["index"])==j
        assert data==checkpoint[offset:offset+size] and sha(data)==d["sha256"]
        offset+=size
        if size==1:assert data[0]==rec["codes"][0]
        if size==64:
            packed=int.from_bytes(data,"little")
            assert [(packed>>(bits*i))% (1<<bits) for i in range(128)]==rec["codes"]
    assert offset==len(checkpoint)
writes=rows(r/"psp_writes.csv")[-36:]
storage=rows(r/"storage.csv")
assert len(storage)==9 and len(writes)==36
for i,d in enumerate(storage):
    block=writes[4*i:4*i+4]
    assert int(block[-1]["bytes"])==int(d["payload"])
    assert int(block[-1]["offset"])==int(d["offset"])
    assert sum(int(x["bytes"]) for x in block)==int(d["registration_and_copy_write_bytes"])
print("PASS | 27 payload checks, two processor resets, 128 decoded labels per boot, nine write measurements")
