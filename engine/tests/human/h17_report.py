"""H17. Run at repo root with a CTest abilities directory and optional live artifacts."""
import csv
import gzip
import math
import statistics as stats
import sys
from collections import Counter, defaultdict
from pathlib import Path
import h16b_report as old

root = Path("audit/native/cx")
out = root / "h17"
out.mkdir(exist_ok=True)
raw = Path(sys.argv[1])
old.out = out
old.raw = raw
old.maps()
if len(sys.argv) > 2:
    old.compare(Path(sys.argv[2]))
    for filename in ("regression.csv", "cost.csv"):
        path = out / filename
        path.write_text(path.read_text().replace("H16B", "H17").replace("H16lead", "H16B_final"))
    path = out / "loose.csv"
    path.write_text(path.read_text().replace(",base,", ",H16B_final,").replace(",probe,", ",H17,"))
read, write, groups = old.read, old.write, old.groups


def lead(filename):
    with gzip.open(root / "h16b" / "lead" / (filename + ".csv.gz"), "rt") as f:
        return list(csv.DictReader(f))


def result(rows):
    return " ".join("%s=%s" % pair for pair in sorted(Counter(r["result"] for r in rows).items()))


def interval(pairs):
    diff = [int(b) - int(a) for a, b in pairs]
    d = 100 * stats.mean(diff)
    half = 196 * stats.stdev(diff) / math.sqrt(len(diff))
    return [len(pairs), *map(sum, zip(*pairs)), d, d - half, d + half]


def win(row):
    return row["result"] in ("secured", "on_spot", "hit")


def pickup():
    output = []
    for label, data in (("lead", lead("pickup")), ("H17", read(raw / "pickup.csv"))):
        # The old RNG cell IDs differ by gait. Pair identical orders and
        # seed index, and also cluster the whole comparison by seed.
        for top in (2, 6):
            inputs = [r for r in data if not int(r["perfect"]) and float(r["speed"]) <= top]
            pairs, by_seed = [], defaultdict(list)
            for key, g in groups(inputs, "seed motion speed rating value").items():
                trials = {r["z_or_gait"]: win(r) for r in g}
                if "0" not in trials:
                    continue
                pair = (trials["1"], trials["0"])
                pairs.append(pair)
                by_seed[key[0]].append(int(pair[1]) - int(pair[0]))
            means = list(map(stats.mean, by_seed.values()))
            half = 100 * 2.365 * stats.stdev(means) / math.sqrt(len(means))
            output.append([label, top, *interval(pairs),
                           100 * stats.mean(means) - half, 100 * stats.mean(means) + half])
    write("walk", "bank max_roll n half walk delta_pp low high cluster_low cluster_high", output)


def part0():
    rows = []
    losses = []
    for bank in ("maps", "pickup"):
        before = lead(bank)
        after = read(raw / (bank + ".csv"))
        for i, (x, y) in enumerate(zip(before, after, strict=True), 2):
            assert all(x[k] == y[k] for k in list(x)[:12])
            if x["map"] == "throw":
                continue
            if win(x) != win(y):
                losses.append([bank, i, *list(x.values())[:12], x["result"], y["result"],
                               x["at"], y["at"], x["posture"], y["posture"]])
            if x["rating"] != "Catching" and x["form"] != "dive":
                continue
            desc = x["map"] + "_" + x["form"] if bank == "maps" else "scheduled"
            if x["map"] == "catch":
                if float(x["z_or_gait"]) == .1 and int(x["speed"]) == 5:
                    desc = "half_volley"
                elif x["motion"] == "away" and float(x["side"]) == 0:
                    desc = "over_shoulder"
            rows.append(dict(kind=desc, perfect=x["perfect"], old=win(x), new=win(y)))
    write("transitions", "bank row " + " ".join(list(x)[:12]) +
          " H16B H17 old_at new_at old_pose new_pose", losses)
    write("paired", "action exact n H16B H17 gain lower upper",
          [[*k, *interval([(r["old"], r["new"]) for r in a])]
           for k, a in groups(rows, "kind perfect").items()])


def audit(name, rows, dims, axes):
    holes, reversals = [], []
    for key, data in groups(rows, "exact seed " + dims).items():
        ordered = sorted(data, key=lambda r: int(r["tenths"]))
        assert len(ordered) == 6
        for a, b in zip(ordered, ordered[1:]):
            if win(a) and not win(b):
                reversals.append([*key, a["tenths"], b["tenths"], b["result"]])
    write(name + "_reversals", "exact seed " + dims + " from to reason", reversals)
    for axis in axes.split():
        others = [k for k in dims.split() if k != axis] + ["tenths"]
        for g in groups([r for r in rows if r["exact"] == "1"], " ".join(others)).values():
            xs = [float(r[axis]) for r in g if win(r)]
            if not xs:
                continue
            for r in g:
                if min(xs) < float(r[axis]) < max(xs) and not win(r):
                    holes.append([axis, *[r[k] for k in dims.split()], r["tenths"], r["result"],
                                  min(xs), max(xs)])
    write(name + "_holes", "axis " + dims + " tenths reason left right", holes)
    print(name, len(rows), "brackets", Counter(r[-3] for r in holes),
          "reversals", Counter(r[0] for r in reversals))


def new_maps():
    for name in ("space", "jump", "spots"):
        path = raw / (name + ".csv")
        (out / (name + ".csv.gz")).write_bytes(gzip.compress(path.read_bytes(), mtime=0))
    for name in ("space.txt", "digest.txt"):
        (out / name).write_bytes((raw / name).read_bytes())
    space = read(raw / "space.csv")
    audit("space", space, "map form entry time_ms height side rating", "height side time_ms")
    edges = []
    dims = "exact map form entry time_ms height rating tenths"
    for key, a in groups(space, dims).items():
        got = [float(r["side"]) for r in a if win(r)]
        edges.append([*key, len(a), len(got), min(got, default=""), max(got, default=""), result(a)])
    write("edges", dims + " attempts secured left right reasons", edges)
    dims = "exact map form entry time_ms rating tenths"
    write("save_reach", dims + " attempts secured furthest reasons",
          [[*key, len(a), sum(map(win, a)), max((abs(float(r["side"])) for r in a if win(r)), default=""), result(a)]
           for key, a in groups(space, dims).items()])
    jump = read(raw / "jump.csv")
    audit("jump", jump, "action distance phase share", "phase share")
    dims = "exact action distance phase share tenths"
    cols = "height arm speed planned flight error land_speed until_ground_ms"
    jump_rows = []
    for key, a in groups(jump, dims).items():
        launched = [r for r in a if float(r["height"])]
        jump_rows.append([*key, len(a), len(launched), sum(map(win, a)),
                          *[old.mean([float(r[k]) for r in launched]) for k in cols.split()], result(a)])
    write("air", dims + " attempts released on_spot " + cols + " reasons", jump_rows)
    spots = read(raw / "spots.csv")
    audit("spots", spots, "gait bearing distance lateral rating", "gait distance")
    dims = "exact gait bearing distance lateral rating tenths"
    cols = "error aim_only speed_only extra_motion launch seconds"
    throws = []
    for key, a in groups(spots, dims).items():
        launched = [r for r in a if float(r["seconds"])]
        throws.append([*key, len(a), len(launched), sum(map(win, a)),
                       *[old.mean([float(r[k]) for r in launched]) for k in cols.split()], result(a)])
    write("miss", dims + " attempts released on_spot " + cols + " reasons", throws)
    fine = {}
    with (out / "fine.csv").open() as f:
        for rating, v, d, y, status, need, cap in csv.reader(f):
            fine[int(rating), float(v), int(d), int(y)] = (status, float(need))
    old_misses = []
    for r in lead("maps"):
        if (r["perfect"], r["rating"], r["result"]) != ("1", "ThrowPower", "no_solution"):
            continue
        rating = round(10 * float(r["value"]))
        v = 0 if r["motion"] == "stand" else 4.25
        key = rating, v, int(r["speed"]), int(r["side"])
        hit, = [s for s in spots if s["exact"] == "1" and s["rating"] == "power" and
                s["bearing"] == "0" and s["gait"] == ("2" if v else "0") and
                s["distance"] == r["speed"] and s["lateral"] == r["side"] and int(s["tenths"]) == rating]
        assert (fine[key][0] == "released") == win(hit)
        old_misses.append([*key, float(hit["required"]), fine[key][1], float(hit["capacity"]),
                           float(hit["required"]) - float(hit["capacity"]), hit["result"], hit["error"] if win(hit) else ""])
    assert len(old_misses) == 49
    write("old49", "tenths body_speed distance lateral minimum finer capacity deficit H17 miss", old_misses)


pickup()
part0()
new_maps()
