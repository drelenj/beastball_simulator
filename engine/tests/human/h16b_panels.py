"""Render the .7 slice from the archived prescribed actions using the standard library."""
import csv
import gzip
from collections import defaultdict
from pathlib import Path

directory = Path("audit/native/cx/h16b")
panels = defaultdict(lambda: defaultdict(list))
for source in ("maps", "pickup"):
    with gzip.open(directory / (source + ".csv.gz"), "rt") as stream:
        for sample in csv.DictReader(stream):
            if sample["rating"] not in ("Catching", "ThrowPower") or float(sample["value"]) != .7:
                continue
            task, move, form = (sample[k] for k in ("map", "motion", "form"))
            speed, side, height = (float(sample[k]) for k in ("speed", "side", "z_or_gait"))
            if task == "catch":
                row = f"{move}   /   {height:.2f} m   /   {form}"
                col = speed, round(side, 5)
            elif task == "bounce":
                row = f"{form}   /   leg {sample['leg']}   /   {sample['phase']}"
                col = speed, move
            elif task == "pickup":
                if source == "pickup":
                    form = "scheduled stoop"
                gait = {-1: "static", 0: "walk", 1: "run", 2: "full"}[height]
                row = f"{form}   /   {gait}"
                col = speed, move
            else:
                row = f"{move}   /   " + ("in stride" if side else "fixed")
                col = speed, ""
            panels[task][row, col].append(sample)

doc = []
def label(x, y, text, size=15, ink="#183948", align="start"):
    doc.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{ink}" text-anchor="{align}">{text}</text>')

def block(x, y, w, h, color):
    doc.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="3"/>')

label(38, 49, "Prescribed actions  /  ratings 0.7", 30)
label(38, 82, "Left half   •   Exact result      ✓ secured or on target     × failed     – no solution", 17)
label(38, 109, "Right half   •   Number successful in eight normal trials. Blank cells are outside the grid.", 17)
y = 159
for task, title in (
    ("catch", "Catch     /     incoming speed in m/s, then lateral offset in m"),
    ("pickup", "Ground ball     /     initial roll in m/s, then direction"),
    ("bounce", "Bounce     /     launch speed in m/s, then receiver condition"),
    ("throw", "Full overhand     /     downfield distance in m, one ball radius reporting bin"),
):
    grid = panels[task]
    rows = list(dict.fromkeys(r for r, c in grid))
    columns = sorted(set(c for r, c in grid))
    width = 1220 // len(columns)
    label(38, y, title, 21)
    y += 29
    for j, (speed, direction) in enumerate(columns):
        x = 308 + j * width + width // 2
        label(x, y, f"{speed:g}", 15, align="middle")
        text = f"{direction:.2f}" if task == "catch" else direction
        if speed == 0:
            text = "rest"
        label(x, y + 18, text, 13, align="middle")
    y += 26
    for index, row in enumerate(rows):
        if index % 2 == 0:
            block(28, y, 1510, 28, "#edf2f5")
        label(38, y + 19, row)
        for j, col in enumerate(columns):
            if (row, col) not in grid:
                continue
            attempts = grid[row, col]
            assert len(attempts) == 9 and attempts[0]["perfect"] == "1", (task,row,col,len(attempts))
            wins = [a["result"] in ("hit", "secured") for a in attempts]
            failed = attempts[0]["result"] == "no_solution"
            n = sum(wins[1:])
            x = 308 + j * width
            half = width // 2
            block(x, y + 1, half - 1, 26, "#566979" if failed else "#146756" if wins[0] else "#973824")
            label(x + half // 2, y + 20, "–" if failed else "✓" if wins[0] else "×", 17, "white", "middle")
            block(x + half, y + 1, half - 3, 26, "#e4e9ed" if failed else f"rgb({246-17*n},{210+n},{188+2*n})")
            label(x + half + (half - 3) // 2, y + 20, "–" if failed else n, 16, align="middle")
        y += 29
    y += 44
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="{y}" font-family="DejaVu Sans, sans-serif">'
(directory / "maps.svg").write_text("\n".join([svg, '<rect width="100%" height="100%" fill="white"/>', *doc, "</svg>"]) + "\n", encoding="utf8")
