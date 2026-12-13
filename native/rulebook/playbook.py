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
FORMATIONS = {'BUNCH': dict(strong=STRONG, weak=WEAK, behind_m=1., corridor='clear',
                            defence='man alignment, neutral edge + 0.5, receiver mark + 1.5')}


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
    'READ': Entry(('widest strong:diagonal mesh', 'receiver:READ_EXCHANGE', 'others:BLOCK'),
                  'pre-snap motion, read on secure', 'conflict defender', 'playbook2'),
    'FLOOD': Entry(('strong three:QUICK_ROUTE', 'others:BLOCK', 'carrier:QUICK_READ'),
                   'early pass window', 'three-level sideline stretch', 'playbook2', True),
    'CROSS': Entry(('inner pair:QUICK_ROUTE', 'wide pair:clear', 'others:BLOCK', 'carrier:QUICK_READ'),
                   'early pass window', 'crossing underneath', 'playbook2', True),
    'JET': Entry(('widest strong:JET_CROSS', 'receiver:JET_EXCHANGE', 'others:BLOCK'),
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
    attack = tuple((form, name, side) for form in FORMATIONS for name, entry in OFFENCE.items()
                   if (not entry.requires or entry.requires in switches)
                   and (name != 'READ' or kind == 'scrim')
                   and (name != 'JET' or (kind == 'scrim' and distance == 10))
                   and (name != 'VERT' or distance > 10)
                   for side in ('N', 'M'))
    defence = tuple((scheme, plan) for scheme in DEFENCE for plan in ARCHER
                    if distance > 20 or scheme in ('FREE', 'MAN'))
    return attack, defence
