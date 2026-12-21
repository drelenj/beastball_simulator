"""Build human-men-0.1: real human bodies on the existing rating vectors.

Reads ratings-0.6-k10.xlsx, drops the Archers and every fictional name, people,
team and morphology column, and gives each remaining player a human body.
Ratings are unchanged. Deterministic: rank mapping only, no random numbers.
Usage: python3 audit/rosters/tools/build_human_men.py   (from the repo root)
"""
import collections
from statistics import NormalDist

import numpy as np
import openpyxl

SRC = "audit/rosters/ratings-0.6-k10.xlsx"
OUT = "audit/rosters/human-men-0.1.xlsx"
# mean, SD. Field: pro rugby union men 1.857 m / 101.3 kg (PMC7900280), elite
# handball men 1.926 m / 95.3 kg (PMID 35270532). Keeper: lead default, taller and leaner.
BODY = {"field": dict(h=(1.87, 0.062), bmi=(28.6, 2.2)), "KPR": dict(h=(1.95, 0.045), bmi=(26.3, 1.4))}
SPAN = (1.03, 0.025)  # arm span / height, lead default
SHOULDER, BREADTH = 0.865, 0.23  # engine body model, so reach agrees with height and span
CLIP = 2.4  # SD


def normal(x, mean, sd):
    """Rank of x mapped to a normal distribution (ties keep file order)."""
    q = (np.argsort(np.argsort(x, kind="stable"), kind="stable") + 0.5) / len(x)
    return mean + sd * np.clip([NormalDist().inv_cdf(p) for p in q], -CLIP, CLIP)


z = lambda x: (x - x.mean()) / x.std()
rows = list(openpyxl.load_workbook(SRC, read_only=True, data_only=True)["All 712 Players"].values)
head = list(rows[0])
data = [dict(zip(head, r)) for r in rows[1:] if r[head.index("Position")] != "ARC"]
ratings = [c for c in head if c.endswith("(rating)")
           and not c.startswith(("Archery", "Disruption", "Suppression", "Bow"))]
for group in ("field", "KPR"):
    part = [d for d in data if (d["Position"] == "KPR") == (group == "KPR")]
    col = lambda n: np.array([d[n] for d in part], float)
    h = normal(col("Height (m)"), *BODY[group]["h"])
    # Heavier for his height when strong, lighter when fast and quick to start.
    build = z(col("Mass (kg)") / col("Height (m)") ** 2) + z(col("Strength (rating)")) \
        - z(col("Speed (rating)")) - 0.5 * z(col("Acceleration (rating)"))
    bmi = normal(build, *BODY[group]["bmi"])
    span = h * normal(col("Arm-span ratio"), *SPAN)
    for d, a, b, s in zip(part, h, bmi, span):
        d["H"], d["M"], d["S"] = round(a, 3), round(b * a * a, 1), round(s, 3)
        d["R"] = round(SHOULDER * a + (s - BREADTH * a) / 2, 3)

teams = {t: i + 1 for i, t in enumerate(dict.fromkeys(d["Franchise"] for d in data))}
count = collections.Counter()
book = openpyxl.Workbook(write_only=True)
sheet = book.create_sheet("Players")
sheet.append(["Team", "Player ID", "Player", "Position", "Age", "Height (m)", "Mass (kg)",
              "Arm span (m)", "Standing reach (m)", *ratings])
for d in data:
    t = teams[d["Franchise"]]
    count[t] += 1
    pid = f"M{t:02d}-{count[t]:02d}"
    sheet.append([f"Team {t:02d}", pid, f"Player {pid}", d["Position"], d["Age"],
                  d["H"], d["M"], d["S"], d["R"], *(d[c] for c in ratings)])
book.save(OUT)

v = lambda n, s=None: np.array([d[n] for d in data if s is None or d["Position"] == s], float)
print(len(data), "players", len(teams), "teams", min(count.values()), "to", max(count.values()), "each")
for pos in dict.fromkeys(d["Position"] for d in data):
    print(pos, len(v("H", pos)), f"{v('H', pos).mean():.3f} m {v('M', pos).mean():.1f} kg",
          f"range {v('H', pos).min():.2f}-{v('H', pos).max():.2f} m, {v('M', pos).min():.0f}-{v('M', pos).max():.0f} kg")
print("mean H M span reach", *(round(v(n).mean(), 3) for n in "HMSR"))
print("corr mass-speed", round(np.corrcoef(v("M"), v("Speed (rating)"))[0, 1], 2),
      "mass-strength", round(np.corrcoef(v("M"), v("Strength (rating)"))[0, 1], 2))
per = collections.Counter((d["Franchise"], d["Position"]) for d in data)
print("teams with fewer than 2 Keepers", sum(per[t, "KPR"] < 2 for t in teams))
