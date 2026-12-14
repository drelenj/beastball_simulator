"""BLITZ-1 experimental Archer decisions. Inputs are public budgets and athlete beliefs."""
from dataclasses import dataclass, replace

BUDGET = 'blitz_freeze_budget'
LEGALITY = 'blitz_release_budget'
IMPACT = 'blitz_impact_cost'
TEAM_IMMUNITY = 'blitz_team_immunity'
DRAW_LIMIT = 'blitz_draw_limit'
LEAD = 'blitz_arrow_lead'
PRICE = 'blitz_shadow_price'
AGENTS = 'blitz_archery_agents'
REFUND = 'blitz_period_refund'
SWITCHES = (BUDGET, LEGALITY, IMPACT, TEAM_IMMUNITY, DRAW_LIMIT, LEAD, PRICE, AGENTS, REFUND)

ARROWS_PER_POSSESSION = 5
REGULATION_POINTS = 5
OVERTIME_POINTS = 3
CARRIER_COST = 2
OPPORTUNITIES_PER_POSSESSION = .45
PRIOR_POSSESSION_MS = 11000
# The existing maximum carrier strike value is 3 for a two-point strike.
REFERENCE_PER_POINT = 3. / CARRIER_COST


@dataclass(frozen=True)
class PublicBudget:
    remaining_ms: int
    balances: tuple[tuple[str, int, int], ...]
    mean_possession_ms: float

    def remaining(self, team):
        return next((arrows, points) for side, arrows, points in self.balances if team == side)


def shadow_price(points, remaining_ms, mean_possession_ms, reference=REFERENCE_PER_POINT):
    opportunities = OPPORTUNITIES_PER_POSSESSION * max(0, remaining_ms) / mean_possession_ms
    return reference * max(0., 1. - points / opportunities) if opportunities else 0.


def bow_accuracy(attributes):
    # Keep one backing value in the frozen physical substrate and fatigue model.
    return attributes.archery_accuracy


def release_pass_receiver(ball, pass_mode):
    return ball.intended if ball.mode==pass_mode and ball.carrier is None else None


def draw_limit_ms(strength):
    return round(4500 * (1 + .6 * (strength - .70)))


def choose_groups(menu, options, waits, *, price_after=None):
    """Each child can decline to nominate a strike. Only Archery emits a motor action.

    There is at most one carrier. Including the common no-action value in the
    child comparison makes Disruption quality observable even in that unary case.
    An abstention is private to the child and does not duplicate a physical hold.
    """
    alternatives = []
    if waits:
        alternatives.append(menu.choose('archery_wait', waits))
    for owner in ('disruption', 'suppression'):
        subset = [o for o in options if o.owner == owner]
        if subset:
            abstain = replace(subset[0],intent=None,value=0.,label=f'{owner}:no_nomination')
            if price_after is None:
                candidate = menu.choose(owner, [abstain, *subset])
            else:
                cost = CARRIER_COST if owner == 'disruption' else 1
                candidate = menu.choose(owner, [abstain, *subset],
                                        costs=[0., *([cost*price_after]*len(subset))])
            if candidate.label != abstain.label:
                alternatives.append(candidate)
    return menu.choose('archery', [replace(o, owner='archery') for o in alternatives])


def choose(view, belief, menu):
    from . import cognition as C
    from .prism_core import Option

    flags = view.paired_fixes
    base, record = C._base_decide(replace(view, pending_command_id=None), belief, compact=True)
    pending = view.pending_kind == 'draw_release'
    ready = pending and view.delivered_ms >= view.pending_release_ms
    v2 = 'drill_v2' in flags
    correct_strikes = v2 and not pending
    # Pending values were corrected and priced at nomination. The menu
    # still draws its normal decision error against the abort option.
    locked = getattr(view, 'pending_strike_value', None) if v2 and pending else None
    if v2 and pending:
        menu.stages = ()
    carrier = record['believed_carrier']
    holder = carrier[0] if carrier and view.recognized_ball in ('held',None) else None
    public = view.archery_budget
    arrows, points = public.remaining(view.team)
    reference = menu.reference if 'drill_v2_vref' in flags else REFERENCE_PER_POINT
    price = shadow_price(points, public.remaining_ms, public.mean_possession_ms, reference) if PRICE in flags else 0.
    tracks = {t.entity:t for t in belief.tracks}

    def action(kind, target=None, aim=None, velocity=None):
        return replace(base, kind=kind,target=target,aim=aim,aim_vel=velocity,
                       period=view.signals.period,related_command_id=view.pending_command_id)

    rest = 'abort_draw' if pending else 'archer_hold'
    waits = [Option(action(rest,view.pending_target),0.,'archery',rest)]
    options = []
    for kind, target, aim, value in record['options']:
        if v2 and pending and target != view.pending_target:
            continue
        if kind != 'draw_release' or not arrows:
            continue
        cost = CARRIER_COST if target == holder else 1
        if points < (cost if LEGALITY in flags else 1):
            continue
        owner = 'disruption' if target == holder else 'suppression'
        if PRICE not in flags:
            from .archer_cycle import opportunity_cost
            from math import hypot
            value -= opportunity_cost(arrows,points,public.remaining_ms,sum(view.archer_cycle_ms),
                                      hypot(aim[0]-view.x,aim[1]-view.y))
        if not correct_strikes:
            value -= cost * price
        if locked is not None:
            owner, value = locked
        track = tracks[target]
        if pending and target == view.pending_target:
            if ready:
                if not v2:
                    waits.append(Option(action('continue_current',target),0.,'archery','keep_aiming'))
                kind = 'release_arrow'
            else:
                kind = 'continue_current'
        options.append(Option(action(kind,target,aim,(track.vx,track.vy)),value,owner,f'{kind}:{target}'))
    command = getattr(view,'play_directive',None)
    if command and command[0]=='SAVE_BUDGET':
        options=[]
        waits=waits[:1]
    if not pending and command and command[0]=='ARCHER_FRONT':
        from .rulebook.book22 import archer_options
        options = archer_options(command,tracks,holder,options,view.attack_sign)
    if AGENTS in flags:
        inherited = menu.ratings.get('disruption',.70)
        menu.ratings.setdefault('archery',inherited)
        menu.ratings.setdefault('suppression',inherited)
        if correct_strikes:
            # The child uses gross values once, then pays the public opportunity cost.
            selected = choose_groups(menu,options,waits,price_after=price)
        else:
            selected = choose_groups(menu,options,waits)
    else:
        selected = menu.choose('archer_cycle',[replace(o,owner='disruption') for o in waits+options])
    child = None
    if selected.intent.kind in ('draw_release','release_arrow'):
        child = 'disruption' if selected.intent.target == holder else 'suppression'
    result = dict(record,core_menus=menu.records,prism_agent=selected.owner,archery_commit=child)
    if correct_strikes and child:
        nomination = next(r for r in menu.records if r['stage'] == child)
        value = next(value for label, _, value, _ in nomination['options'] if label == selected.label)
        result['drill_strike_value'] = child, value
    return selected.intent, result
