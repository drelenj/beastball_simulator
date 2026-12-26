"""Paired observations. Argument is the directory containing extracted banks."""
import csv,sys,statistics as st
from pathlib import Path
from collections import Counter
root=Path(sys.argv[1])
out=Path('audit/native/cx/h16')
out.mkdir(exist_ok=True)
def load(d,n):
 return [r for f in sorted((root/d).glob('*/'+n+'.csv')) for r in csv.DictReader(f.open())]
def keyed(d,n):
 return {r['seed']:r for r in reversed(load(d,n))}
def write(n,h,rows):
 with (out/(n+'.csv')).open('w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(h.split())
  w.writerows([[round(x,6) if isinstance(x,float) else x for x in r] for r in rows])
def delta(d):
 m=st.mean(d)
 e=1.96*st.stdev(d)/len(d)**.5
 return [m,m-e,m+e]
def approaches(bank):
 first={}
 for r in sorted(load(bank,'arrival'),key=lambda r:(1-int(r['in_step']),float(r['closest_ms'] if int(r['in_step']) else r['gap']))):
  first.setdefault(r['seed'],r)
 return first
def goals(d):
 return {k:int(r['end']=='goal') for k,r in approaches(d).items()}
def compare(base,arms):
 for arm in arms:
  a,b=goals(base),goals(arm)
  assert a.keys()==b.keys() and a
  def catches(d):
   return [r for r in load(d,'spots') if r['event']=='catch' and r['ms']==key[d][r['seed']]['ms']]
  key={d:keyed(d,'caught') for d in (base,arm)}
  assert catches(base)==catches(arm)
  yield [base,arm,len(a),sum(a.values()),sum(b.values()),*delta([b[i]-a[i] for i in a])]
ctrl=list(compare('probe/start',['probe/free','probe/brake','probe/avoid']))
ctrl+=list(compare('front/control',['front/part1','front/part2']))
write('controls','baseline intervention catches goals_before goals_after delta lower upper',ctrl)
banks=['probe/start','probe/avoid','probe/free','probe/brake','base/real','front/control','front/part1','front/part2','front/real']
fields='seed catch_ms carrier id closest_ms gap closing relative angle_rad side reach in_step can_touch touch feet_s avoid aimed family end'.split()
detail=[]
app=[]
for d in banks:
 rows=list(approaches(d).values())
 for r in rows:
  detail.append([d]+[r[k] for k in fields])
 for end in [True,False]:
  sub=[r for r in rows if (r['end']=='goal')==end]
  group=[r for r in sub if int(r['in_step'])]
  app.append([d,'goal' if end else 'other',len(sub),len(group),
              *[sum(int(r[k]) for r in group) for k in 'can_touch touch aimed avoid'.split()],
              *[st.median(float(r[k]) for r in group) for k in 'closing relative gap angle_rad'.split()]])
write('first','bank '+' '.join(fields),detail)
write('approaches','bank result n arrived within_reach contact aimed avoided median_closing median_relative median_gap median_angle',app)
def receptions(d):
 throws=load(d,'thrown')
 seen={}
 for r in throws:
  r['caught']=0
  seen.setdefault(r['seed'],[]).append(r)
 for c in load(d,'caught'):
  prev=[r for r in seen[c['seed']] if int(r['ms'])<=int(c['ms'])]
  assert prev
  prev[-1]['caught']=1
 return throws
reg=[]
for test in 'pl1 cal duo tl t2 pair solo jog real'.split():
 vals=[]
 for version in ('base','front'):
  bank=version+'/'+test
  p=keyed(bank,'plays')
  if version=='base':keys=set(p)
  else:assert keys==set(p)
  if test in ('jog','real'):
   v={k:int(r['outcome']=='target') for k,r in keyed(bank,'caught').items()}
   vals.append([v.get(i,0) for i in sorted(keys)])
  else:
   hit='goal' if test=='solo' else 'tackle' if test in ('tl','pair','t2') else 'target'
   vals.append([int(p[i]['end']==hit) for i in sorted(keys)])
 reg.append([test,len(keys),*map(sum,vals),*delta([b-a for a,b in zip(*vals)])])
write('regression','test n base front delta lower upper',reg)
cards=[]
forecast=[]
choice=[]
post=[]
for d in ['base/real','base/snap','front/control','front/part1','front/part2','front/real','base/jog','front/jog']:
 p=keyed(d,'plays')
 v=keyed(d,'value')
 t=receptions(d)
 c=keyed(d,'caught')
 assert len(p)==len(v)==288
 for i in ['all','0','1','2','3']:
  keys={k for k in v if i=='all' or v[k]['card']==i}
  filtered=[r for r in t if r['seed'] in keys]
  rows=[v[k] for k in keys]
  cards.append([d,i,len(keys),len(filtered),sum(r['caught'] for r in filtered),len(keys&c.keys()),
                sum(v[k]['ending']=='goal' for k in keys&c.keys()),
                *[sum(int(r[h]) for r in rows) for h in ['run','sack']],
                st.mean(float(r['ep']) for r in rows),
                *[sum(r['ending']==z for r in rows) for z in 'goal tackle ground boundary change drive_clock loose strip'.split()]])
  for band in (range(-1,10) if i=='all' else [-1]):
   rr=[r for r in filtered if band==-1 or min(int(10*float(r['belief'])),9)==band]
   if rr:
    f=st.mean(float(r['belief']) for r in rr)
    b=st.mean(r['caught'] for r in rr)
    forecast.append([d,i,band,len(rr),f,b,f-b])
 if 'jog' in d: continue
 post.append([d,len(c),sum(v[k]['ending']=='goal' for k in c),sum(int(p[k]['passes'])>1 for k in c),
              st.mean(float(v[k]['ep']) for k in c)])
 for mode in ['first','all']:
  rr=[r for r in load(d,'second') if r['keep']!='-100' or r['ahead']!='-100' or r['behind']!='-100' or r['cut']!='-100']
  if mode=='first':rr=list({r['seed']:r for r in reversed(rr)}.values())
  for j,kind in enumerate(['keep_or_other','cut','ahead','behind']):
   a=[r for r in rr if int(r['choice'])==j]
   choice.append([d,mode,kind,len(a),len(rr),st.mean(float(r['ep']) for r in a) if a else '',
                 st.mean(float(v[r['seed']]['ep']) for r in a) if a else ''])
write('cards','bank card starts throws team_catches starts_caught goals_after run sack ep goal tackle ground boundary change clock loose strip',cards)
write('forecast','bank card decile n belief caught gap',forecast)
write('post','bank starts goals second_pass end_ep',post)
write('options','bank sample action chosen decisions predicted_ep final_ep',choice)
a,b=[keyed(d,'value') for d in ('front/control','front/part2')]
write('returns','n base_ep support_ep delta lower upper',[[len(ca:=keyed('front/control','caught')),*[st.mean(float(x[k]['ep']) for k in ca) for x in [a,b]],*delta([float(b[k]['ep'])-float(a[k]['ep']) for k in ca])]])
data=[]
for d in ['initial/real','front/real','front/jog']:
 for r in load(d,'live16'):
  assert r['pickup'] or r['end'] in ('goal','boundary','drive_clock'), r
  assert r['end']!='change' or int(r['direct_ms'])==500
  data.append([d,*r.values()])
write('loose','bank seed ms origin pickup recovery_ms end_ms end holder direct_ms split_ep final_ep',data)
cpu=[]
for group in ['base','front']:
 for v in ['old','new']:
  times=[float(next(csv.DictReader((root/f'final-{v}-{group}-{i}.csv').open()))['cpu_s']) for i in range(1,4)]
  cpu.append([group,v,*times,st.median(times)])
write('cpu','fixture version a b c median',cpu)
def median(a):return st.median(a) if a else ''
def mean(a):return st.mean(a) if a else ''
seq=[]
for test in ['initial/real','front/real','front/jog']:
 for cause in ['all','pass_ground','pass_body','pass_hand','strip']:
  a=[r for r in load(test,'live16') if cause in ('all',r['origin'])]
  if not a:continue
  for who in ['any','A','B','none']:
   g=[r for r in a if who in ('any',r['pickup'][:1] or 'none')]
   if not g:continue
   t=[(int(r['recovery_ms'])-int(r['ms']))/1000 for r in g if r['pickup']]
   seq.append([test,cause,who,len(g),mean(t),median(t),max(t,default=''),
               *[sum(r['end']==z for r in g) for z in 'goal tackle ground change boundary drive_clock'.split()],
               mean([float(r['split']) for r in g]),mean([float(r['ep']) for r in g])])
write('recovery','bank cause team n mean_s median_s max_s goal tackle ground change boundary clock split final',seq)
side=[]
for d in ['front/control','front/part1','front/part2','front/real']:
 by={}
 for r in load(d,'arrival'):
  if int(r['in_step']):by.setdefault(r['seed'],[]).append(r)
 # Independent closest approaches, not necessarily simultaneous.
 multi=[sorted(group,key=lambda r:int(r['closest_ms']))[:2] for group in by.values() if len(group)>=2]
 side.append([d,len(goals(d)),len(by),len(multi),sum(float(x['side'])*float(y['side'])<0 for x,y in multi),
              median([int(y['closest_ms'])-int(x['closest_ms']) for x,y in multi])])
write('angles','bank catches approached multiple opposite median_lag_ms',side)
# Diagnostic breakdown of first arrivals. A miss with no committed partner
# differs from a wrap that connected but did not retain the grip.
causes=[]
for d in banks:
 f=approaches(d)
 for outcome in ['goal','other']:
  g=[r for r in f.values() if (r['end']=='goal')==(outcome=='goal')]
  modes=Counter('no_step' if not int(r['in_step']) else
                'other_target' if not int(r['aimed']) else
                'mark' if r['family']=='12' else
                'zone' if r['family']=='17' else
                'finish' if r['family']=='19' else
                'close' if r['family'] in ('11','15','18') else 'other' for r in g)
  causes.append([d,outcome,len(g),*[modes[x] for x in ['no_step','other_target','mark','zone','finish','close','other']]])
write('entry','bank result n no_step other_target mark zone finish close other',causes)
avail=[]
for d in ['base/real','front/control','front/part1','front/part2','front/real']:
 v=keyed(d,'value')
 rr=load(d,'second')
 for j,kind in enumerate(['keep','cut','ahead','behind']):
  g=[r for r in rr if float(r[kind])>-100]
  avail.append([d,kind,len(g),len(set(r['seed'] for r in g)),
                mean([float(r[kind]) for r in g]),sum(r['choice']==str(j) for r in g)])
write('available','bank option offered_decisions starts mean_best_ep chosen',avail)
# Which matched controls actually moved? Each event occurs only once per play.
pairs=[]
for variant in ['part1','part2']:
 ca=approaches('front/control')
 cb=approaches('front/'+variant)
 va=keyed('front/control','value')
 vb=keyed('front/'+variant,'value')
 for i,r in ca.items():
  z=cb[i]
  pairs.append([i,variant,r['carrier'],r['catch_ms'],r['end'],z['end'],va[i]['ep'],vb[i]['ep'],
                *[row[k] for row in (r,z) for k in ['id','family','gap','in_step','touch','can_touch']]])
write('paired','seed arm carrier ms control_end arm_end control_ep arm_ep control_defender control_family control_gap control_step control_contact control_reach arm_defender arm_family arm_gap arm_step arm_contact arm_reach',pairs)
# Keep the raw observations by decision for reviewing rare passes.
choices=[]
for d in ['front/control','front/part1','front/part2','front/real']:
 returns=keyed(d,'value')
 runners=keyed(d,'caught')
 p=keyed(d,'plays')
 for x in load(d,'second'):
  if int(x['choice'])<2:continue
  i=x['seed']
  choices.append([d,*x.values(),runners[i]['ms'],int(p[i]['passes'])>1,returns[i]['ending'],returns[i]['ep']])
write('bids','bank seed ms actor choice chosen_ep keep cut ahead behind catch_ms another_release end ep',choices)
# Earlier landing run and the first competitive price expose any effects
# outside PL3. Both use the same starts as the final build.
stage=[]
for bank in ('base','initial','pressure','front'):
 for drill in ['tl','t2','pair']:
  rows=load(bank+'/'+drill,'plays')
  stage.append([bank,drill,len(rows),*[sum(r['end']==e for r in rows)
                for e in ['tackle','goal','ground','boundary','drive_clock']]])
write('stages','bank drill n tackles goals ground boundary clock',stage)
