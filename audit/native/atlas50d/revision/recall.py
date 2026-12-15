"""Replay every eligible receiver in 500 recorded decisions, 125 decisions per game."""
from collections import Counter
from random import Random
import gzip
import json
from math import dist
from pathlib import Path
from native.rulebook.ball_material import launch_for
from native.prism_registry import forecast_factor
from audit.native.soak.run import match_inputs

ROOT=Path(__file__).parent

def sample():
    _,teams=match_inputs("FINAL4_K10_PC8")
    gains={player.source_id:forecast_factor(dict(player.values)['instinct'])
           for team in teams.values() for player in team.athletes}
    rng=Random(350)
    for seed in range(1,5):
        decisions=[]
        with gzip.open(ROOT/f'PC8/{seed}.choices.gz') as src:
            for raw in src:
                ms,who,play,*_,menus,r=json.loads(raw)
                if not r or not r.get('search'):
                    continue
                targets={t:(x,y) for t,x,y,*_ in r['target_xy']}
                eligible=[pid for pid,age,d,speed,margin,failed in r['targets']
                          if 0<=age<=r['max_age'] and pid not in r['frozen'] and 'zone' not in failed]
                if not eligible:
                    continue
                # Show both forecast extremes. Reconstruct the exact projected
                # location from the actor’s own Instinct, never the receiver’s
                # attributes or a future outcome.
                rng.choice(eligible)  # reproduce the initial random audit's decision sample
                rows=[]
                gain=gains[who.split(':',1)[1]]
                eligible=[pid for pid,age,*rest in r['targets']
                          if 0<=age<=r['max_age'] and pid not in r['frozen']]
                zone=0 if r['sign']==1 else 100
                xy={t:(x,y,vx,vy) for t,x,y,vx,vy in r['target_xy']}
                for pid in eligible:
                    age=next(a for t,a,*_ in r['targets'] if t==pid)/1000
                    x,y,vx,vy=xy[pid]
                    envelope=[tuple(max(0,min(100,a+u*age*f)) for a,u in ((x,vx),(y,vy))) for f in (.75,1.)]
                    aim=next((a for t,a,_ in r['search'] if t==pid),None)
                    offered=any(o[1:3]==['pass',pid] for stage,_,opts in menus if stage=='carrier' for o in opts)
                    projected=tuple(max(0,min(100,a+u*age*gain)) for a,u in ((x,vx),(y,vy)))
                    if not aim:
                        aim=projected
                    zone_block=dist(r['pos'],(zone,50))>=20 and dist(projected,(zone,50))<20
                    rows.append((seed,ms,who,pid,offered,r['pos'],aim,r['height']*.62,r['capacity'],r['material'],zone_block,envelope))
                decisions.append(rows)
        for rows in rng.sample(decisions,125):
            yield from rows

def main():
    counts=Counter()
    with (ROOT/'recall-all.jsonl').open('w') as out:
        for row in sample():
            *_,offered,pos,aim,h,cap,material,zone_block,envelope=row
            if zone_block and not offered:
                print(json.dumps([*row,'zone']),file=out)
                counts['zone']+=1
                continue
            # Motor-compatible low arcs. Stop at first witness. Vary elevation
            # through received height. No inference of infeasibility on a miss.
            witness=next(((s,z) for z in (1.6,1.4,1.8,1.2,2.)
                         for s in (cap*j/16 for j in range(16,0,-1))
                         if launch_for((*pos,h),(*aim,z),s,material)),None)
            print(json.dumps([*row,witness]),file=out)
            counts['offered' if offered and witness else 'excluded' if witness else 'unresolved']+=1
    print(dict(counts))

if __name__=='__main__':
    main()
