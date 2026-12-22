"""Archive matched H4 possession outcomes, keeping observational thresholds out of the engine."""
import csv
import sys
from collections import Counter
from pathlib import Path
from statistics import median
import shutil

out=Path('audit/native/cx/h4')
def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))

def summary(folder):
    p=read(folder/'pursuit.csv')
    d=read(folder/'drill.csv')
    def total(k):
        return sum(float(x[k]) for x in p)
    def middle(k):
        return round(median(float(x[k]) for x in p),3)
    def reason(r):
        if r['end']!='boundary':
            return r['end']
        return 'side' if not 0<=float(r['y'])<=70 else 'line'
    ends=Counter(map(reason,p))
    print(folder.name,len(p),dict(ends),'far exits',sum(reason(x)=='line' and float(x['exit_gap'])>5 for x in p))
    print('gap,relative,range,release,wrap,holds,two,commit,success,straight,turn',
          middle('min_m'),middle('relative_mps'),round(total('range_ms')/len(p),2),
          round(total('released_ms')/max(1,total('range_ms')),4),
          round(total('wrap_ms')/max(1,total('released_ms')),4),
          int(total('held')),int(total('two')),sum(int(x['committed']) for x in d),
          sum(int(x['tackle'])*int(x['committed']) for x in d),
          round(total('sum_brake')/max(1,total('brakes')),2),round(total('sum_turn')/max(1,total('turns')),2))
    assert len(p)==len(d)==84
    target=out/folder.name
    target.mkdir(exist_ok=True,parents=True)
    if target.resolve()!=folder.resolve():
        for name in ('drill','pursuit'):
            shutil.copyfile(folder/(name+'.csv'),target/(name+'.csv'))
if __name__=='__main__':
    for name in sys.argv[1:]:
        summary(Path(name))
