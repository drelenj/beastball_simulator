"""Join the seeded four-arm PL1 replays, independent of their outcomes."""
from pathlib import Path
from collections import Counter
from statistics import median
import csv
import sys

root=Path(sys.argv[1])
out=Path("audit/native/cx/h3")
def read(k,name):
    return {r["seed"]:r for batch in ("p","e")
            for r in csv.DictReader((root/(batch+k)/(name+".csv")).open())}

arms="abcd"
plays={k:read(k,"plays") for k in arms}
launch={k:read(k,"paired") for k in arms}
throws=read("a","thrown")
seeds=[i for i,r in throws.items() if 5<=float(r["distance"])<=20 and r["arc"] in ("0","2")][:200]
assert len(seeds)==200
with (out/"paired.csv").open("w") as f:
    log=csv.writer(f,lineterminator="\n")
    log.writerow(["seed","metres","arc","pred","first_ms","floor_ms","nominal_gap","time_s",
                  "played","truth","path","clean","x","y","z","vx","vy","vz","spin_x","spin_y","spin_z"])
    for i in seeds:
        a=launch["a"][i]
        state=list(a.values())[1:10]
        for k in "bc":
            assert state==list(launch[k][i].values())[1:10]
        t=throws[i]
        log.writerow([i,t["distance"],t["arc"],t["belief"],a["first_ms"],a["bounce_ms"],a["nominal_gap"],a["flight_s"],
                      *(plays[k][i]["end"] for k in arms),*state])
for arc in "02":
    ids=[i for i in seeds if throws[i]["arc"]==arc]
    print(arc,len(ids),sum(float(throws[i]['belief']) for i in ids)/len(ids))
    for k in arms:
        print(k,Counter(plays[k][i]["end"] for i in ids),
              sum(plays["a"][i]["end"]!="target" and plays[k][i]["end"]=="target" for i in ids),
              sum(plays["a"][i]["end"]=="target" and plays[k][i]["end"]!="target" for i in ids))
    print('first ms, nominal gap',*(median(float(launch['a'][i][b]) for i in ids) for b in ['first_ms','nominal_gap']))
