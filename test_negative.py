"""Check input validation and reject deliberately damaged records in memory."""
import json
from pathlib import Path
from mnemosyne import solve
from results.check import verify

if not __debug__:
    raise RuntimeError("Run without -O")
for sample in (dict(n=0,masks=[]),dict(n=2,masks=[-1]),dict(n=3,masks=[8]),dict(n=True,masks=[1]),dict(n=2,masks=[1.0])):
    try:
        solve(sample)
    except ValueError:
        continue
    raise AssertionError(sample)
assert solve(dict(n=3,masks=[3]))=={"uncovered":[2]}
assert solve(dict(n=3,masks=[0,7,7]))["bits"]==0
p=Path(__file__).resolve().parent/"results"/"certificates.jsonl"
with p.open() as f:
    samples=[json.loads(line) for line in f]
good=next(x for x in samples if not x["bad"] and len(x["H"])==16)
bad=next(x for x in samples if x["bad"] and len(x["H"])==16)
assert verify(good)=="optimal" and verify(bad)=="infeasible"
for field in ("codes","masks","policies","bad"):
    d=json.loads(json.dumps(bad if field=="bad" else good))
    if field=="codes":d[field][0]=len(d["policies"])
    if field=="masks":d[field][0]^=1
    if field=="policies":d[field].append(d[field][0])
    if field=="bad":d[field]=[10000]
    try:
        verify(d)
    except (AssertionError,RuntimeError):
        continue
    raise AssertionError("Damaged record accepted: "+field)
print("PASS | five malformed inputs, two boundary cases and four corrupted certificates")
