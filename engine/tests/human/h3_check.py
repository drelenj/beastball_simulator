"""Check archived H3 replays and compare fresh rung N evidence with H2."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nulla"))
import certify

out = Path("audit/native/cx/h3")
certify.OLD = out.with_name("h2")
for key, data in certify.tabulate(Path(sys.argv[1]) / "nulla"):
    if key in ("changes", "certification"):
        (out / (key + ".csv")).write_bytes(certify.write(data).encode())
changes = certify.read(out, "changes")
for row in changes:
    assert "PASS -> FAIL" not in row.values(), row
assert len(certify.read(out, "paired")) == 200
for name, count in (("PL1", 12), ("TL1", 12), ("solo", 8)):
    with ZipFile(out / name / "replays.zip") as z:
        assert len(set(z.namelist())) == count
        for clip in z.namelist():
            frames = json.loads(z.read(clip))["trace"]
            for pid in frames[0]["players"]:
                assert all("gaze" in x["players"][pid] for x in frames)
                assert any(x["players"][pid]["intent"]["decisions"] for x in frames)
print(len(changes), "actions and 32 clips checked")
