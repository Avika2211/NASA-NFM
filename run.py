"""Run the exact notebook cell on Linux and leave results in a new directory."""
from pathlib import Path
import json, os
if not __debug__:
    raise RuntimeError("Run without -O")
path=Path(__file__).resolve().with_name("MNEMOSYNE.ipynb")
cells=json.loads(path.read_text())["cells"]
assert len(cells)==1 and cells[0]["cell_type"]=="code"
os.environ.setdefault("MPLBACKEND","Agg")
exec(compile("".join(cells[0]["source"]),str(path),"exec"),{"__name__":"__main__"})
