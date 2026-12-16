"""Check every numeric row of the SI transcription against the single rule source."""

from pathlib import Path
import re

root = Path(__file__).resolve().parents[2]
book = (
    (root / "BEASTBALL_RULEBOOK.md")
    .read_text(encoding="utf-8")
    .split("## 13.")[1]
    .split("## 14.")[0]
)
source = [line.split("|")[2] for line in book.splitlines() if line.startswith("|")][2:]
rows = [
    line
    for line in (root / "engine/rules/section13.txt").read_text().splitlines()
    if line and not line.startswith("#")
]
names = set()
for row, text in zip(rows, source, strict=True):
    keys, values = row.split("=")
    for k in keys.split():
        assert k not in names, k
        names.add(k)
    text = text.replace("fourth", "4").replace("second", "2").replace("fifth", "5")
    numbers = list(map(float, re.findall(r"[0-9]+(?:\.[0-9]+)?", text)))
    if "surface_players" in keys:
        numbers.insert(2, numbers[0] - numbers[1])
    if "snap40_receiver" in keys:
        del numbers[1]  # same 40 m restart as preceding row
    if "deep_band" in keys:
        edge, p, again, deep, q, same, r = numbers
        assert edge == again and deep == same
        numbers = [edge, deep, p, q, r]
    assert list(map(float, values.split())) == numbers and len(keys.split()) == len(
        numbers
    ), (row, text, numbers)
print(len(rows), "rulebook rows,", len(names), "numeric entries")
