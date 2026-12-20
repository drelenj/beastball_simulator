"""Reduce SPEC evidence. A scientific miss stays a miss, independent of CI reproducibility."""
import csv
import hashlib
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import mean, median


def summarize(path):
    def rows(file):
        with (path/(file+'.csv')).open() as f:
            return list(csv.DictReader(f))
    def write(file, header, data):
        with (path/(file+'.csv')).open('w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(header.split())
            w.writerows(data)

    # Held-out physics comparisons. The 32 and 512 observations are
    # unchanged. Report the original 512 forecast prefix for every
    # outcome beside the refined estimate using all 8192 draws.
    lanes = [r for r in rows("conditional") if int(r["n"])==512]
    prefix = []
    for label in sorted({r["type"] for r in lanes}):
        group = [r for r in lanes if r["type"]==label]
        probs = [float(r["p512"]) for r in group]
        n = len(group)*512
        se = math.sqrt(sum(p*(1-p)*512 for p in probs))/n
        y = sum(int(r["actual"]) for r in group)/n
        gap = abs(mean(probs)-y)
        prefix.append([label,n,mean(probs),y,gap,se,"PASS" if gap<=2*se else "MISS"])
    write("prefix", "outcome n forecast observed abs_gap se result",prefix)
    held = list(csv.DictReader(Path("audit/native/cx/decisions/perf/holdout.csv").open()))
    conditional = []
    bins = []
    for n in [32, 512, 1, 0]:
        data = held if n==1 else [r for r in rows("conditional") if int(r['n'])==n]
        if n==0:
            data=rows('imposed')
            for r in data:
                r['type']='imposed_'+r['type']
            n=1
        for name in sorted(set(r['type'] for r in data)):
            subset = [r for r in data if r['type']==name]
            gaps = {}
            for k in [*range(10),-1]:
                group=[r for r in subset if k<0 or min(9,int(float(r['p'])*10))==k]
                if not group:
                    continue
                probs=[float(r['p']) for r in group]
                count=n*len(group)
                y=sum(int(r["actual"]) for r in group)/count
                # Bernoulli observation SE only. Forecast MC uncertainty
                # separately reported; it does not widen the gate.
                se=math.sqrt(sum(p*(1-p)*n for p in probs))/count
                gap=abs(mean(probs)-y)
                entry=[name,n,count,mean(probs),y,gap,se]
                if k>=0:
                    bins.append([*entry,k])
                    gaps[k]=gap
                else:
                    conditional.append([*entry, 'PASS' if gap<=2*se else 'MISS',max(gaps,key=gaps.get),max(gaps.values())])
    header="type trials_per_cell n p y abs_gap se"
    write("controlled",header+" verdict worst_bin worst_gap",conditional)
    write("controlled_bins",header+" bin",bins)
    body = rows("body_calibration")
    total = sum(int(r["n"]) for r in body)
    p, y = (sum(float(r[k])*int(r["n"]) for r in body)/total for k in ("p", "observed"))
    se = math.sqrt(sum(float(r["p"])*(1-float(r["p"]))*int(r["n"]) for r in body))/total
    write("body_summary","n forecast observed se abs_z worst_cell_abs_z",
          [[total,p,y,se,abs(y-p)/se,max(abs(float(r["z"])) for r in body)]])
    assert abs(y-p)<=2*se, "D3 conditional body"
    assert len(rows("B1"))==8 and len(rows("A1"))==16
    drives = rows("drives")
    assert all(any(int(r[k]) for r in drives) for k in ("tackle","strip","change","arrows"))
    # The prescribed hurry-up starts with no draw. Test that the cycle
    # reaches its release option. A decision to hold or abort is legal.
    assert any(any(o.startswith("28/") for o in r["options"].split("|"))
               for r in rows("drive_bows"))
    print("Hurry-up releases",sum(int(r["arrows"]) for r in drives))
    sweep = rows("A1_arrow")
    assert len(sweep) == 126 and all(int(r["n"]) == 500 for r in sweep)
    for r in sweep:
        assert int(r["freeze"]) == int(r["legal"]) * int(r["panel"])
        assert 0 <= int(r["panel"]) <= int(r["hits"]) <= int(r["n"])
    assert all(any(int(r["freeze"]) for r in sweep if r["route"] == route)
               for route in ("0","1","2"))
    assert any(int(r["play"])>1 for r in drives)
    pairs=rows("pairs")
    summary_pairs=[]
    for key in [*sorted(set(r["lab"] for r in pairs)), "actions", "carrier", "all"]:
        batch=[r for r in pairs if r["lab"]==key or key=="all" or
               (key=="actions" and int(r["actions"])) or
               (key=="carrier" and int(r["trials"]))]
        delta=sorted(float(r["gap"]) for r in batch)
        n=len(batch)
        missing=sum(int(r['missing']) for r in batch)
        rate=sum(int(r['same']) for r in batch)/n
        med=median(delta)
        high=delta[math.ceil(n*.99)-1]
        summary_pairs.append([key,n,rate,missing,med,high,max(delta)])
    write("comparison","group n same missing signed_median p99 maximum",summary_pairs)
    print(*summary_pairs,sep='\n')
    failed = [r[0] for r in conditional if r[1]!=32 and r[-3]=="MISS"]
    if missing or rate<.95 or med>.005 or high>.02:
        failed.append("reference agreement or regret")
    plays = rows('plays')
    assert len(plays) == 42 and all(int(x['ms']) <= 30000 for x in plays)
    assert all(int(q['hits']) + int(q['inert']) == int(q['arrows']) for q in plays)
    arrows = rows("arrows")
    assert arrows and sum(x["first"] != "dead" for x in arrows) == sum(int(p["arrows"]) for p in plays)
    for play in plays:
        events = [r for r in rows("heads") if r["seed"] == play["seed"]]
        assert len(events) == int(play["contacts"])
        assert sum(r["verdict"]=="4" for r in events) == int(play["flagrant"])
    summary = []
    for call in ['vertical','block','free','all']:
        group = [x for x in plays if call in [x['call'],'all']]
        counts = Counter(r['end'] for r in group)
        summary.append([call,len(group),*(counts[k] for k in ['goal','boundary','tackle','ground','change','drive_clock']),
                        *(sum(int(r[k]) for r in group) for k in ['decisions','passes','shots','handoffs','blocks','signals'])])
    write('outcomes','call plays goals boundary tackle ground turnover expired decisions passes shots handoffs block_choices signals',summary)
    print(*summary,sep='\n')
    predictions = rows('predictions')
    for trial in rows("replay"):
        for k in ("catch","intercept","drop","boundary"):
            predictions.append(dict(type='lane_'+k,p=trial['p_'+k],actual=trial[k]))
    by_arc = []
    passes = rows("replay")
    for arc,name in enumerate(("direct","high","bounce")):
        group = [r for r in passes if int(r["arc"]) == arc]
        for label in ("catch","intercept","drop","boundary"):
            by_arc.append([name,label,len(group),
                           mean(float(r['p_'+label]) for r in group),
                           mean(int(r[label]) for r in group)])
    write("arc", "arc label n forecast observed", by_arc)
    for trial in rows("collision"):
        predictions.append(dict(type="wrap_"+trial["event"],p=trial["p"],actual=trial["actual"]))
    for trial in rows("meet"):
        if int(trial["give"]):
            predictions.append(dict(type="meet_failure",p=trial["p_failure"],actual=1-int(trial["complete"])))
    reliability = []
    verdicts = []
    for label in ['catch','intercept','drop','boundary','goal','tackle','strip','failure','lane_catch','lane_intercept','lane_drop','lane_boundary','wrap_strip','wrap_tackle','meet_failure']:
        group = [r for r in predictions if r['type']==label]
        if not group:
            verdicts.append([label,0,'','','','','NO_SAMPLE',''])
            continue
        gaps = {}
        for band in [*range(10),-1]:
            batch = [r for r in group if band<0 or band==min(int(float(r['p'])*10),9)]
            if not batch:
                continue
            p = [float(r['p']) for r in batch]
            assert all(0 <= a <= 1 for a in p)
            err = math.sqrt(sum(a*(1-a) for a in p))/len(p)
            observed = mean(int(r['actual']) for r in batch)
            gap = abs(mean(p)-observed)
            stats = [len(p),mean(p),observed,gap,err]
            if band<0:
                verdicts.append([label,*stats,'PASS' if gap<=2*err else 'MISS',max(gaps,key=gaps.get)])
            else:
                gaps[band] = gap
                reliability.append([label,band,*stats])
    # D3 live decisions only. Keep the independent imposed-action and
    # uncontrolled fixture rows out of the marginal comparison.
    live = verdicts[:7]
    write("marginal", "outcome n forecast observed abs_gap se result worst_bin",live)
    failed.extend("live " + row[0] for row in live if row[-2]=="MISS")
    write('bins','outcome bin n forecast observed abs_gap se',reliability)
    write('reliability','outcome n forecast observed abs_gap se result worst_bin',verdicts)
    print(*verdicts,sep='\n')
    meets = rows('meet')
    handoffs = []
    for kind,label in enumerate(['opportunity','coordinated','planned']):
        for start in (0,1):
            samples = [x for x in meets if int(x['kind'])==kind and int(x['snap'])==start]
            handoffs.append([label,start,len(samples),sum(int(x['give']) for x in samples),sum(int(x['complete']) for x in samples)])
    write('transfers','kind play n chosen complete',handoffs)
    chosen = Counter()
    for d in rows('duels'):
        if d['chosen_family']!='7':
            chosen['other_family']+=1
        elif int(d['move']):
            chosen[['','juke','spin','hurdle','stiff_arm','truck'][int(d['move'])]]+=1
        else:
            chosen['controlled' if int(d['down']) else 'brace' if int(d['brace']) else 'through']+=1
    write('contacts','choice n',sorted(chosen.items()))
    print(chosen)
    assert {'through','brace','controlled'} <= chosen.keys() and any(x in chosen for x in ('juke','spin','hurdle'))
    assert all(row[-1] for row in handoffs)
    assert len(rows('quality'))==7
    assert any(int(r['spin']) for r in rows('boundary'))
    assert any(int(r['high']) for r in rows('boundary'))
    # At one metre the collision-priced menu can produce no pursuits at
    # all. Preserve that row. Test strict reduction in the approach scene
    # as well as across both distances, and guard each against an increase.
    change = {}
    for name in ('claims','approach'):
        trials = rows(name)
        assert len(trials)==30
        change[name]=sum(int(r['claimed_pursuit']) - int(r['silent_pursuit']) for r in trials)
        assert change[name]<=0, name
    assert change['approach']<0 and sum(change.values())<0, 'duplicate pursuit rate'
    risk = rows('risk')
    def conditional(sd):
        return sum(int(row['hits_if_committed']) for row in risk if float(row['sd']) == sd)
    assert conditional(.5) < conditional(.01), 'conditional strike rate'
    # Use round-trip representations of numbers so different C runtime
    # exponent padding does not affect the digest.
    from prism0 import summarize as motor_summary
    motor_summary(path)
    grid_cells = rows("P1")
    dims = ["route","m","away","warn","passing","catching"]
    assert len(grid_cells) == len({tuple(r[k] for k in dims) for r in grid_cells}) == 4704
    assert all(r["heard"]=="0" for r in grid_cells if r["warn"]=="0")
    assert len(rows("live_catch")) == len(rows("passes"))
    assert all(float(r['recovery'])>0 for r in rows('dives'))
    details = rows('P1_catch')
    assert len(details) == len(grid_cells)
    for x,y in zip(grid_cells,details):
        assert (x['seed'],x['warn']) == (y['seed'],y['warn'])
        assert (x['complete']=='1') == (y['outcome']=='secure')
    trials = rows('ccatch')
    assert len({(r['moving'],r['catching'],r['relative_mps']) for r in trials}) == len(trials) == 112
    # Same test per outcome as D3. Check both stationary and moving
    # populations. Preserve every individual cell including outliers.
    for mode in ['0','1']:
        subset = [r for r in trials if r['moving']==mode]
        residual = sum(int(r['secure']) - int(r['n'])*float(r['p']) for r in subset)
        var = sum(int(r['n'])*float(r['p'])*(1-float(r['p'])) for r in subset)
        print("C-catch moving", mode, "z", residual/math.sqrt(var), "individual misses",
              sum(abs(float(r['z']))>2 for r in subset), "/", len(subset))
        if abs(residual) > 2*math.sqrt(var):
            failed.append("C-catch moving="+mode)
    assert len(rows("controls"))==5*len(rows("shots"))
    assert len(rows("leads"))==len(rows("passes"))
    assert all(float(r["z"])>=0 for r in rows("grounds"))
    def canonical(field):
        try:
            return float(field).hex()
        except ValueError:
            return field
    # CX-6B also records contest and specialist motor parameters. This check
    # includes losing prices, outcome probabilities and rating draws.
    with Path('audit/native/cx/decisions/values.csv').open() as expected:
        if rows('values') != list(csv.DictReader(expected)):
            raise SystemExit('CX-6M menu value bits changed')
    if (path.parent/'tackle.csv').is_file():
        def grid(f):
            return [[canonical(i) for i in row] for row in csv.reader(f.open())]
        assert grid(path.parent/'tackle.csv')==grid(Path('audit/native/cx/decisions/perf/tackle.csv'))
    with (path/'signature.txt').open('w',newline='\n') as f:
        for name in ['boundary','quality','A1_arrow','arrows','persistence','forecast','direction','gaze','exchanges','meet','duels','plays','predictions','replay','collision','conditional','imposed','pairs','interpolation','defence','risk','claims','specialists','roles','heads','approach','B1','A1','body_calibration','incidents','impulses','head_impulses','impulses.csv.distribution','head_impulses.csv.distribution','shots','passes','drives','drive_heads','K1','responses','tracking','strike_context','launches','oracle','controls','errors','leads','grounds','P1','P1_catch','live_catch','dives','landings','ccatch','P1_arms','live_arms','P1_error','live_error','K1_error','precision','motor','forms','lunges','fixation']:
            data = rows(name)
            buf = ''.join(','.join(map(canonical,r.values()))+'\n' for r in data)
            print(name,len(data),hashlib.sha256(buf.encode()).hexdigest(),file=f)


    if "--gate" in sys.argv:

        if failed:
            raise SystemExit("D3 missed 2 SE for " + ", ".join(failed))


if __name__=='__main__':
    summarize(Path(sys.argv[1]))
