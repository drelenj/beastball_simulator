"""Run from repo root with path to cx_abilities output. Optional second
argument contains the two extracted H16B execution artifact trees."""
from pathlib import Path
import sys, csv, math, gzip, statistics as st
from collections import Counter, defaultdict

out = Path('audit/native/cx/h16b')
out.mkdir(exist_ok=True,parents=True)
raw = Path(sys.argv[1])

def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def write(name, header, rows):
    with (out/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for row in rows:
            w.writerow([round(x,7) if isinstance(x,float) else x for x in row])

def groups(rows, keys):
    g=defaultdict(list)
    for r in rows:
        g[tuple(r[k] for k in keys.split())].append(r)
    return g

def ok(r):
    return r['result'] in ('hit','secured')

def describe(a):
    return ' '.join('%s=%d'%x for x in sorted(Counter(r['result'] for r in a).items()))

def mean(a):
    return st.mean(a) if a else ''

def maps():
    rows=read(raw/'maps.csv')
    extra=read(raw/'pickup.csv')
    for r in extra:
        r['map']='scheduled'
    rows.extend(extra)
    (out/'pickup.csv.gz').write_bytes(gzip.compress((raw/'pickup.csv').read_bytes(),mtime=0))
    clean=[r for r in rows if r['perfect']=='1']
    assert len(rows)==9*len(clean)
    for f in ('bend.csv','exact.txt','pickup.txt'):
        (out/f).write_bytes((raw/f).read_bytes())
    (out/'maps.csv.gz').write_bytes(gzip.compress((raw/'maps.csv').read_bytes(),mtime=0))
    def trial(r):
        return r['rating']==('ThrowPower' if r['map']=='throw' else 'Catching')
    def short(r):
        return r['map'] in ('scheduled','pickup') and r['form']=='stoop' and float(r['speed'])<=2
    for name,rs,dims in [
        ('ratings',rows,'perfect map form rating value'),
        ('actions',list(filter(trial,rows)),'perfect map form motion leg phase'),
        ('slow',list(filter(short,rows)),'perfect map rating value'),
        ('throws',[r for r in rows if r['map']=='throw'],'perfect motion side speed rating value')]:
        tab=[]
        for key,a in sorted(groups(rs,dims).items()):
            errors=[float(r['error']) for r in a if r['result']!='no_solution']
            tab.append([*key,len(a),sum(map(ok,a)),mean(errors),max(errors,default=''),describe(a)])
        write(name,dims+' n success mean_error_m max_error_m outcomes',tab)
    dims='map form motion z_or_gait side speed leg phase rating'
    # Stronger check than monotone rates. Compare each matched cell
    # separately, including individual stochastic trials.
    inversions=[]
    for key,a in groups(rows,'perfect seed '+dims).items():
        assert len(a)==6
        a.sort(key=lambda r:float(r['value']))
        for x,y in zip(a,a[1:]):
            if ok(x) and not ok(y):
                inversions.append([*key,x['value'],y['value'],y['result'],x['error'],y['error']])
    write('inversions','perfect seed '+dims+' from to failure error_before_m error_after_m',inversions)
    holes=[]
    for kind,axes in [('catch','side z_or_gait speed'),('pickup','speed z_or_gait'),('scheduled','speed z_or_gait'),
                      ('bounce','speed'),('throw','speed')]:
        for axis in axes.split():
            names=[x for x in (dims+' value').split() if x!=axis]
            for key,a in groups([r for r in clean if r['map']==kind],' '.join(names)).items():
                win=[float(r[axis]) for r in a if ok(r)]
                if not win:continue
                for r in a:
                    if not ok(r) and min(win)<float(r[axis])<max(win):
                        holes.append([axis,*[r[k] for k in (dims+' value result posture error relative at').split()],min(win),max(win)])
    write('holes','axis '+dims+' value result posture gap_m relative_m_s at_s first_success last_success',holes)
    p={}
    for line in Path('engine/rules/physical-v2.txt').read_text().splitlines():
        data=line.split('#')[0]
        if '=' in data:
            keys,values=data.split('=')
            p.update(zip(keys.split(),map(float,values.split())))
    errors=[]
    for i in range(5,11):
        r=i/10
        for d in [9,10,20,30,40]:
            sigma=math.radians(p['aim_deg']+p['accuracy_deg']*(1-r))
            b=math.radians(p['bearing_min']+p['bearing_loss']*(1-r))
            depth=d*(p['range_min']+p['range_loss']*(1-r))
            errors.append([r,d,p['throw_a']+r*p['throw_b'],p['catch_base']+r*p['catch_slope'],
                d*math.tan(sigma),d*sigma*math.sqrt(math.pi/2),p['speed_sd']+p['touch_sd']*(1-r),
                p['palm_floor']+p['palm_loss']*(1-r),p['cone_base']+r*p['cone_vision'],
                d*math.tan(b),d*math.tan(p['k_fix']*b),depth,p['k_fix']*depth])
    write('errors','rating range_m arm_m_s v50_m_s direction_sd_m radial_mean_linear_m touch_fraction palm_sd_m half_deg bearing_sd_m fixed_bearing_sd_m range_sd_m fixed_range_sd_m',errors)
    print('holes',Counter((r[1],r[11]) for r in holes),'inversions',Counter((r[0],r[10]) for r in inversions))

def compare(root):
    def load(d,n):
        return [r for f in sorted((root/d).glob('*/'+n+'.csv')) for r in read(f)]
    def keyed(d,n):
        return {r['seed']:r for r in reversed(load(d,n))}
    tests=[];recovery=[]
    for test in 'pl1 cal duo tl t2 pair solo jog real'.split():
        vals=[]
        for bank in ('base','probe'):
            d=bank+'/'+test
            p=keyed(d,'plays')
            if not vals:keys=set(p)
            assert keys and keys==set(p)
            if test in ('jog','real'):
                seen=keyed(d,'caught')
                vals.append([int(seen.get(i,{}).get('outcome')=='target') for i in sorted(keys)])
                for src in ['all','pass_ground']:
                    a=[r for r in load(d,'live16') if src in ('all',r['origin'])]
                    t=[(int(r['recovery_ms'])-int(r['ms']))/1000 for r in a if r['pickup']]
                    recovery.append([test,bank,src,len(a),sum(not r['pickup'] for r in a),sum(r['pickup'].startswith('A') for r in a),sum(r['pickup'].startswith('B') for r in a),st.median(t) if t else '',str(Counter(r['end'] for r in a if not r['pickup']))])
            else:
                hit='goal' if test=='solo' else 'tackle' if test in ('tl','pair','t2') else 'target'
                vals.append([int(p[i]['end']==hit) for i in sorted(keys)])
        delta=[b-a for a,b in zip(*vals)]
        tests.append([test,len(keys),*map(sum,vals),100*st.mean(delta),sum(abs(v) for v in delta)])
    write('regression','test starts H16lead H16B difference_pp discordant',tests)
    write('loose','fixture bank origin events unrecovered attack defence median_s unrecovered_ends',recovery)
    cpu=[]
    for mode in ('base','front'):
        vals=[[float(read(root/f'final-{name}-{mode}-{i}.csv')[0]['cpu_s']) for i in range(1,4)] for name in ('old','new')]
        cpu.append([mode,*vals[0],*vals[1],st.median(vals[1])/st.median(vals[0])])
    write('cost','mode H16lead_1 H16lead_2 H16lead_3 H16B_1 H16B_2 H16B_3 median_ratio',cpu)
    old=read(root/'keeper-old.csv')
    new=read(out/'keeper.csv')
    write('keeper_delta','radius distance speed rating attempts old_hand new_hand old_body new_body old_saves new_saves',
          [[*[b[k] for k in ('radius','distance','speed','rating','attempts')],*[r[k] for k in ('hand_first','body_first','saves') for r in (a,b)]]
           for a,b in zip(old,new,strict=True) if any(a[k]!=b[k] for k in ('hand_first','body_first','saves'))])
if __name__=='__main__':
    if sys.argv[1]!='-':maps()
    if len(sys.argv)>2:compare(Path(sys.argv[2]))

