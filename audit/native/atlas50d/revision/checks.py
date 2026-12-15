"""Offline audit of coordination, feedback and the motor envelope."""
from math import sqrt
from collections import Counter
from .report import ROOT,load,table,q,rate,counts,json,gzip
from native.rulebook import ball_material as bm
from native.rulebook.fatigue_rotation import PHYSICAL_LOSS
from native.roster import max_throw_speed


def envelope():
    # Unbounded test lane. This measures the pitch bracket only. No out-of-field
    # option is sent to a game. The official field diagonal is 100*sqrt(2).
    material=json.loads((ROOT/'recall-all.jsonl').read_text().splitlines()[0])[9]
    rows=[]
    def distance(speed):
        def can(d):
            return bm.launch_for((0,0,1.6),(d,0,1.6),speed,material) is not None
        lo,hi=3.,speed**2/9.81+1
        for _ in range(16):
            mid=(lo+hi)/2
            if can(mid):
                lo=mid
            else:
                hi=mid
        return can(37),lo
    for power in (.40,.70,1.):
        ds=[]
        for reserve in (1.,0.):
            speed=max_throw_speed(power)*(1-PHYSICAL_LOSS*(1-reserve))
            ok,d=distance(speed)
            rows.append((power,reserve,round(speed,3),ok,round(d,1),d>100*sqrt(2)))
            ds.append(d)
        assert ds[0]>ds[1]
    print('## Motor envelope check')
    print('Equal release and catch heights of 1.6 m. Maximum refers to an unbounded test lane and the motor pitch bracket. No game uses off-field targets.')
    table('Throw power/Reserve/Speed cap/37 m/Bracket extent m/Beyond diagonal',rows)


def review():
    rows=[]
    for arm in ('PC7','PC8','EB7'):
        for seed in range(1,3 if arm=='EB7' else 5):
            failures=Counter()
            speed=[]
            exposure=[]
            grace=[]
            decisions=wins=trials=no_solution=duplicate=0
            with gzip.open(ROOT/arm/f'{seed}.choices.gz') as stream:
                for raw in stream:
                    if b'"carrier",' not in raw:
                        continue
                    row=json.loads(raw)
                    menus,r=row[-2:]
                    if not r:
                        continue
                    for stage,label,opts in menus:
                        if stage!='carrier':
                            continue
                        keys=[(o[1],o[2]) for o in opts if o[1] in ('pass','handoff')]
                        duplicate+=len(keys)-len(set(keys))
                    for pid,age,d,nominal,margin,flags in r['targets']:
                        failures.update(flags)
                    for pid,aim,candidates in r.get('search') or ():
                        if pid!='goal':
                            trials+=len(candidates)
                            no_solution+=sum(len(z)==2 for z in candidates)
                    if row[3]=='pass':
                        speed.append(row[6]/r['capacity'])
                    card=r.get('card')
                    if card and card.get('preferred'):
                        decisions+=1
                        wins+=card['branch']=='ordinary'
                        exposure.append(card['bonus'])
                        if card['ttc'] is not None:
                            grace.append(card['ttc']-card['release_s'])
            rows.append((arm,seed,duplicate,trials,no_solution,q(speed),wins,decisions,q(exposure),q(grace),counts(failures.elements())))
    print('## Decision diagnostics')
    print('Duplicates count repeated (family, receiver) pairs in a carrier menu. The final column counts legacy screens independently on delivered capture tracks before projection. A dash denotes unavailable. Times are in seconds. Percentiles are P10, P50 and P90.\n')
    table('Config/Seed/Duplicates/Search trials/Nonconvergent/Pass speed share/Ordinary wins/Preferences/Premium/TTC minus release/Raw comparison flags',rows)


if __name__=='__main__':
    from .report import emit
    def main():
        envelope()
        review()
    emit(main)
