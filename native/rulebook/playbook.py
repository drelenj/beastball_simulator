"""ATLAS data. Names dispatch to the existing PRISM jobs, never motor commands."""
from dataclasses import dataclass

VERSION = 'atlas/1'
STRONG = (55., 57., 59., 61., 63.)
WEAK = (45., 43., 41., 39.)
DURATION_MS = 4000
QUICK_WINDOW_MS = 1500
VERT_STOP_M = 21.
BASE_ZONE = 'BASE_ZONE'
ZONE_DROP = 'ZONE_DROP'
LANE_OFFSETS_M = {'LANE': 4., 'LANE_IS': 4., 'LANE_OS': 12., 'LANE_IW': -4., 'LANE_OW': -12.}
# Ordered inside to outside, five strong and four weak. Motion entries
# name the wing whose rail is 13 m from centre, preserving the timed run.
FORMATIONS = {
    'BUNCH': dict(strong=STRONG, weak=WEAK, behind_m=1., motion_slot=4),
    'OPEN': dict(placement='rules'),
    'SPREAD': dict(strong=(55.,63.,71.,80.,90.), weak=(45.,36.,24.,10.),
                   behind_m=1., motion_slot=1, codex_proposed=True),
    'TRIPS': dict(strong=(55.,63.,77.,80.,83.), weak=(45.,42.,39.,13.),
                  behind_m=1., motion_slot=1, codex_proposed=True),
}
ALIGNMENTS = ('SET','OPEN')
MOTION_PLAYS = ('JET','READ')


@dataclass(frozen=True)
class Entry:
    jobs: tuple
    timing: str
    read: str
    requires: str = ''
    codex_proposed: bool = False


OFFENCE = {
    'FREE': Entry(('all:freelance',), 'snap', 'PRISM'),
    'VERT': Entry(('off ball:VERT', 'carrier:freelance'), 'after hold to stop line', 'vertical'),
    'BLOCK': Entry(('off ball:BLOCK', 'carrier:freelance'), 'snap', 'nearest threat'),
    **{name: Entry(('nearest two:LANE_LEAD', 'next two:LANE_DOUBLE', 'rest:LANE_SEAL',
                    'carrier:LANE_CARRY'), 'snap', 'lane gap', 'lane_plays')
       for name in LANE_OFFSETS_M if name != 'LANE'},
    'QUICK': Entry(('widest four:QUICK_ROUTE', 'rest:BLOCK', 'carrier:QUICK_READ'),
                   'snap, early pass window', 'short routes', 'quick_game'),
    'READ': Entry(('motion wing:diagonal mesh', 'receiver:READ_EXCHANGE', 'others:BLOCK'),
                  'pre-snap motion, read on secure', 'conflict defender', 'playbook2'),
    'FLOOD': Entry(('strong three:QUICK_ROUTE', 'others:BLOCK', 'carrier:QUICK_READ'),
                   'early pass window', 'three-level sideline stretch', 'playbook2', True),
    'CROSS': Entry(('inner pair:QUICK_ROUTE', 'wide pair:clear', 'others:BLOCK', 'carrier:QUICK_READ'),
                   'early pass window', 'crossing underneath', 'playbook2', True),
    'JET': Entry(('motion wing:JET_CROSS', 'receiver:JET_EXCHANGE', 'others:BLOCK'),
                 'pre-snap motion', 'handoff, stride toss or keep'),
}
DEFENCE = {
    'FREE': Entry(('all:freelance',), 'snap', 'PRISM'),
    'MAN': Entry(('all:MAN',), 'play', 'assignment or help'),
    BASE_ZONE: Entry(('snapper & receiver marks:MAN', 'nine:ZONE'), 'snap', 'anchor or press'),
    ZONE_DROP: Entry(('eleven:ZONE',), 'after hold', 'anchor or press'),
}
ARCHER = {'ARCHER_DEFAULT': Entry(('archer:ARCHERY',), 'live', 'existing budget menu')}


def legal_calls(kind, distance, switches):
    if kind not in ('scrim', 'snap40'):
        return (), ()
    if 'playbook22' in switches:
        from .book22 import legal
        return legal(kind,distance,switches)
    forms = FORMATIONS if 'playbook3' in switches else ('BUNCH',)
    attack = tuple((form, name, side) for form in forms for name, entry in OFFENCE.items()
                   if (form!='OPEN' or name not in MOTION_PLAYS)
                   and (not entry.requires or entry.requires in switches)
                   and (name != 'READ' or kind == 'scrim')
                   and (name != 'JET' or (kind == 'scrim' and distance == 10))
                   and (name != 'VERT' or distance > 10)
                   for side in ('N', 'M'))
    defence = tuple((scheme, plan) for scheme in DEFENCE for plan in ARCHER
                    if distance > 20 or scheme in ('FREE', 'MAN'))
    if 'playbook3' in switches or 'atlas_eb2' in switches:
        alignments = ALIGNMENTS if 'playbook3' in switches else ('SET',)
        defence = tuple((alignment,*call) for alignment in alignments for call in defence)
    if 'playbook4' in switches:
        concepts = (LEVELS,COUNTER) if kind=='scrim' else (LEVELS,)
        attack += tuple(('BUNCH',name,m) for pair in concepts for name,m in zip(pair,'NM'))
        defence = tuple((a, GRID if a=='SET' and s==BASE_ZONE else s, ar)
                        for a,s,ar in defence)
        if distance>20:
            defence += tuple(('SET',name,'ARCHER_DEFAULT') for name in CARDS[1:])
    return attack, defence


LEVELS = ('45 Bunch Levels Return', '54 Bunch Levels Return')
COUNTER = ('45 Bunch Stretch Counter', '54 Bunch Stretch Counter')
GRID, SWITCH, CLOUD, EXCHANGE, ROBBER = CARDS = tuple(
    '10-1-0 Set '+name for name in ('Grid','Switch','Cloud','Exchange','Robber'))
MANUAL = {**{name:'S9' for name in LEVELS}, **{name:'S10' for name in COUNTER},
          **dict(zip(CARDS, ('D2','D4','D5','D6','D7'), strict=True))}
