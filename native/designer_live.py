"""Handler-local observations and projected contests. No engine or opponent call."""
from math import dist, hypot, isfinite
from . import cognition_rb3 as rb, pass_range
from .designer import cue_sheet, scan_allowed
from .ladder import pass_target
from .paired_policy import arrival_clearance
from .read_handoff import eligible_reads
from .rulebook.book22 import SHEETS
from .turnovers import projected, boundary_risk


def lead_ok(origin,aim,lead):
    dx,dy=aim[0]-origin[0],aim[1]-origin[1]
    length=hypot(dx,dy)
    if not length or lead is None:
        return False
    a,b=lead[0]-origin[0],lead[1]-origin[1]
    return .5*length<=a*dx+b*dy<=5*length and abs(a*dy-b*dx)<=2*length


LEADS={('Wheel',5):'A',('Stick',5):'A',('Wedge',5):'A',('Wedge',7):'B',('Leak',15):'B',
       ('Seam',5):'A',('Power',18):'A',('Power',20):'C',('Divide',8):'A',
       ('Mirror',5):'A',('Screen',14):'B',('Glance',5):'A'}


def evaluate(v,tracks,s,m,by_id,threats,gap,card,frozen,late,pressure,skips,exits,ttc):
    _,runner,spec=v.play_directive
    n,role,line,side,age,step,slots,numbers,kept=spec[:9]
    spent,weak,due,history,broken=spec[9:] or (False,None,None,(),False)
    ids=dict(slots)
    sg=v.attack_sign
    release=rb.release_time_s(v)
    origin=v.x,v.y
    obs={i:by_id[p] for i,p in enumerate(numbers,1) if p in by_id}
    def eta(t,xy):
        return rb.typical_time_to(t,*xy,rb.opp_reach(v,t),v)
    def own(xy):
        dx,dy=xy[0]-v.x,xy[1]-v.y
        d=hypot(dx,dy)
        return rb.time_to_cover(v,d,(dx/d,dy/d) if d else None)
    facts={}
    passes={}
    turns={}
    movement={}
    sheet=SHEETS[card.form]
    for k,pid in ids.items():
        if k==role or k not in s:
            continue
        t=by_id[pid]
        x,y,vx,vy=s[k]
        movement[k]=x+(sheet.depth if k in sheet.stagger else 1)
        turns[k]=[vx,vy]
        facts['released_'+k]=k in history or movement[k]>0 and vx>0
        d=hypot(t.x-v.x,t.y-v.y)
        speed=pass_target(v,pid,d)
        aim=rb.keep_in(v,projected(t,v,release+d/speed))
        arrival=release+dist(origin,aim)/speed
        passes[k]=(d,speed,aim)
        facts['catch',k]=((aim[0]-line)*sg,(aim[1]-50)*side)
        for i,o in obs.items():
            facts['contest',i,k]=eta(o,aim)<=arrival
        if k=='D' and 6 in obs:
            facts['six_at_D']=sg*(projected(obs[6],v,arrival)[0]-line)
        if k=='C' and threats:
            facts['C_clear']=all(eta(o,aim)>arrival for o in threats)
    if 'D' in s and n=='Dagger':
        broken=broken or s['D'][0]>=11
        facts['broken']=broken
    for i,o in obs.items():
        facts['ttc',i]=rb.time_to_contact(v,o)
    if 'B' in s and 4 in m:
        facts['seal_B']=s['B'][1]<m[4][1] and ids['B'] not in frozen
    if 'D' in s and 'C' in s:
        facts['outside_D']=s['D'][1]>s['C'][1] and lead_ok(s[role],(4,20),s['D'])
    if n=='Mirror' and weak is None and 10 in m and 'H' in s and m[10][1]*s['H'][1]>=0 and abs(m[10][1])-abs(s['H'][1])>=.5:
        weak,due=age,age+step
    facts['switch_due']=due is not None and age>=due
    facts['rollout']=kept
    pair=next((p for p in eligible_reads(v,tracks,gap(5)) if p.runner==runner),None) if runner else None
    facts['meet']=pair is not None
    races={}
    if n=='Channel':
        target=gap(19)
        travel=own(target)
        if threats and 5 in m and 6 in m:
            facts['race']=min(eta(o,target) for o in threats)-travel
        if 6 in obs:
            facts['occupies']=eta(obs[6],target)<=0
        facts['time_left']=age+1000*travel<=4000
    if role=='F' or runner in by_id:
        if role=='F':
            start=origin
            unit=(0.,1. if v.y<50 else -1.)
            offset=0.
        else:
            mate=by_id[runner]
            speed=hypot(mate.vx,mate.vy)
            unit=(mate.vx/speed,mate.vy/speed) if speed else None
            start=pair.spot if pair else (mate.x,mate.y)
            offset=pair.exchange_s if pair else 0.
        if unit:
            for i,o in obs.items():
                margins=[]
                for j in (0,1,2):
                    spot=start[0]+unit[0]*j,start[1]+unit[1]*j
                    margins.append(eta(o,spot)-offset-(own(spot) if role=='F' else j/speed))
                races[i]=margins
                facts['path',i]=min(margins)
            if races:
                facts['room']=min(map(min,races.values()))>0
    cues=cue_sheet(n,role,s,m,age,step,kept,facts)
    gates=[]
    options=[]
    runs={}
    def check(branch,action):
        failed=[]
        if late and branch!='exit' or n=='Scissors' and action=='F' and age>1500:
            failed.append('late')
        if pressure and branch!='exit' and not (n=='Power' and action=='G'):
            failed.append('pressure')
        if skips and branch!='exit' and 'open_menu' not in v.paired_fixes:
            failed.append('frozen_job')
        if isinstance(action,int):
            aim=gap(action)
            runs[action]=rb.free_run_m(v,threats,aim)
            lead=LEADS.get((n,action))
            if lead and (ids[lead] in frozen or not lead_ok(s[role],(4,action),s.get(lead))):
                failed.append('lead')
            if boundary_risk(v,aim) or runs[action]<=0 or (lead or (n,action)==('Divide',12)) and runs[action]<min(2,dist(origin,(100-v.own_goal_x,50))):
                failed.append('carry')
        elif action=='give':
            if not pair or runner in frozen or not facts.get('room'):
                failed.append('exchange')
        else:
            if ids[action] in frozen:
                failed.append('frozen')
            if action not in passes:
                failed.append('unseen')
            else:
                d,speed,aim=passes[action]
                if d<3 and 'reach_by_ability' not in v.paired_fixes:
                    failed.append('short')
                if not pass_range.allows(v,d,3,30) and d>=3 or pass_range.active(v) and not pass_range.reachable(v,dist(origin,aim),speed):
                    failed.append('long')
                if arrival_clearance(v,aim,speed,1.6,threats)<0:
                    failed.append('clearance')
                if not rb.C.in_own_zone(v.team,*origin,v) and rb.C.in_own_zone(v.team,*aim,v):
                    failed.append('zone')
        gates.append(dict(branch=branch,action=action,failed=failed,first=next(iter(failed),None)))
        if not failed:
            options.append((branch,action))
    for row in cues:
        if row['true']:
            check(row['branch'],row['action'])
    if n=='Wedge':
        options.sort(key=lambda row:-runs[row[1]])
    if role=='F' and not options and not pressure and not skips and 7 in races and min(races[7])>0:
        options.append(('first','live'))
    inside_glance=n=='Glance' and kept and 'J' in s and 11 in m and abs(m[11][1])<=abs(s['J'][1])-.5
    if (not options and not (pressure or skips or late or inside_glance) and n!='Channel' and
            not any(row['true'] for row in cues) and
            scan_allowed(spent,age,step,ttc,release,bool(runner))):
        options.append(('scan','scan'))
    if n=='Power':
        exits=[('exit',0)]
    if n=='Boot' and role=='R':
        exits=[('exit','S')]
    if n=='Return':
        exits=[('exit','H'),('exit','S')] if kept else [('exit','S')]
    if n=='Orbit':
        exits=[('exit','S')]
    if n=='Relay' and role=='B':
        exits=[('exit',0)]
    if n=='Sweep' and role=='R' and not kept:
        exits=[('exit',5)]
    if n=='Screen' and role=='F':
        exits=[('exit','S')]
    for path,a in exits:
        check(path,a)
    released=tuple(k for k in ids if k in history or facts.get('released_'+k))
    data=dict(cues=cues,gates=gates,weak_ms=weak,switch_ms=due,released=released,broken=broken,turns=turns,observed_D=s.get("D"),
              movement=movement,races=races,race=facts.get('race'),ttc=ttc if isfinite(ttc) else None,
              release_s=release,spent=spent,step=step)
    return options,data
