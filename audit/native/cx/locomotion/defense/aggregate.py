"""Summarize paired trials with equal weights. Only the standard library is needed."""
import csv, os
from statistics import mean
os.chdir(os.path.dirname(os.path.abspath(__file__)))
with open("results/defense_pairs.csv") as f:
    pairs=[{k:float(v) if k!='drill' else v for k,v in r.items()} for r in csv.DictReader(f)]
with open("results/paired_report.txt","w") as out:
    def report(*a):print(*a,file=out)
    report("Reader -> Cover, mean of per-run values. Distances in metres. Band is 0.60–2.00 m.")
    for group in ['all','release','return','bend','glance']:
        data=[r for r in pairs if group=='all' or group==r['drill']]
        report(group,'below 0.60 m, Reader / Cover',*[sum(r[k+'_min']<.6 for r in data) for k in ['reader','cover']])
        for g,rows in [('all',data),('both clear',[r for r in data if min(r['cover_min'],r['reader_min'])>=.60])]:
            if not rows:continue
            report(' ',g,len(rows),'smaller mean',sum(r['cover_mean']<r['reader_mean'] for r in rows),'smaller final',sum(r['cover_end']<r['reader_end'] for r in rows))
            for metric in ['mean','end','band']:
                report('   ',metric,*[round(mean(r[k+'_'+metric] for r in rows),4) for k in ['reader','cover']])
    for drill in ('release','return','bend','glance'):
        ref=[r for r in pairs if r['drill']==drill and r['runner_foot']==-1]
        for k in ('reader_mean','cover_mean'):
            if len({r[k] for r in ref if r['depth_m']==ref[0]['depth_m'] and r['width_m']==ref[0]['width_m']})!=3:
                raise RuntimeError('Unresponsive rating sweep '+drill+' '+k)
