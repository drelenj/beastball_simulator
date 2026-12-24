"""Generate the paired CX-H8 review tables. See CHECKPOINT.md for builds."""
import subprocess
from h8 import Counter, csv, data, cell, math, mean, median, out, records, root, stdev

out.mkdir(parents=True,exist_ok=True)
routes = ('standing','free','called')
arcs = ('direct','loft','bounce')

def save(name, cols, rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(cols.split())
        for row in rows:
            assert len(row)==len(cols.split()), row
            writer.writerow(round(v,6) if isinstance(v,float) else v for v in row)

def load(tag):
    a=data(tag,'gate')
    assert len(a)==288
    return a

def long(x):
    return x['gap']>=15 and x['route']!=0

def compare(label, before, after):
    assert [x['seed'] for x in before]==[x['seed'] for x in after]
    delta=[y['ok']-x['ok'] for x,y in zip(before,after)]
    half=1.96*stdev(delta)/math.sqrt(len(delta))
    return [label,len(delta),sum(x['ok'] for x in before),sum(x['ok'] for x in after),
            delta.count(1),delta.count(-1),100*mean(delta),100*(mean(delta)-half),100*(mean(delta)+half)]

def mate(x):
    return next(e for e in x['events'] if e['ms']==x['decision'] and e['control'] and e['family']==1)

def pl1():
    base,rx,final=map(load,['review','rx','final'])
    # Establish equal initial conditions and launch before attributing a change to reception.
    for a,b in zip(base,rx):
        for key in 'seed gap route release_ms speed trunk_rad rx ry aim_x aim_y aim_z flight_s delivery'.split():
            assert a[key]==b[key],(key,a['seed'])
    files=list((root/'review').glob('gate*/paired.csv'))
    assert len(files)==4
    for p in files:
        def initial(f):
            return [tuple(row[:10]) for row in list(csv.reader(f.open()))[1:]]
        assert initial(p)==initial(root/'rx'/p.parent.name/p.name)
    banks={'H7':base,'receiver':rx,'H8':final}
    changes=[compare('other_PL1',[x for x in base if not long(x)],[x for x in final if not long(x)])]
    table=[]
    options=[]
    probes=list(dict.fromkeys((x['z'],x['aim_z']) for a in (base,final) for x in filter(long,a)))
    raw=subprocess.run([root/'envelope','engine/rules/section13.txt'],
                       input=''.join(f'{z} {h} 0.70\n' for z,h in probes),
                       text=True,capture_output=True,check=True)
    envelope=dict(zip(probes,map(float,raw.stdout.split()),strict=True))
    for label,tag,arm in [('H7','arm85',.85),('H7','arm100',1.),('H8','final85',.85),('H8','final100',1.)]:
        banks[label+'_'+str(arm)]=load(tag)
    for key,a in banks.items():
        label,_,power=key.partition('_')
        p=float(power or '.70')
        for r in range(3):
            for g in [5,10,15,20,-1]:
                z=cell(a,r,g)
                assert len(z)==(96 if g==-1 else 24)
                table.append([label,p,routes[r],g if g!=-1 else 'all',len(z),sum(x['ok'] for x in z),
                        mean(x['belief'] for x in z),mean(x['flight_ms'] for x in z)/1000,
                        mean(x['flight_s'] for x in z),mean(x['distance'] for x in z),
                        mean(x['launch_mps'] for x in z),
                        *[sum(x['arc']==j for x in z) for j in range(3)],
                        sum(x['delivery']<0 for x in z)])
        b=final if label=='H8' and power else base
        changes.append(compare(('H8' if b is final else 'H7')+'_vs_'+key,list(filter(long,b)),list(filter(long,a))))
        if key not in ('H7','H8'): continue
        for x in filter(long,a):
            e=mate(x)
            options.append([key,x['seed'],routes[int(x['route'])],x['gap'],arcs[int(x['arc'])],x['distance'],
                         x['launch_mps'],envelope[x['z'],x['aim_z']],e['aim_m'],e['cap'],e['effort'],e['call_s'] or x['flight_s'],x['belief'],x['ok'],x['signal'],x['delivery'],
                         e['choice_ep'],*[e[k] if e['shorter_m']>0 else '' for k in ('shorter_m','shorter_ep','shorter_p')]])
    save('power','build power route start_m n caught mean_belief release_to_result_s planned_s aim_m speed_mps direct loft bounce unheard',table)
    changes=[r for r in changes if r[0]!="H7_vs_H7"]
    save('effects','contrast n baseline_catches variant_catches gained lost delta_pp low95_pp high95_pp',changes)
    save('alternatives','build seed route start_m arc aim_m release_mps standing_range_m chosen_from_body_m technique_cap_mps request_share meeting_s forecast caught signal_ms heard_ms ep shorter_m shorter_ep shorter_forecast',options)
    for row in changes:print(row)
    for row in table:
        if row[1]==.7 and row[3]=='all':print(row)

def diagnosis():
    trace=[]
    result=[]
    for tag,label in [('review','H7'),('final','H8')]:
        a=data(tag,'dev')
        for x in a:
            if x['seed'] in (320012,320060,320072,330009):
                for e in x['events']:
                    if e['id']=='A:00' and e['ms']>=x['release_ms']:
                        trace.append([label,x['seed'],x['release_ms'],x['delivery'],x['first'],x['end'],
                            *[e[k] for k in 'ms family chosen_s x y z falls prior_ms prior_z shoulder_s shoulder_z'.split()]])
        for idx,subset in [('diagnosis',a),('paired',load(tag))]:
            for desc,f in [('long',long),('direct_running_10_15',lambda x:x['route'] and x['gap'] in [10,15] and x['arc']==0)]:
                z=list(filter(f,subset))
                low=skip=alternating=0
                for x in z:
                    rs=[e for e in x['events'] if e['id']=='A:00' and e['ms']>=x['release_ms'] and e['family']==21]
                    low+=any(e['z']<=.3 for e in rs)
                    skip+=any(e['z']<=.3 and 0<e['shoulder_s']<e['chosen_s'] for e in rs)
                    legs=[e['chosen_s']>e['falls'] for e in rs if e['falls']>0 and
                           (x['bounce_ms']<0 or e['ms']<x['release_ms']+x['bounce_ms'])]
                    alternating+=any(a!=b for a,b in zip(legs,legs[1:]))
                counts=Counter(x['first'] for x in z if not x['ok'])
                result.append([label,idx,desc,len(z),sum(x['ok'] for x in z),low,skip,alternating,
                    sum(x['delivery']<0 for x in z),counts['hand'],counts['none'],*[counts[i] for i in range(10)]])
    save('appointments','build seed release_ms heard_ms first result time_ms family meeting_in_s x y z floor_in_s previous_motor_ms previous_z shoulder_in_s shoulder_z',trace)
    save('diagnosis','build sample subset n caught low earlier_shoulder leg_switch no_delivery hand_miss untouched head neck chest abdomen hips upper_arm forearm thigh shin foot',result)
    for row in result: print(row)

def summary(tag,group):
    return [r for p in sorted((root/tag).glob(group+'[0-9]*/plays.csv')) for r in records(p)]

def regression():
    table=[]
    for run in ['lead','cal','TL1','T2','TL2S','solo','fresh','newTL1','newT2','newTL2S','dev','pl2','live']:
        for label,tag in [('H7','sample' if run=='live' else 'base'),('H8','final')]:
            if tag=='final' and run in ['lead','TL1','T2','TL2S']:continue
            a=summary(tag,run)
            assert len(a)==dict(lead=288,cal=960,TL1=336,T2=360,TL2S=336,solo=400,
                fresh=960,newTL1=336,newT2=360,newTL2S=336,dev=144,pl2=288,live=48)[run],run
            for d in ([1,2] if run=='pl2' else [0]):
                z=[x for x in a if not d or x['seed']%2==d%2]
                ends=Counter(x['end'] for x in z)
                cats='goal target other loose intercept out boundary tackle ground drive_clock'.split()
                assert set(ends)<=set(cats),ends
                table.append([label,run+('_'+str(d) if d else ''),len(z),sum(x['passes']>0 for x in z),
                              sum(x['shots']>0 for x in z),*[ends[k] for k in cats]])
    for run in ['newTL1','newTL2S','newT2','solo']:
        h7,h8=(summary(tag,run) for tag in ['base','final'])
        print(run,'changed rows',sum(a!=b for a,b in zip(h7,h8)),
              'endings',sum(a['end']!=b['end'] for a,b in zip(h7,h8)))
    save('endings','build sample starts passing shooting '+' '.join(cats),table)
    for row in table:print(row)
    bench=[]
    for fix in ['base','front']:
        for build,tag in [('H7','basebin'),('H8','final-bin')]:
            times=[]
            for i in range(1,4):
                with (root/f'{tag}-{fix}-{i}.csv').open() as f:r=next(csv.DictReader(f))
                times.append(float(r['cpu_s']))
            bench.append([fix,build,r['seconds'],r['decisions'],*times,median(times)])
    save('cpu','fixture build simulated_seconds decisions cpu1_s cpu2_s cpu3_s median_s',bench)
    print(bench)

if __name__=='__main__':
    pl1()
    diagnosis()
    regression()
