"""Decode the unchanged PC6 progression offline, including rejected candidates."""
import ast
from collections import Counter
import gzip
import inspect
import json
from math import dist
from pathlib import Path
import re
from statistics import median

from native.attack_options import progression
from native.rulebook.attacks import CARDS

ROOT=Path(__file__).parent


def game(folder,seed):
    return json.load(gzip.open(ROOT/folder/f'games/ga-s0{seed}.json.gz'))


def table(headers,rows):
    print('| '+' | '.join(headers.split('/'))+' |')
    print('|'+'---|'*len(headers.split('/')))
    for row in rows:
        print('| '+' | '.join(map(str,row))+' |')
    print()


def q(xs):
    a=sorted(v for v in xs if v is not None)
    if not a:
        return '—'
    return ' / '.join(f'{a[round(f*(len(a)-1))]:.2f}' for f in (.1,.5,.9))


def specs():
    # Extract predicates from the exact PC6 function, without evaluating text.
    node=ast.parse(inspect.getsource(progression)).body[0]
    branch=next(b for b in node.body if isinstance(b,ast.If))
    while isinstance(branch,ast.If):
        slot=branch.test.comparators[0].value
        rules=[]
        aliases={}
        for stmt in branch.body:
            if isinstance(stmt,ast.Assign):
                aliases[stmt.targets[0].id]=ast.unparse(stmt.value)
                continue
            test,target,*label=stmt.value.args
            expr=ast.unparse(test)
            for var,rhs in aliases.items():
                expr=expr.replace(var,'('+rhs+')')
            expr=expr.replace('any((deep(i) for i in (7, 8, 11)))','(deep(7) or deep(8) or deep(11))')
            rules.append((expr,ast.literal_eval(target),ast.unparse(label[0]) if label else 'first'))
        yield slot,rules
        branch=branch.orelse[0]


RULES=dict(specs())
CUES=re.compile(r"(trail|deep|out|closes|inside|follows)\((\d+)(?:, '(\w)')?(?:, '(\w)')?\)")


def margins(expr,marks,seen):
    """Positive means the elementary comparison passes. A tie passes trail."""
    for op,i,k,j in CUES.findall(expr):
        if i not in marks or k and k not in seen or j and j not in seen:
            continue
        x,y,v,w=marks[i]
        if op=='trail':
            m=seen[k][0]-x
        elif op=='out':
            m=w*(1 if y>0 else -1 if y<0 else 0)
        elif op=='inside':
            m=abs(seen[k][1])-abs(y)
        elif op=='follows':
            m=dist([x,y],seen[j][:2])-dist([x,y],seen[k][:2])
        else:
            m=v if op=='deep' else -v
        yield i,op+k+j,m
    if 'marks[8][1]' in expr and '8' in marks:
        yield '8','strong',marks['8'][1]
    if 'marks[2][3]' in expr and '2' in marks:
        yield '2','towardStrong',marks['2'][3]


def candidates(row):
    return progression(row['name'],row['role'],row['seen'],
                       {int(i):v for i,v in row['marks'].items()},row['scan_age'],
                       row['step'],row['kept'],row['can_run'])


def counts(xs):
    return ', '.join(f'{k} {v}' for k,v in sorted(Counter(xs).items())) or '—'


def audit():
    observed=[]
    cards=[]
    for seed in range(1,5):
        data=json.load(gzip.open(ROOT/f'probe-{seed}.json.gz'))
        baseline=game('../atlas50b/one',seed)
        for call in baseline['play_calls']:
            if 'attack_card' not in call:
                continue
            card=call['attack_card']
            rows=[r for r in data if r['restart']==call['restart_id']]
            assert [r['decision'] for r in rows]==card['decisions']
            for r in rows:
                r['seed']=seed
                r['candidates']=candidates(r)
                r['conditions']=[]
            observed.extend(rows)
            cards.append(card)
    assert len(observed)==641 and len(cards)==106
    print('# PC6 decision audit\n')
    print('Garvian–Ala seeds 1–4. The probe verified scores, hashes, digests and the entire play-call log against 50b. Units are metres, seconds and metres per second. Distributions are nearest sample P10 / P50 / P90. A dash means no observations. Repeated decisions in one play are counted separately.\n')
    print('## Pressure and endings\n')
    print('Strict means TTC below release. Extra counts cases that only trip the old added interval when there is no candidate. Forced counts the union of pressure and late flags, even if a freeze also fired. Late includes the quick limit. Exit is the actual branch label. Infinite TTCs are counted but omitted from finite percentiles.\n')
    pressure=[]
    cues=[]
    false=[]
    aims=[]
    for name,c in CARDS.items():
        rs=[r for r in observed if r['name']==name]
        cs=[z for z in cards if z['page']==c.page]
        strict=sum(r['ttc'] is not None and r['ttc']<r['release'] for r in rs)
        pressure.append((name,len(cs),len(rs),q(r['ttc'] for r in rs),sum(r['ttc'] is None for r in rs),
            q(r['release'] for r in rs),q(r['ttc']-r['release'] for r in rs if r['ttc'] is not None),
            strict,sum(r['pressured'] for r in rs)-strict,sum(r['late'] for r in rs),
            sum(r['pressured'] or r['late'] for r in rs),sum(r['decision']['branch']=='exit' for r in rs),
            counts(z['end'] for z in cs)))
        by_slot={}
        for r in rs:
            for k,p in r['approach'].items():
                if p is not None:
                    by_slot.setdefault(k,[]).append(p)
        aims.append((name,len(rs),sum(any(p and p[0]<=p[1] for p in r['approach'].values()) for r in rs),
                     ', '.join(f'{k} {sum(d<=rad for d,rad in v)}/{len(v)} ({median(d for d,rad in v):.2f})' for k,v in sorted(by_slot.items())) or '—'))
        for role in ['R',*{'Relay':['B'],'Flood':['S'],'Sail':['S'],'Screen':['F']}.get(name,[])]:
            sample=[r for r in rs if r['role']==role]
            for expr,target,branch in RULES[name if role=='R' else role]:
                no=[]
                for r in sample:
                    ok=any(action==target for _,action in r['candidates'])
                    r['conditions'].append([expr,target,ok])
                    if not ok:
                        no.append(r)
                cues.append((name,role,branch,str(target),f'`{expr}`',len(sample)-len(no),len(sample),
                             sum(r['decision']['choice']=='play:CARD:'+str(target) for r in sample)))
                numbers={i for _,i,_,_ in CUES.findall(expr)} | set(re.findall(r'(\d+) in marks',expr))
                for i in sorted(numbers,key=int):
                    if not no:
                        continue
                    real=[r['true_marks'][i] for r in no]
                    gaps={}
                    for r in no:
                        for num,key,val in margins(expr,r['true_marks'],r['true_attack']):
                            if num==i:
                                gaps.setdefault(key,[]).append(val)
                    false.append((name,role,target,i,len(no),sum(i not in r['marks'] for r in no),
                                  *(q(a[j] for a in real) for j in range(4)),
                                  ', '.join(k+' '+q(v) for k,v in gaps.items())))
    table('Card/Calls/Decisions/TTC/∞/Release/TTC minus release/Strict/Extra/Late/Forced/Exit/Ends',pressure)
    print('## PC6 predicates in evaluation order\n')
    print('True counts the complete predicate before forced exits and pass, lane or exchange checks. Selected counts the target label even if also reachable by an exit. A scan or protect decision is not the first target. Role subsets with zero decisions remain visible. Width numbers are carry actions. The fallback list follows the predicates.\n')
    table('Card/Handler/Branch/Action/Predicate/True/N/Selected',cues)
    print('## False predicates and actual marks\n')
    print('One row per referenced defender on a false compound predicate. A false conjunction need not fail every component. Missing counts absent defender tracks. Truth x and y are depth from scrimmage and offset from midfield toward strength. Velocities use the same axes. Positive gaps pass the elementary test before negation. Trail is runner depth minus mark depth (tie passes). Inside is runner absolute width minus mark absolute width. Follows is distance to second minus distance to first. Deep, closes and out are signed speeds away from scrimmage, toward scrimmage and laterally outward. The final two special tests use strong width and velocity toward strength.\n')
    table('Card/Role/Action/No./False/Missing/True x/True y/True vx/True vy/Threshold margins',false)
    print('## Landmark arrival\n')
    print('At each decision take each last issued route or motion target, including the snapper outlet. A hit means that the body disk covered that target at a sampled physics step since it was issued. This measures target attainment, not completion of every leg of a route. Stems aimed through a break can change target before reaching their original aim. Block and seal jobs have no fixed landmark. The per-role column gives hits over assigned observations and median minimum distance.\n')
    table('Card/N/Any hit/Slots',aims)
    print("Per-decision predicates and the truth join are in decisions.json.gz.")
    (ROOT/'decisions.json.gz').write_bytes(gzip.compress(json.dumps(observed,sort_keys=True).encode(),mtime=0))


if __name__=='__main__':
    audit()
