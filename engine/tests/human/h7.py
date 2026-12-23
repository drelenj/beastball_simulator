"""CX-H7 evidence. Read W/tag/drill<seed offset> produced by h7_run.sh."""
from pathlib import Path
from statistics import mean,median,stdev
from collections import Counter
import csv, gzip, math, sys
w=Path(sys.argv[1])
out=Path("audit/native/cx/h7")

def rows(tag,drill,offset=None):
    for folder in sorted((w/tag).glob(drill+'[0-9]*')):
        if not folder.is_dir(): continue
        # The PL1 series uses pl<offset>, PL2 uses pl2<offset>.
        suffix=folder.name[len(drill):]
        if drill=='pl' and len(suffix)>6: continue
        if offset is not None and suffix!=str(offset): continue
        table={}
        for name in ['plays','path','thrown','sighting','leads','paired']:
            file=folder/(name+'.csv')
            if not file.exists():continue
            with file.open() as f:
                for record in csv.DictReader(f):
                    row=table.setdefault(int(record['seed']),{})
                    for key,x in record.items():
                        if key in row: key=name+'_'+key
                        try:x=float(x)
                        except ValueError:pass
                        row[key]=x
        for row in table.values():
            row['ok']=int(row['end']=='target')
            if 'actual_ms' in row:
                if tag!='base' or drill!='prior':
                    for field in list(row):
                        if field.startswith('alt_'): del row[field]
                row['class']=('caught' if row['ok'] else
                   'available' if row['actual_ms']>=0 else
                   'execution' if row['clean_ms']>=0 else
                   'unsearched' if 'alt_spare_ms' not in row else
                   'choice' if row['alt_spare_ms']>=0 else 'none found')
                row['lead_m']=math.hypot(row['fx']-row['man_x'],row['fy']-row['man_y'])
                row['throw_m']=math.hypot(*(row['err_'+i] for i in 'xyz'))
                row['notice_ms']=row['release_ms']-row['delivery'] if row['delivery']>=0 else ''
            yield row

def archive(tag,name,drill):
    data=list(rows(tag,drill))
    print(tag,drill,len(data),Counter(d['end'] for d in data))
    with gzip.open(out/(name+'.csv.gz'),'wt',newline='') as f:
        fields=list(dict.fromkeys(k for r in data for k in r))
        wr=csv.DictWriter(f,fields)
        wr.writeheader()
        for r in data:
            wr.writerow({k:round(x,5) if isinstance(x,float) else x for k,x in r.items()})
    return data

def summary(data):
    for col in ['route','gap','ok']:
        for k in sorted({r[col] for r in data}):
            a=[r for r in data if r[col]==k]
            m=[r for r in a if not r['ok']]
            print(col,int(k),len(a),sum(r['ok'] for r in a),round(mean(r['belief'] for r in a),3),
                  Counter(r['class'] for r in m),sum(r['off_aim_m']>.162 for r in a),
                  round(median(r['actual_ms'] for r in a)),sum(r['actual_ms']<0 for r in a))

if __name__=='__main__':
    if 'audit' in sys.argv:
        a=archive('base','diagnosis','prior')
        summary(a)
    else:
        for tag in sys.argv[2:]:
            summary(list(rows(tag,'pl')))
