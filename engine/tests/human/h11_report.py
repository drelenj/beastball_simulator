"""Reconstruct the CX-H11 tables from the paired workflow banks."""
import sys
from collections import Counter, defaultdict
from math import hypot, sqrt
from pathlib import Path
from statistics import mean, median, stdev

from h10 import read, write
from h11_fit import train


def rows(folder, name="plays", prefix=""):
    return [r for d in sorted(folder.glob(prefix + "*")) for r in read(d, name)]


def idx(folder, name="plays", prefix=""):
    data = rows(folder, name, prefix)
    ret = {r["seed"]:r for r in data}
    assert len(ret) == len(data)
    return ret


def effect(label, left, right, kind="target"):
    def success(row):
        return int(row["end"] in ("target", "other") if kind == "team" else row["end"] == kind)
    assert left.keys() == right.keys()
    dif = [success(right[k])-success(left[k]) for k in left]
    gap = mean(dif)
    interval = 1.96 * stdev(dif) / sqrt(len(dif))
    return dict(comparison=label, outcome=kind, n=len(dif),
                before=sum(map(success,left.values())), after=sum(map(success,right.values())),
                wins=dif.count(1), losses=dif.count(-1), pp=100*gap,
                low=100*(gap-interval), high=100*(gap+interval))


def subset(a, keys):
    return {k:a[k] for k in sorted(keys)}


def attribution(root, out):
    lines = []
    same = []
    for bank, lead in (("H10",False),("lead",True)):
        hist = {}
        for label in ("h9","h9off","h10","h10off","named"):
            folder = root / label / "live"
            data = idx(folder)
            plays = {k:r for k,r in data.items() if (k>=21000000)==lead}
            launches = {k:tuple(v[x] for x in ("x","y","z","vx","vy","vz","spin_x","spin_y","spin_z"))
                for k,v in idx(folder,"paired").items() if k in plays}
            ends=Counter(p["end"] for p in plays.values())
            lines.append(dict(bank=bank, version=label, n=len(plays), throws=len(launches),
                              target=ends["target"], backup=ends["other"],
                              team=ends["other"]+ends["target"], loose=ends["loose"]))
            hist[label]=(plays,launches)
        for old,new in (("h9off","h9"),("h10off","h10"),("named","h10"),
                        ("h9","h10"),("h9off","h10off")):
            a,b=hist[old],hist[new]
            if new.startswith(old[:2]):
                assert a[1] == b[1]
            same.append(dict(**effect(bank+" "+old+" to "+new,a[0],b[0],"team"),
                             same_launch=sum(k in b[1] and b[1][k]==v for k,v in a[1].items())))
    write(out/"leaving.csv",lines)
    write(out/"leaving_pairs.csv",same)


def outcomes(root,out):
    pairs, totals, bands, by_seed=[],[],[],[]
    front=root/"front"
    dirs={a:front/a for a in "abc"}
    for g in ("live","broken","single","cal","duo"):
        for build in ["base","front"]:
            dirs[build+"_"+g]=root/build/g
    for name,d in dirs.items():
        plays, shots=idx(d),idx(d,"thrown")
        passing = name in ("a","b","c") or name.endswith(("live","broken"))
        groups=defaultdict(list)
        def summarize(band,keys):
            ys=[shots[k]["belief"] for k in keys]
            n=len(ys)
            caught=sum(plays[k]["end"]=="target" for k in keys)
            return dict(arm=name,band=band,throws=n,intended=caught,expected=mean(ys),
                        empirical=caught/n,pp=100*(mean(ys)-caught/n))
        if passing:
            bands.append(summarize("all",shots))
            for k,y in shots.items():
                groups[min(9,int(y["belief"]*10))].append(k)
            for band,keys in sorted(groups.items()):
                bands.append(summarize(10*band,keys))
        ends=Counter(r["end"] for r in plays.values())
        totals.append(dict(arm=name,n=len(plays),throws=len(shots),team=ends["target"]+ends["other"],
                           **{e:ends[e] for e in ("target","other","tackle","goal","ground","boundary",
                                                   "loose","intercept","strip","drive_clock")}))
        if passing:
            for k in sorted(plays):
                by_seed.append(dict(arm=name,seed=k,end=plays[k]["end"],belief=shots.get(k,{}).get("belief","")))
    for a,b in ("ab","bc","ac"):
        for what in ("target","team"):
            pairs.append(effect(a+" to "+b,idx(dirs[a]),idx(dirs[b]),what))
    for g in ("live","broken","single","cal","duo"):
        pairs.append(effect(g,idx(dirs["base_"+g]),idx(dirs["front_"+g])))
    for g in ("TL1","TL2S","T2","solo"):
        pairs.append(effect(g,*[idx(root/b/"regs",prefix=g+"-") for b in ("base","front")],
                            "goal" if g=="solo" else "tackle"))
    write(out/"pairs.csv",pairs)
    write(out/"outcomes.csv",totals)
    write(out/"bands.csv",bands)
    write(out/"paired_starts.csv",by_seed)


def windows(front,out):
    table=[]
    for arm in "abcd":
        allrows=rows(front/arm,"windows")
        for rank in [0,1,2]:
            a=[r for r in allrows if not rank or r["rank"]==rank]
            opened=[r for r in a if r["open"]]
            for mode in ("all","clear","uninterrupted"):
                group=[r for r in opened if mode=="all" or
                       (not r["impeded"] and not r["avoided"] and
                        (mode=="clear" or not r["changed"]))]
                n=len(group)
                timed=sum(abs(r["delta"])<=.30000001 and r["nearest"]<=r["span"]/2 for r in group)
                seen=sum(r["seen"] for r in group)
                table.append(dict(arm=arm,rank=rank,sample=mode,starts=len(a),open=len(opened),
                                 n=n,timed=timed,seen=seen,timed_rate=timed/n if n else "",
                                 seen_rate=seen/n if n else "",
                                 median_gap_m=median(r["nearest"] for r in group) if n else ""))
    write(out/"windows.csv",table)
    per_runner=[]
    for arm in "bcd":
        events=rows(front/arm,"windows")
        for i in [0,1]:
            for rank in [0,1,2]:
                sample=[r for r in events if r["receiver"]==i and (not rank or r["rank"]==rank)]
                clear=[r for r in sample if r["open"] and not r["impeded"] and not r["avoided"]]
                timed=sum(abs(r["delta"])<=.30000001 and r["nearest"]<=r["span"]/2 for r in clear)
                per_runner.append(dict(arm=arm,runner="A:0"+str(2*i),rank=rank,starts=len(sample),
                                       clear=len(clear),timed=timed,seen=sum(r["seen"] for r in clear)))
    write(out/"by_runner.csv",per_runner)
    ds,es=[idx(front/a,"shadows") for a in "de"]
    assert ds.keys()==es.keys()
    data=[]
    for k,d in ds.items():
        e=es[k]
        for i in "01":
            data.append(dict(seed=k,card=d["card"],defender=i,ms=d["ms"],baseline_ms=e["ms"],
                             with_route=d["path"+i],without_route=e["path"+i],
                             displacement=hypot(d["x"+i]-e["x"+i],d["y"+i]-e["y"+i])))
    write(out/"decoys.csv",data)


def reads(front,out):
    d=front/"c"
    plays=idx(d)
    starts=idx(d,"leads")
    groups=defaultdict(list)
    for r in rows(d,"progress"):
        groups[r["seed"]].append(r)
    data=[]
    for k,p in plays.items():
        look=groups[k]
        release=starts.get(k)
        if not look: continue
        order=look[0]["first"]
        pick=0
        if release:
            pick=1+int(order!=int(release["receiver"]=="A:02"))
        stop=release["decision"] if release else p["ms"]
        ls=[r for r in look if r["ms"]<=stop]
        if not ls: continue
        last=ls[-1]
        times=Counter()
        for r,s in zip(ls,ls[1:]+[{"ms":stop}]):
            times[r["look"]]+=s["ms"]-r["ms"]
        keys=["A:02","A:00"] if order else ["A:00","A:02"]
        data.append(dict(seed=k,card=last["card"],rank=pick,choice_ms=stop,
                         at_read=last["look"],first_ms=times[keys[0]],second_ms=times[keys[1]],
                         looked_first=int(any(r["look"]==keys[0] for r in ls)),
                         looked_second=int(any(r["look"]==keys[1] for r in ls)),
                         exit=int(any(r["exit"] for r in ls)),
                         first_ep=last["first_ep"],second_ep=last["second_ep"],
                         later_better=int(pick==1 and last["second_ep"]>last["first_ep"] and last["first_ep"]>-1e6),
                         end=p["end"]))
    write(out/"reads.csv",data)
    write(out/"cards.csv",[
        dict(card=k,throws=len(part),first=sum(r["rank"]==1 for r in part),
             second=sum(r["rank"]==2 for r in part),
             target=sum(r["end"]=="target" for r in part),
             visited_second=sum(r["looked_second"] for r in part),
             missed_later=sum(r["later_better"] for r in part))
        for k in range(4) for part in [[r for r in data if r["card"]==k]]
    ])
    write(out/"looks.csv", (dict(seed=k, **{col:r[col] for col in r if col!="seed"})
                              for k in sorted(groups) for r in groups[k]))


def extension(root,out):
    starts=[]
    comparisons=[]
    bands=[]
    for bank in ("live","broken"):
        for experiment in ("extra","pooled"):
            sample={}
            for version in ("base","front"):
                d=root/"extra"/version/bank
                outcomes, shots=idx(d),idx(d,"thrown")
                if experiment=="extra":
                    assert len(outcomes) == {"live":1152, "broken":3840}[bank]
                    for k in sorted(outcomes):
                        starts.append(dict(bank=bank,build=version,seed=k,end=outcomes[k]["end"],
                                           belief=shots.get(k,{}).get("belief","")))
                if experiment=="pooled":
                    original=root/"gate"/version/bank
                    assert outcomes.keys().isdisjoint(idx(original).keys())
                    outcomes.update(idx(original))
                    shots.update(idx(original,"thrown"))
                sample[version]=outcomes
                cells=defaultdict(list)
                for k,row in shots.items():
                    cells[min(9,int(row["belief"]*10))].append(k)
                for b,keys in [("all",list(shots))]+[(i*10,g) for i,g in sorted(cells.items())]:
                    rate=mean(outcomes[k]["end"]=="target" for k in keys)
                    pred=mean(shots[k]["belief"] for k in keys)
                    bands.append(dict(bank=bank,sample=experiment,build=version,starts=len(outcomes),
                                      band=b,n=len(keys),pred=pred,caught=sum(outcomes[k]["end"]=="target" for k in keys),
                                      rate=rate,pp=100*(pred-rate)))
            for label in ("target","team"):
                comparisons.append(effect(bank+" "+experiment,sample["base"],sample["front"],label))
    write(out/"extension.csv",bands)
    write(out/"extra_starts.csv",starts)
    write(out/"extended_pairs.csv",comparisons)


def cpu(root,out):
    data=[]
    raw=[]
    for fixture in ["base","front"]:
        vals={}
        for version in ["base","front"]:
            cells=[next(read(root,version+"-"+fixture+"-"+str(i))) for i in range(1,4)]
            raw.extend(dict(fixture=fixture,version=version,sample=i,**c)
                       for i,c in enumerate(cells,1))
            vals[version]=median(c["cpu_s"] for c in cells)
            assert all(c["decisions"]==1540 for c in cells)
        data.append(dict(fixture=fixture,**vals,ratio=vals["front"]/vals["base"]))
    write(out/"cpu.csv",data)
    write(out/"trials.csv",raw)


if __name__ == "__main__":
    root=Path(sys.argv[1])
    out=Path("audit/native/cx/h11")
    attribution(root/"leaving",out)
    write(out/"fit.csv",[dict(seed=k,opportunity=p,readiness=w,attempt=int(a),hand=int(h))
                         for k,p,w,a,h in train(root/"training")])
    outcomes(root/"gate",out)
    windows(root/"gate/front",out)
    reads(root/"gate/front",out)
    cpu(root/"cpu",out)
    if (root/"extra").exists(): extension(root,out)
