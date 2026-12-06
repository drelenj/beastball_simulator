"""Apply the preregistered keep/revert rule using full games only."""
from math import sqrt
from statistics import mean, stdev
from .reduce import metrics
from audit.native.soak.summary import BOUNDARY_KEEP_METRIC


def paired_gate(values):
    center=mean(values)
    error=stdev(values)/sqrt(len(values))
    return {'improvement':center,'se':error,'regressed':center < -2*error}


def possession_gap(value):
    return max(80.-value,value-110.,0.)


def evaluate(rows,schedule):
    kept=[]
    decisions=[]
    targets={'C4':'stretch_conversion','C1':BOUNDARY_KEEP_METRIC,'C2':BOUNDARY_KEEP_METRIC,'C3':'interceptions','C5':'clock'}
    for candidate,target in targets.items():
        ref='+'.join(kept) or 'E1'
        trial='+'.join([*kept,candidate])
        games=[(g,metrics(rows[ref,gid],g),metrics(rows[trial,gid],g)) for gid,g in schedule.items()
               if g['split']=='dev' and (ref,gid) in rows and (trial,gid) in rows]
        if len(games)!=12:
            decisions.append(dict(candidate=candidate,reference=ref,arm=trial,completed=len(games),decision='NOT RUN'))
            continue
        keys=('possessions',BOUNDARY_KEEP_METRIC,'interceptions','clock','attempt_share','strong_margin')
        evidence={}
        for key in keys:
            diffs=[]
            for g,a,b in games:
                if key=='strong_margin' and g['band']=='tight':
                    continue
                if key=='possessions':
                    diff=possession_gap(a[key])-possession_gap(b[key])
                elif key=='attempt_share':
                    diff=b[key]-a[key]
                else:
                    diff=a[key]-b[key]
                diffs.append(diff)
            evidence[key]=paired_gate(diffs)
        if candidate=='C4':
            from .verification import jackknife
            def conversion(games):
                starts=sum(g['stretch_starts'] for g in games)
                return 100*sum(g['stretch_goals'] for g in games)/starts if starts else None
            value,error=jackknife([(a,b) for g,a,b in games],conversion)
            if value is None or error is None:
                decisions.append(dict(candidate=candidate,reference=ref,arm=trial,completed=len(games),
                                      decision='REVERT',reason='conversion denominator missing'))
                continue
            evidence[target]={'improvement':value,'se':error,'regressed':False}
        primary=evidence[target]
        keep=primary['improvement']>2*primary['se'] and not any(v['regressed'] for v in evidence.values())
        decisions.append(dict(candidate=candidate,reference=ref,arm=trial,completed=len(games),
                              decision='KEEP' if keep else 'REVERT',evidence=evidence))
        if keep:
            kept.append(candidate)
    return kept,decisions
