"""Compare a saved Linux reproduction to the paper's original records."""
from pathlib import Path
import json,sys,csv,hashlib

if not __debug__:raise RuntimeError("Run without -O")
base=Path(__file__).resolve().parent
other=Path(sys.argv[1]) if len(sys.argv)>1 else base/"rerun"
assert json.loads((other/"failures.json").read_text())==[]
hashes=json.loads((other/"matched_files.json").read_text())
for name,digest in hashes.items():
    assert hashlib.sha256((base/name).read_bytes()).hexdigest()==digest,name
    if (other/name).exists():assert (other/name).read_bytes()==(base/name).read_bytes(),name
print(len(hashes),"matching reference file digests")
def table(path,keys):
    with path.open(newline="") as f:
        return sorted(tuple(r[k] for k in keys) for r in csv.DictReader(f))
for name,keys,count in [
    ("profile.csv",["id","method","n","k"],784),
    ("verification_cost.csv",["id"],196),
    ("results/resets.csv",["index","mode","bytes","register_rc","copy_or_restore_rc","sha256"],27),
    ("results/instances.csv",["id","n","K","bits","verified","bad","search_states"],240)]:
    a=table(base/name,keys)
    assert len(a)==count and a==table(other/name,keys),name
    print("PASS",name,count,"rows excluding machine-dependent measurements")
