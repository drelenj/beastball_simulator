"""Manual handler progressions. Inputs are delivered observations and the own play."""
from . import pass_range as passes
from math import hypot
from . import cognition_rb3 as rb
from .play_options import DIRECTIVE_VALUE
from .rulebook.attacks import CARDS, QUICK_WINDOW_MS, DURATION_MS


def channel_open(view, spot, opponents):
    dx,dy=spot[0]-view.x,spot[1]-view.y
    distance=hypot(dx,dy)
    eta=rb.time_to_cover(view,distance,(dx/distance,dy/distance) if distance else None)
    return all(rb.typical_time_to(o,*spot,rb.opp_reach(view,o),view)>eta for o in opponents)


def progression(name, role, seen, marks, age, step, kept, channel=True):
    """Return ordered (branch, action) pairs. Widths are relative to strength.

    'seen' contains only perceived slots. A number in the action column is a
    carry width, a letter is a pass. Never infer a break from an absent mark.
    """
    first,counter,exit_='first','counter','exit'
    def trail(i,k):
        return i in marks and k in seen and marks[i][0]<=seen[k][0]
    def deep(i):
        return i in marks and marks[i][2]>0
    def closes(i):
        return i in marks and marks[i][2]<0
    def out(i):
        return i in marks and marks[i][1]*marks[i][3]>0
    def inside(i,k):
        return i in marks and k in seen and abs(marks[i][1])<abs(seen[k][1])
    def follows(i,k,j):
        if i not in marks or k not in seen or j not in seen:
            return False
        x,y,*_=marks[i]
        return hypot(x-seen[k][0],y-seen[k][1])<hypot(x-seen[j][0],y-seen[j][1])
    opts=[]
    def add(cond,action,branch=first):
        if cond:
            opts.append((branch,action))
    if role=='S':
        add(True,'J')
    elif role=='B':
        add(closes(6),'E')
        add(deep(6),'D')
    elif role=='F':
        add(closes(7) or inside(7,'F'),'S',exit_)
    elif name=='Mesh':
        trade=follows(3,'F','A') and follows(8,'A','F')
        add(not trade and trail(3,'A'),'A')
        add(not trade and 3 in marks and not trail(3,'A'),'F')
        add(trade,0,counter)
    elif name=='Orbit':
        add(not kept and closes(8) and not out(8),'give')
        add(kept and closes(3),'A',counter)
        add(True,5)
    elif name=='Stick':
        add(out(4),'B')
        add(inside(5,'C'),'C')
        add(True,5,counter)
    elif name=='Dagger':
        add(deep(5) and trail(6,'D') and seen.get('D',(0,))[0]>=11,'D')
        add(inside(6,'D'),'B',counter)
        add(inside(6,'D'),21,exit_)
    elif name=='Flood':
        add(closes(6),'D')
        add(deep(6),'E')
        add(5 in marks and trail(5,'C'),'C')
    elif name=='Return':
        add(not kept and trail(4,'B') and closes(8),'give')
        add(closes(11),'H',counter)
        add(kept and 'J' in seen and seen['J'][2]<0,'J')
        add(not kept,5)
    elif name=='Switch':
        add(follows(6,'C','D') and not follows(5,'D','C'),'D')
        add(inside(6,'D') and not follows(5,'D','C'),'C')
        add(True,5,counter)
    elif name=='Leak':
        add(deep(10) and deep(11) and age>=step,'J')
        add(closes(11),'H',counter)
        add(True,15,exit_)
    elif name=='Divide':
        add(inside(3,'A'),8)
        add(out(4),12)
    elif name=='Wheel':
        add(follows(8,'G','F') and seen.get('F',(0,0))[1]<=-18,'F')
        add(deep(8),'G')
        add(True,5,counter)
    elif name=='Wedge':
        add(out(3),5)
        add(closes(1),7)
    elif name=='Sweep':
        add(not kept and 8 in marks and marks[8][1]>0 and closes(9),'give')
        add(kept and closes(3),'E',counter)
        add(True,5)
    elif name=='Seam':
        add(trail(6,'D') and any(deep(i) for i in (7,8,11)),'D')
        add(closes(6),'E')
        add(True,5,counter)
    elif name=='Mirror':
        add(inside(10,'H'),'H')
        add(10 in marks and not inside(10,'H') and age>=step,'B')
        add(age>=step,5,exit_)
    elif name=='Sail':
        add(deep(6),'C')
        add(closes(6),'D')
        add(True,'E')
    elif name=='Glance':
        add(not kept and closes(9),'give')
        add(kept and not inside(11,'J'),'J')
        add(True,5,counter if kept else first)
    elif name=='Scissors':
        add(age>=step and follows(6,'C','D') and not follows(5,'D','C'),'D')
        add(step<=age<=QUICK_WINDOW_MS and follows(8,'E','F'),'F')
        add(age>=step,20,exit_)
    elif name=='Screen':
        add(deep(8),'F')
        add(closes(8),14)
    elif name=='Power':
        add(inside(4,'B'),18)
        add(out(6),20)
        add(seen.get('G',(0,-1))[1]>=0,'G',counter)
    elif name=='Boot':
        converge=follows(3,'A','R') and follows(9,'A','R')
        add(not kept and not converge and 2 in marks and marks[2][3]>0,'give')
        add(kept and closes(4),'C',counter)
        add(kept and not closes(4),'B')
        add(not kept,14)
    elif name=='Channel':
        add(channel and inside(5,'C') and out(6),19)
        add(closes(6),'E')
        add(not channel,'B',exit_)
    elif name=='Relay':
        add(trail(4,'B'),'B')
        add(True,'A',counter)
    else:
        raise ValueError(name)
    return opts


EXITS={'Orbit':'AS','Return':'HS','Divide':'G','Dagger':'B','Sweep':'E',
       'Seam':'G','Glance':5,'Wheel':5,'Leak':15,'Screen':14,'Power':'G',
       'Boot':'CS','Channel':'B','Relay':'A','Mirror':5,'Scissors':20}


def select(menu,view,tracks,base,record,ordinary):
    from .prism_core import proposed,Option
    from .read_handoff import eligible_reads
    from .ladder import pass_target,release_points
    from .turnovers import projected,boundary_risk
    from .paired_policy import arrival_clearance,opponents
    _,runner,spec=view.play_directive
    name,role,line,side,age,step,slots,numbers,kept=spec[:9]
    card=CARDS[name]
    ids=dict(slots)
    by_id={t.entity:t for t in tracks}
    sg=view.attack_sign
    def rel(t):
        return (sg*(t.x-line),side*(t.y-50),sg*t.vx,side*t.vy)
    seen={k:rel(by_id[p]) for k,p in ids.items() if p in by_id}
    seen[role]=(sg*(view.x-line),side*(view.y-50),0,0)
    marks={i:rel(by_id[p]) for i,p in enumerate(numbers,1) if p in by_id}
    threats=opponents(view,tracks)
    def gap(width):
        return rb.keep_in(view,(line+sg*4,50+side*width))
    can_run=name!='Channel' or channel_open(view,gap(19),threats)
    scan_age = min(age,view.own_control_ms or 0) if name=='Mirror' else age
    v2='playbook22_attacks_v2' in view.paired_fixes
    options=None
    if v2 and not {'open_menu','playbook22_designer_v1'}.intersection(view.paired_fixes):
        from .attack_reads import revised
        options=revised(name,role,seen,marks,scan_age,step,kept,can_run)
    if options is None and not {'open_menu','playbook22_designer_v1'}.intersection(view.paired_fixes):
        options=progression(name,role,seen,marks,scan_age,step,kept,can_run)
    frozen={p for p,light in view.status_indicators if light=='red'}
    risk = card.risk
    if name=='Mirror':
        risk=min(('A','G'),key=lambda r: hypot(seen[r][0]-seen[role][0],seen[r][1]-seen[role][1])
                 if r in seen else float('inf'))
    skips=[risk] if ids[risk] in frozen else []
    ttc=min((rb.time_to_contact(view,t) for t in threats),default=float('inf'))
    delay=rb.release_time_s(view)
    if not options and not v2:
        delay+=step/1000
    pressured=ttc<delay
    quick=name in ('Mesh','Stick','Mirror','Glance','Scissors')
    if v2 and name=='Scissors':
        # The late diagonal restriction applies only to F.
        quick=False
    late=age>=DURATION_MS or quick and age>QUICK_WINDOW_MS
    exit_job=EXITS.get(name,'S') if role=='R' else ('S' if role=='F' else 0)
    if name=='Power' and ('G' not in seen or seen['G'][1]<(seen['R'][1] if v2 else 0)):
        exit_job=0
    exits=[('exit',exit_job)] if isinstance(exit_job,int) else [('exit',k) for k in exit_job]
    designer=bool({'open_menu','playbook22_designer_v1'}.intersection(view.paired_fixes))
    evidence={}
    if designer:
        from .designer_live import evaluate
        seen[role]=(*seen[role][:2],sg*view.body.vx,side*view.body.vy)
        options,evidence=evaluate(view,tracks,seen,marks,by_id,threats,gap,card,frozen,late,pressured,skips,exits,ttc)
        exits=[]
    if (options[:1]==[('first','live')] or not designer and role=='F' and not options and not (skips or pressured)):
        # F has a free turn. Only a threatened turn calls for a return to S.
        if 'ep_currency' in view.paired_fixes:
            from .ep_currency import price
            ordinary=price(view,tracks,ordinary,record)
        selected=menu.choose('carrier',ordinary)
        if 'open_menu' in view.paired_fixes:
            evidence.update(preferred=None,bonus=0.,state='live',landmarks={k:list(t[:2]) for k,t in seen.items()})
        record['attack_read']=dict(branch='ordinary' if 'open_menu' in view.paired_fixes else 'first',choice=selected.label,role=role,mesh=None,
                                   frozen=[],pressure=False,late=late,elapsed_ms=age,**evidence)
        return selected
    if not designer and (skips or pressured or late):
        options=[]
    # Allow a developing read one own decision interval. Never wait through pressure.
    if not designer and not options and not (skips or pressured or late) and age<QUICK_WINDOW_MS:
        options=[('first','scan')]
    opts=[]
    pair=None
    branch='exit'
    for path,action in options+exits:
        if action=='scan':
            intent=proposed(base,'retain')
        elif action=='give':
            if not runner or runner in frozen:
                continue
            pair=next((p for p in eligible_reads(view,tracks,gap(5)) if p.runner==runner),None)
            if pair is None:
                continue
            intent=proposed(base,'handoff',runner,pair.spot,technique='read_handoff',
                            wait_ms=round(pair.exchange_s*1000))
        elif isinstance(action,int):
            aim=gap(action)
            if boundary_risk(view,aim) or rb.free_run_m(view,threats,aim)<=0:
                continue
            intent=proposed(base,'carry',aim=aim)
        else:
            if ids[action] in frozen:
                if action not in skips:
                    skips.append(action)
                continue
            mate=by_id.get(ids[action])
            if not mate or mate.entity==view.athlete or not designer and late and action!='S':
                continue
            d=hypot(mate.x-view.x,mate.y-view.y)
            if not passes.allows(view,d,rb.PASS_MIN_M,rb.PASS_MAX_M):
                continue
            speed=pass_target(view,mate.entity,d)
            aim=rb.keep_in(view,projected(mate,view,rb.release_time_s(view)+d/speed))
            if (arrival_clearance(view,aim,speed,1.6,threats)<0 or
                    not rb.C.in_own_zone(view.team,view.x,view.y,view) and rb.C.in_own_zone(view.team,*aim,view)):
                continue
            intent=proposed(base,'pass',mate.entity,aim)
        branch=path
        value=DIRECTIVE_VALUE
        if intent.kind=='pass':
            value=passes.adjust(value,view,mate.entity,d,speed)
        opts.append(Option(intent,value,'playmaking','play:CARD:'+str(action)))
        break
    if 'open_menu' in view.paired_fixes:
        from dataclasses import replace
        # One coordination premium, attenuated by elapsed read time and priority.
        # A scripted target reuses its ordinary launch and motor command.
        pool=list(ordinary)
        if not any(o.intent.kind=='retain' for o in pool):
            pool.append(Option(proposed(base,'retain'),0.,'playmaking','protect'))
        # Passes and exchanges already have their receiver-specific options.
        # Each additional carry landmark exists even when its cue is false,
        # occluded, late or pressured. Never give a route two error draws.
        for row in evidence['cues']+evidence['gates']:
            width=row['action']
            if not isinstance(width,int):
                continue
            aim=gap(width)
            if any(o.intent.kind=='carry' and o.intent.aim==aim and not o.intent.technique for o in pool):
                continue
            value=rb.carry_value(view,threats,aim)[0]
            if boundary_risk(view,aim):
                from .turnovers import LOST_POSSESSION_VALUE
                value=LOST_POSSESSION_VALUE
            pool.append(Option(proposed(base,'carry',aim=aim),value,'playmaking',f'card_gap:{width}'))
        preferred=None
        bonus=0.
        if opts and not (pressured or late):
            i=opts[0].intent
            match=next((o for o in pool if o.intent.kind==i.kind and o.intent.target==i.target
                        and (i.kind!='carry' or o.intent.aim==i.aim and not o.intent.technique)),None)
            if match is None and i.kind in ('carry','retain'):
                value=rb.carry_value(view,threats,i.aim)[0] if i.kind=='carry' else 0.
                match=replace(opts[0],value=value)
            if match:
                if match in pool:
                    pool.remove(match)
                bonus=0. if 'ep_currency' in view.paired_fixes else .75/(1+age/QUICK_WINDOW_MS)/(1+('first','counter','exit','scan').index(branch))
                preferred=replace(match,value=match.value+bonus,label=opts[0].label)
                pool.insert(0,preferred)
        if 'ep_currency' in view.paired_fixes:
            from .ep_currency import price
            pool=price(view,tracks,pool,record,preferred)
            if preferred:
                preferred=next((o for o in pool if o.label==preferred.label),None)
        selected=menu.choose('carrier',pool)
        kind=selected.intent.kind
        state=('look' if selected.label=='play:CARD:scan' else 'protect' if kind=='retain'
               else 'give' if kind=='handoff' and selected.intent.target==runner
               else 'keep' if kind=='carry' and runner and selected==preferred
               else 'release' if kind in ('pass','shoot') else 'exchange_rejected' if runner else 'live')
        if runner and state in ('give','keep'):
            record['planned_read']=dict(choice=state,runner=runner)
            if state=='give':
                pair=next(p for p in eligible_reads(view,tracks,gap(5)) if p.runner==runner)
                record['read_handoff']=dict(choice='give',reads=[pair.evidence()],keep_runner=runner,
                                             selected=selected.label,path='planned')
        evidence.update(landmarks={k:list(t[:2]) for k,t in seen.items()},state=state,
                        preferred=preferred.label if preferred else None,bonus=bonus)
        record['attack_read']=dict(branch=branch if selected==preferred else 'ordinary',choice=selected.label,
            role=role,mesh=state if state in ('keep','give') else None,
            frozen=skips,pressure=pressured,late=late,elapsed_ms=age,**evidence)
        return selected
    # Contact, protection and viable finishes remain live. Retain is always legal.
    if not opts:
        opts.append(Option(proposed(base,'retain'),DIRECTIVE_VALUE,'playmaking','play:CARD:protect'))
    for opt in ordinary:
        if opt.intent.kind in ('shoot','stretch') or opt.label=='carry_mouth':
            reward=(release_points(view,hypot(100-view.own_goal_x-view.x,view.y-50))
                    if opt.intent.kind=='shoot' else view.ladder_data[1])
            if view.signals.tackle_count==2 and reward>=view.signals.score_opp-view.signals.score_own and opt.value>0:
                from dataclasses import replace
                opt=replace(opt,value=max(opt.value,float(reward)+DIRECTIVE_VALUE))
            opts.append(opt)
        elif opt.label.startswith('contact:') or opt.label in ('brace','cut_inside','evade'):
            opts.append(opt)
    if opts[0].intent.kind!='retain':
        opts.append(Option(proposed(base,'retain'),0.,'playmaking','protect'))
    selected=menu.choose('carrier',opts)
    if selected.label!=opts[0].label:
        branch='exit'
    choice='give' if selected.intent.kind=='handoff' else 'keep' if selected.intent.kind in ('carry','retain') else 'other'
    if designer:
        evidence['landmarks']={k:[seen[k][0],seen[k][1]] for k in seen}
    if runner:
        record['planned_read']=dict(choice=choice,runner=runner)
        if choice=='give':
            record['read_handoff']=dict(choice='give',reads=[pair.evidence()],keep_runner=runner,
                                        selected=selected.label,path='planned')
    record['attack_read']=dict(branch=branch,choice=selected.label,role=role,mesh=choice if runner else None,
                               frozen=skips,pressure=pressured,late=late,elapsed_ms=age,**evidence)
    return selected
