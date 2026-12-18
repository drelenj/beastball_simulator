"""Reduce matched CX-6C observer logs. Arguments are baseline, solid only and combined directories."""
import csv
from pathlib import Path
import sys
from statistics import mean


def load(path, name):
    with (path / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


def report(directory, label):
    plays = load(directory, "plays")
    assert [int(p["seed"]) for p in plays] == list(range(1, 43))
    incidents = load(directory, "incidents")
    shots = load(directory, "shots")
    passes = load(directory, "passes")
    carries = [x for x in load(directory, "predictions") if x["type"] == "tackle"]
    heads = load(directory, "heads")
    assert len(shots) == sum(int(x["shots"]) for x in plays)
    assert len(passes) == sum(int(x["passes"]) for x in plays)
    for x in heads:
        if x["actor"][0] == x["target"][0]:
            assert x["verdict"] != "4"
    assert all(int(x["flagrant"]) == (x["teammates"] == "0" and int(x["initiators"]) != 0)
               for x in incidents)
    for p in plays:
        key = p["seed"]
        close = [x for x in shots if x["seed"] == key]
        yield (label, key, p["line"], p["snap40"], p["call"], p["ms"], p["end"],
               len(close), sum(x["outcome"] == "goal" for x in close),
               sum(x["keeper_contact"] != "none" and x["outcome"] != "goal" for x in close),
               int(p["passes"]), sum(x["seed"] == key for x in carries), int(p["end"]=="tackle"),
               int(p["arrows"]), len([x for x in heads if x["seed"] == key]),
               *(sum(x["seed"] == key and x["teammates"] == k for x in incidents)
                 for k in ("1","0")),
               sum(int(x["flagrant"]) for x in incidents if x["seed"] == key))


if __name__ == "__main__":
    _, base, solid, live = sys.argv
    cols = ("sample seed line snap40 call ms end shots shot_goals saves passes carry_spells "
            "tackles arrows raw_head teammate_incidents opponent_incidents flagrant_incidents")
    rows = []
    for directory, label in zip(map(Path, (base, solid, live)), ("before","bodies","combined")):
        data = list(report(directory, label))
        rows.extend(data)
        shots = load(directory, "shots")
        print(label, dict(zip(cols.split()[7:], map(sum, zip(*(d[7:] for d in data))))))
        print("Mean release distance", mean(float(s["metres"]) for s in shots))
        for name in ("impulses", "head_forces"):
            print(name, *load(directory, name+".csv.distribution"))
    with (Path(live)/"matched.csv").open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(cols.split())
        writer.writerows(rows)
    with (Path(live)/"distances.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["sample","from_m","to_exclusive_m","n","goals","hand_first","body_first",
                         "saves","perceived","responded","mean_flight_ms"])
        for directory, label in zip(map(Path, (base, solid, live)), ("before","bodies","combined")):
            shots = load(directory, "shots")
            for lower in sorted({int(float(r["metres"])//10)*10 for r in shots}):
                sample = [r for r in shots if lower<=float(r["metres"])<lower+10]
                writer.writerow([label, lower, lower+10, len(sample),sum(r['outcome']=='goal' for r in sample),
                                 *(sum(r['keeper_contact']==kind for r in sample) for kind in ('hand','body')),
                                 sum(r['keeper_contact']!='none' and r['outcome']!='goal' for r in sample),
                                 sum(int(r['seen_ms'])>=0 for r in sample), sum(int(r['response_ms'])>=0 for r in sample),
                                 mean(float(r['flight_ms']) for r in sample)])
