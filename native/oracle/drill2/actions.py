"""Enumerate final emitted actions while preserving the original prepared turn."""
from dataclasses import dataclass
from hashlib import sha256

from native import prism_core
from native.blitz_archery import shadow_price
from native.drill2_values import cell
from native.turnovers import planning_belief
from native.oracle.rollout import menus


def crn_seed(moment, index):
    return int.from_bytes(sha256(f'oracle/2/{moment}/{index}'.encode()).digest()[:8], 'big')


@dataclass
class Entry:
    data: dict
    intent: object
    record: dict


def actions(view, belief, stage):
    actual, record, layers = menus(view, belief)
    ranked = {m['stage']: m for m in record['core_menus']}
    pv, pb = planning_belief(view, belief)
    result = []
    price = 0.
    if stage == 'archery':
        public = pv.archery_budget
        price = shadow_price(public.remaining(pv.team)[1], public.remaining_ms, public.mean_possession_ms)
    for name, options in layers:
        if name not in (('carrier',) if stage=='carrier' else ('archery_wait','disruption','suppression')):
            continue
        scores = ranked[name]['options']
        winner = max(range(len(scores)), key=lambda i:scores[i][3])
        for i, option in enumerate(options):
            if option.intent is None:
                continue
            if stage == 'carrier':
                def select(layer, choices):
                    return i if layer == 'carrier' else None
                emitted, forced_record = prism_core.decide(view, belief, selector=select)
                selected = i == winner
            else:
                emitted = option.intent
                selected = emitted == actual
                # The admitted child, including the budget/commit bookkeeping, must
                # describe the emitted action even when a child originally abstained.
                forced_record = dict(record, archery_commit=None if name=='archery_wait' else name)
            cost = {'disruption':2,'suppression':1}.get(name,0)
            key = cell(pv,pb,name,option) if name!='archery_wait' else None
            result.append(Entry(dict(index=len(result), label=option.label, owner=option.owner,
                                     hand=option.value+cost*price, cost=cost, price=price,
                                     cell=key, kind=emitted.kind, target=emitted.target,
                                     selected=selected), emitted, forced_record))
    if sum(e.data['selected'] for e in result)!=1:
        raise ValueError('flattened menu lost or duplicated the policy selection')
    mandatory = [e for e in result if e.data['selected'] or e.data['kind']=='archer_hold']
    ordered = sorted(result, key=lambda e:(-e.data['hand'],e.data['index']))
    keep = {e.data['index'] for e in (mandatory+[e for e in ordered if e not in mandatory])[:12]}
    return ([e for e in result if e.data['index'] in keep],
            [e.data for e in result if e.data['index'] not in keep])
