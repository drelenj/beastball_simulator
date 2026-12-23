"""Run after h7_run.sh. See audit/native/cx/h7/CHECKPOINT.md for labels."""
import csv
import json
from statistics import mean,median,stdev
import sys
from zipfile import ZipFile,ZIP_DEFLATED,ZipInfo

from h7 import w,out,rows,archive

sys.path.insert(0,str(out.resolve().parents[3]/'engine/tests/decision'))
from export_play import encode

def sample(drill):
    tag='release'
    folder=w/tag/(drill+'320000')
    d=list(rows(tag,drill,320000))
    assert len(d)==(72 if drill=='pl' else 144)
    # Alternate PL2 counts are intrinsic to the exercise schedule.
    def group(r):
        return r['route'] if drill=='pl' else 1+(int(r['seed'])-1)%2
    name='PL1' if drill=='pl' else 'PL2'
    with ZipFile(out/(name+'.zip'),'w') as z:
        for i in sorted(set(map(group,d))):
            subset=[r for r in d if group(r)==i]
            picks=[]
            for result in [1,0]:
                batch=[r for r in subset if r['ok']==result]
                for r in batch:
                    if r['gap'] not in {s['gap'] for s in picks}:
                        picks.append(r)
                    if sum(s['ok']==result for s in picks)==2:break
                picks+=[r for r in batch if r not in picks][:2-sum(s['ok']==result for s in picks)]
            picks+=[r for r in subset if r not in picks][:4-len(picks)]
            assert {p['ok'] for p in picks}=={0,1}
            for r in picks:
                n=2 if drill=='pl' else i*2+1
                seed=int(r['seed'])
                game=encode(folder/'clips',seed,0,n,name)
                game['source'].update(config='CX-H7 '+name, outcome=r['end'],
                                      gap_m=r['gap'], route=r['route'])
                frames=game['trace']
                assert len(frames[0]['players'])==n
                for pid in frames[0]['players']:
                    assert all('gaze' in f['players'][pid] for f in frames)
                    assert any(f['players'][pid]['intent']['decisions'] for f in frames)
                info=ZipInfo(f"{name}-{seed}-{r['end']}.json")
                z.writestr(info,json.dumps(game,allow_nan=False,separators=(',',':')),
                           compress_type=ZIP_DEFLATED,compresslevel=9)
        print(name,z.namelist())

def grid():
    tags='base servo path warning gait slot final release control'.split()
    with (out/'sequence.csv').open('w',newline='') as file:
        result=csv.writer(file,lineterminator='\n')
        result.writerow('build route gap_m starts target other loose believed_pct release_ms_median launch_mps_median'.split())
        for tag in tags:
            data=list(rows(tag,'pl'))
            assert len(data)==288 and len({r['seed'] for r in data})==288
            if tag=='base': baseline={r['seed']:r['ok'] for r in data}
            for i in ['all',0,1,2,'moving']:
                for gap in ['all',5,10,15,20]:
                    cell=[r for r in data if (r['route']==i or i=='all' or
                        (i=='moving' and r['route'])) and gap in ('all',r['gap'])]
                    assert all(r['passes']==1 and r['end'] in ['other','target','loose'] for r in cell)
                    result.writerow([tag,i,gap,len(cell),sum(r['ok'] for r in cell),
                        sum(r['end']=='other' for r in cell),sum(r['end']=='loose' for r in cell),
                        round(mean(r['belief'] for r in cell)*100,3),
                        median(r['release_ms'] for r in cell),round(median(r['launch_mps'] for r in cell),3)])
                if i=='moving':
                    dif=[r['ok']-baseline[r['seed']] for r in data if r['route']]
                    ci=1.96*stdev(dif)/len(dif)**.5
                    print(tag,dif.count(1),dif.count(-1),*[round(100*x,2) for x in (mean(dif),mean(dif)-ci,mean(dif)+ci)])
    archive('release','paired_final','pl')
    with (out/'pairing.csv').open('w',newline='') as f:
        result=csv.writer(f,lineterminator='\n')
        result.writerow(['seed','gap','route']+tags)
        data={t:{int(r['seed']):r for r in rows(t,'pl')} for t in tags}
        for seed,r in sorted(data['base'].items()):
            result.writerow([seed,int(r['gap']),int(r['route'])]+[data[t][seed]['end'] for t in tags])

def misses():
    fields='seed gap route arc first class clean_ms actual_ms meet_ms mx my mz alt_arc alt_speed alt_x alt_y alt_z alt_ms alt_spare_ms rx ry speed trunk_rad release_ms signal delivery notice_ms launch_mps turn_ms paired_first_ms arrival_ms usable_ms fx fy aim_x aim_y aim_z aim_ms floor_x floor_y ball_x ball_y ball_z man_x man_y lead_m throw_m off_aim_m'.split()
    with (out/'misses.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fields,lineterminator='\n')
        writer.writeheader()
        data=list(rows('base','prior'))
        assert len(data)==288 and sum(r['ok'] for r in data)==133
        for r in data:
            if r['ok']: continue
            writer.writerow({k:round(r[k],4) if isinstance(r[k],float) else r[k] for k in fields})

if __name__=='__main__':
    for item in sys.argv[2:]:
        if item=='grid': grid()
        elif item=='misses': misses()
        elif item in ('pl','pl2'): sample(item)
        else: raise ValueError(item)
