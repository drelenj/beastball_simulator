"""Independent, non-short-circuit release search at the sampled decisions."""
from collections import Counter
from .recall import ROOT,launch_for,gzip,json,match_inputs

def main():
    _,teams=match_inputs('FINAL4_K10_PC8')
    roles={a.source_id:a.role for t in teams.values() for a in t.athletes}
    decisions=set()
    counts=Counter()
    def check(key,family,who,pos,h,aim,cap,material,offered,zs):
        # Multiple catch heights or legal central goal-plane heights per speed.
        valid=0
        for part in (4,5,6,7,8):
            for z in zs:
                valid+=launch_for((*pos,h),(*aim,z),cap*part/8,material) is not None
        counts[family,'verified' if valid else 'nonconvergent']+=1
        counts[family,'false exclusions']+=int(bool(valid) and not offered)
        print(json.dumps([key,family,who,offered,valid]),file=out)
    with (ROOT/'dense.jsonl').open('w') as out:
        for raw in (ROOT/'recall-all.jsonl').read_text().splitlines():
            seed,ms,who,pid,offered,pos,aim,h,cap,material,zone,envelope,witness=json.loads(raw)
            key=(seed,ms,who)
            decisions.add(key)
            if witness!='zone':
                check(key,'pass',pid,pos,h,aim,cap,material,offered,(1.4,1.6,1.8))
        assert len(decisions)==500
        for seed in range(1,5):
            with gzip.open(ROOT/f'PC8/{seed}.choices.gz') as src:
                for raw in src:
                    ms,who,_,*_,menus,r=json.loads(raw)
                    key=(seed,ms,who)
                    if key not in decisions:
                        continue
                    role=roles[who.split(':',1)[1]]
                    if role!='field':
                        counts['role',role]+=1
                        continue
                    offered=any(o[1]=='shoot' for stage,_,opts in menus if stage=='carrier' for o in opts)
                    check(key,'shot','goal',r['pos'],r['height']*.62,
                          (100 if r['sign']==1 else 0,50),r['capacity'],r['material'],offered,(.6,1.,1.4,1.8,2.2))
    for k,v in sorted(counts.items()):
        print(*k,v)

if __name__=='__main__':
    main()
