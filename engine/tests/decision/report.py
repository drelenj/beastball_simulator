"""Reduce SPEC evidence. A scientific miss stays a miss, independent of CI reproducibility."""
import csv
import hashlib
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import mean


def summarize(path):
    def rows(file):
        with (path/(file+'.csv')).open() as f:
            return list(csv.DictReader(f))
    def write(file, header, data):
        with (path/(file+'.csv')).open('w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(header.split())
            w.writerows(data)

    plays = rows('plays')
    assert len(plays) == 42 and all(int(x['ms']) <= 30000 for x in plays)
    summary = []
    for call in ['vertical','block','free','all']:
        group = [x for x in plays if call in [x['call'],'all']]
        counts = Counter(r['end'] for r in group)
        summary.append([call,len(group),*(counts[k] for k in ['goal','boundary','tackle','change','drive_clock']),
                        *(sum(int(r[k]) for r in group) for k in ['decisions','passes','shots','handoffs','blocks','signals'])])
    write('outcomes','call plays goals boundary tackle turnover expired decisions passes shots handoffs block_choices signals',summary)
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
    # Use round-trip representations of numbers so different C runtime
    # exponent padding does not affect the digest.
    def canonical(field):
        try:
            return float(field).hex()
        except ValueError:
            return field
    with (path/'signature.txt').open('w',newline='\n') as f:
        for name in ['boundary','quality','forecast','direction','gaze','exchanges','meet','duels','plays','predictions','replay','collision']:
            data = rows(name)
            buf = ''.join(','.join(map(canonical,r.values()))+'\n' for r in data)
            print(name,len(data),hashlib.sha256(buf.encode()).hexdigest(),file=f)


    if "--gate" in sys.argv:
        failed = [r[0] for r in verdicts if r[-2] == "MISS"]
        if failed:
            raise SystemExit("D3 missed 2 SE for " + ", ".join(failed))


if __name__=='__main__':
    summarize(Path(sys.argv[1]))
