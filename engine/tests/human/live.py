"""CX-H2 live samples, in the viewer's frame format."""
from zipfile import ZipFile, ZIP_DEFLATED
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "decision"))
from export_play import encode

root = Path("audit/native/cx/h2")
for label in ["PL1", "TL1"]:
    out = root / label
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        d = Path(folder)
        subprocess.run([sys.argv[1], "engine/rules/section13.txt", "engine/rules/epv-v1.txt",
                        d, "ladder", label], check=True,
                       env=dict(os.environ, CX_FAST_ONLY="1", CX_GRID="audit/native/cx/human/grid.csv",
                                CX_REPLAY=folder,CX_EVEN_ONLY="1"))
        for name in ("cases","plays","drill","live_arms","predictions","thrown"):
            (out/(name+".csv")).write_bytes((d/(name+".csv")).read_bytes())
        with (out/"plays.csv").open() as f:
            plays=list(csv.DictReader(f))
        with (out/"drill.csv").open() as f:
            drills={r["seed"]:r for r in csv.DictReader(f)}
        def rank(r):
            return int(0 if label=="PL1" else drills[r["seed"]]["committed"])
        with ZipFile(out/"replays.zip","w",ZIP_DEFLATED) as archive:
            for row in sorted(plays,key=rank,reverse=True)[:12]:
                seed=row["seed"]
                clip=encode(d,seed,0,2,label)
                clip["source"]["config"]="CX-H2 "+label
                archive.writestr(seed+".json",json.dumps(clip,separators=(",",":"),allow_nan=False)+"\n")
