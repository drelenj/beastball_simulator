"""Run from repo root with PYTHONPATH=. python probe_limits.py at 1e9df9f. No game mutations."""
from dataclasses import replace
from collections import Counter
from pathlib import Path
from math import dist
import json,gzip
from native.rulebook.test_rb348_read_handoff import scene
from native.rulebook import ball_material as bm
from native.rulebook.config import RulebookConfigV3
from native import cognition_rb3 as r, cognition as c, read_handoff as rh
from native.roster import max_throw_speed
from native.ladder import pass_target
from native.paired_policy import arrival_clearance
cfg=RulebookConfigV3  # class defaults for material only
P=bm.params(cfg)
v,b=scene()
raw,defender=b.tracks
v=replace(v,x=20.,y=50.,max_throw_speed=max_throw_speed(1),body=replace(v.body,x=20,y=50,vx=0,vy=0),paired_fixes=('arrival_lane','pass_speed','projected_beliefs','read_handoff'),ladder_data=(0,7,(),3,(('A1',.7),),.4),ball_material=P,own_control_ms=1000)
def target(d):return replace(raw,x=v.x+d,y=50.,vx=0.,vy=0.)
def launch(d,s):
 a=bm.launch_for((0,0,1.6),(d,0,1.6),s,P)
 return round(a[1],4) if a else None
print('Fixed targets at same 1.6 m height. P',P)
print('m, ordinary range + clearance (A4 isolated off), restart helper, 45 m/s flight s')
for d in [2,3,4,30,30.01,34,37,50,75]:
 print(d,r.pass_value(v,target(d),(),False)!=None,bool(c._pass_options(v,[target(d)],[],True)),launch(d,45))
print('No defenders. 9 m straight forward, pass menu by control age')
for ms in [599,600]:
 w=replace(v,own_control_ms=ms)
 print(ms,[x[0] for x in r.carrier_options(w,[target(9)],(30,50))],'for 9 m target')
print('Lateral teammate 10 m to right from centre. A4 toggled')
for flag in ('','A4'):
 w=replace(v,rb319=flag);t=replace(target(0),y=60)
 s=pass_target(w,t.entity,10)
 print(flag or 'off',round(s,3),round(r.pass_exit_s(w,t,s),4),r.pass_value(w,t,(),False) is not None)
print('throw power, motor ceiling, shot request, nominal 40 m pass to catching .70')
for power in [.4,.7,1.]:
 w=replace(v,max_throw_speed=max_throw_speed(power))
 print(power,round(w.max_throw_speed,4),round(r.shot_speed(w),4),round(pass_target(w,'A1',40),4))
print('same runner actual speed 8, giver stationary. Scouting top speed vs read denial')
for top in [30,36]:
 print(top,rh.stride_failure(replace(v,read_team_speeds=(('A1',top),)),replace(raw,vx=8,vy=0)))
print('shot distance, base menu contains shot, 45 m/s flight s')
for d in [32,32.01,50]:
 w=replace(v,x=100-d,body=replace(v.body,x=100-d))
 _,rec=c._base_decide(w,replace(b,tracks=()))
 print(d,any(o[0]=='shoot' for o in rec['options']),launch(d,45))
print('stationary defender at midpoint of 20 m lane, target height and clearance')
for h in [1.6,2.4,4]:
 print(h,round(arrival_clearance(v,(40,50),45,h,[replace(defender,x=30,y=50,vx=0,vy=0)]),4))
rows=json.load(gzip.open('audit/native/atlas50c/decisions.json.gz'))
counts=Counter();gaplist=[];group=Counter()
for row in rows:
 for branch,t in row['candidates']:
  if branch!='first' or not isinstance(t,str) or t=='give':continue
  a=row['seen'];role=row['role'];d=row['decision']
  g=dist(a[t][:2],a[role][:2]) if t in a else None
  reason=next(k for k,x in [('chosen',d['choice']=='play:CARD:'+t),('late',row['late']),('pressure',row['pressured']),('frozen',t in d['frozen']),('unseen',g is None),('short',g is not None and g<3),('long',g is not None and g>30),('other',True)] if x)
  counts[reason]+=1
  if reason=='long':
   gaplist.append(g);group[row['name'],role,t]+=1
print(len(rows),counts,group)
print('Gaps classified long (m)',min(gaplist),max(gaplist))
for speed in [35,45]:
 times=[launch(d,speed) for d in gaplist]
 print(speed,'m/s',sum(x!=None for x in times),'stationary unobstructed solutions',min(times),max(times))
from native import play_options,attack_options,cognition_v3,prism_core as pc
base,_=c._base_decide(v,replace(b,tracks=(target(9),)))
for d in [22,22.01]:
 w=replace(v,paired_fixes=v.paired_fixes+('quick_game',),play_directive=('QUICK_READ',None,('A1',)))
 o=play_options.quick_pass_option(w,b,(target(d),),base)
 print('quick',d, o and o.intent.speed)
for d in [3.99,4,34,34.01]:
 print('restart',d,bool(cognition_v3._throw_options(v,replace(b,tracks=(target(d),)),'test',v.x,v.y)[0]))
class Capture:
 def choose(self,name,opts):
  print('card finalists',[(x.label,x.intent.target) for x in opts])
  return opts[0]
slots=tuple((i,'A1' if i=='J' else i) for i in 'SRABCDEFGHJ')
for d in [30,30.01]:
 w=replace(v,paired_fixes=v.paired_fixes+('playbook22_attacks_v2',),play_directive=('ATTACK',None,('Flood','S',20,1,900,300,slots,(),False)))
 alt=pc.Option(pc.proposed(base,'pass','A2',(32,50)),100,'playmaking','pass:A2')
 print('Flood S, J distance',d,'ordinary A2 offered at 12 m, value 100')
 attack_options.select(Capture(),w,(target(d),replace(target(12),entity='A2')),base,{},[alt])
print('2 open targets and feedback')
for msg in [(),(('example','rejected_geometry:pass',999),)]:
 _,rec=c._base_decide(v,replace(b,tracks=(target(11),replace(target(14),entity='A2')),own_feedback=msg))
 print(msg,[o[1] for o in rec['options'] if o[0]=='pass'])
