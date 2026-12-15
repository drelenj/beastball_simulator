"""Check each repeated game before updating the two K10 references."""
import gzip,json
from .report import ROOT,KEYS,load

def main():
    path=ROOT.parents[1]/'soak/identities-k10.json'
    pins=json.loads(path.read_text())
    for arm,dest,n in [('PC8','serial',4),('EB7','adaptive',2)]:
        for i in range(1,n+1):
            a=load(arm,i)
            with gzip.open(ROOT/dest/f'games/ga-s0{i}.json.gz') as f:
                b=json.load(f)
            for k in (*KEYS,'status','invariants','play_calls','box_score'):
                assert a[k]==b[k],(arm,i,k)
            print(a['config'],i,'MATCH',*(a[k] for k in KEYS))
            if i==1:
                target=pins[a['config']]
                target.update({k:a[k] for k in KEYS})
    path.write_text(json.dumps(pins,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    main()
