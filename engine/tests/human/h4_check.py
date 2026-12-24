"""Check historical clips, verdict continuity and the selected build’s evidence."""
import csv
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nulla"))
import certify

out = Path("audit/native/cx/h4")
review = Path(sys.argv[2]) if len(sys.argv) > 2 else None
certify.OLD = out.with_name("h3")
for key, data in certify.tabulate(Path(sys.argv[1]) / "nulla"):
    if key in ("changes", "certification"):
        if review is None:
            (out / (key + ".csv")).write_bytes(certify.write(data).encode())
        elif key == "certification":
            with (out / "certification.csv").open() as f:
                historical = list(csv.reader(f))
            with ((Path(sys.argv[3]) if len(sys.argv)>3 else review) / "certification.csv").open() as f:
                expected = list(csv.reader(f))
            actual = list(csv.reader(certify.write(data).splitlines()))
            for h4, h5, row in zip(historical, expected, actual, strict=True):
                assert row[:7] == h4[:7], (h4, row)
                assert row == h5, (h5, row)
changes = certify.read(out, "changes")
for row in changes:
    assert "PASS -> FAIL" not in row.values(), row
archives = [(out, "PL1", 8), (out, "TL1", 16), (out, "solo", 8)]
if review:
    archives.extend([(review, "PL1", 8), (review, "TL1", 12), (review, "T2", 8)])
    archives.extend([(review, "repaired-PL1", 8), (review, "repaired-TL1", 12),
                     (review, "repaired-T2", 8)])
for root, name, count in archives:
    with ZipFile(root / (name + ".zip")) as z:
        assert len(set(z.namelist())) == count
        for clip in z.namelist():
            frames = json.loads(z.read(clip))["trace"]
            for pid in frames[0]["players"]:
                assert all("gaze" in x["players"][pid] for x in frames)
                assert any(x["players"][pid]["intent"]["decisions"] for x in frames)
print(len(changes), "actions and", sum(n for _, _, n in archives), "clips checked")
