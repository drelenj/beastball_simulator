"""PRISM I option evaluation from athlete observations only.

All option values in this module are PROVISIONAL - TO BE REPLACED BY ORACLE DRILL.
The caller supplies a seed for this athlete and decision, never engine state.
"""
from dataclasses import dataclass, replace
from hashlib import blake2s
from math import hypot

from . import cognition as C, cognition_rb3 as RB
from .throw_speed import release_speed
from . import paired_policy as paired

VERSION = 'individuation/2'
FOCUS_BASE_CAPACITY = 20
FOCUS_BASE_RETENTION_MS = 2000
# PROVISIONAL - TO BE REPLACED BY ORACLE DRILL.
ERROR_WIDTH = .75
SHOT_VALUE_OFFSET = -1.40
EVADE_PRESSURE_VALUE = 2.5
GOAL_CARRY_VALUE = 1.0
AREA_DISTANCE_WEIGHT = .045
AREA_INSIDE_VALUE = .85
BLOCK_DISTANCE_M = 3.
BLOCK_VALUE = .8
SUPPORT_BLOCK_VALUE = 1.3
PASS_WAIT_COST = .22
PASS_ARC_COST = .25
PASS_BOUNCE_COST = .65
PASS_LANE_GAIN = .12
PASS_WAIT_VELOCITY_MPS = 1.6
KEEPER_SET_VALUE, KEEPER_SAVE_VALUE = 1., 1.15
KEEPER_SAVE_TIME_VALUE = .6
KEEPER_SHIFT_COST = .3
ARCHER_WAIT_VALUE = .65
PURSUIT_INTERCEPT_COST = .12
ANTICIPATION_RANGE = .25
STRETCH_BELIEVED_RANGE_MARGIN = .45
STRETCH_VALUE = 13.
GRIP_VALUE = .3
GRIP_SPEED_WEIGHT = .06
LATE_REFLEX_CLOSE_M = 2.5
LATE_REFLEX_MAX_AGE_S = .6
DODGE_RANGE_M = 1.6
WRAP_TACKLE_DISTANCE_M = 2.2
WRAP_TACKLE_VALUE = .35


@dataclass(frozen=True)
class Option:
    intent: C.ActionIntent
    value: float
    owner: str
    label: str


class Menu:
    """Fresh deterministic draws of symmetric error for each valued option."""

    def __init__(self, view, selector=None, valuation=None, stages=('carrier','finishing'), reference=None):
        self.ratings = dict(view.registry_ratings)
        self.seed = view.core_entropy
        self.records = []
        self.selector = selector
        self.valuation = valuation
        self.stages = stages
        self.reference = reference

    def choose(self, name, options, *, costs=None):
        if not options:
            raise ValueError(f'{name}: no feasible option')
        if self.valuation is not None and name in self.stages:
            values = self.valuation(name,options)
            options = [replace(option,value=value) for option,value in zip(options,values,strict=True)]
        if costs is not None:
            options = [replace(option,value=option.value-cost) for option,cost in zip(options,costs,strict=True)]
        # Define the stream by the decision stage. Option enumeration comes
        # from sorted athlete tracks and fixed candidate grids.
        if len(options) == 1:
            ranked = [(options[0].value, 0, options[0])]
        else:
            entropy = blake2s(f'{self.seed}/{name}'.encode(), digest_size=8 * min(4, len(options))).digest()
            stream = int.from_bytes(entropy, 'little')
            ranked = []
            for index, option in enumerate(options):
                if index and index % 4 == 0:
                    stream = int.from_bytes(blake2s(entropy + index.to_bytes(2, 'big')).digest(), 'little')
                unit = ((stream & ((1 << 64) - 1)) >> 11) / (1 << 53)
                stream >>= 64
                spread = ERROR_WIDTH * (1 - self.ratings.get(option.owner, .7))
                ranked.append((option.value + spread * (2 * unit - 1), -index, option))
        chosen = self.selector(name, tuple(options)) if self.selector is not None else None
        if chosen is not None and not 0 <= chosen < len(options):
            raise ValueError(f'{name}: option index {chosen} is outside the menu')
        best = max(ranked)[2] if chosen is None else options[chosen]
        self.records.append({
            'stage': name,
            'owner': best.owner,
            'choice': best.label,
            'options': [(option.label, option.owner, option.value, believed)
                        for believed, _, option in ranked],
        })
        return best


def displayed(view):
    """The historical candidate builders run with their fixed provisional values."""
    return replace(view, registry_ratings=(), individual_ratings=())


def proposed(base, kind, target=None, aim=None, **kwargs):
    return replace(base, kind=kind, target=target, aim=aim, contact=None, **kwargs)


def finish(menu, view, base, tracks):
    goal_x = 100. - view.own_goal_x
    stretch = (view.role == 'field' and view.body and getattr(view, 'rb3_carrier_moves_enabled', False) and
               abs(goal_x-view.x) <= view.body.reach + STRETCH_BELIEVED_RANGE_MARGIN and abs(view.y-50.) < view.goal_radius)
    if paired.enabled(view,'carry_finish'):
        stretch = paired.stretch_available(view,paired.opponents(view,tracks))
    if stretch:
        hands = proposed(base, 'stretch', aim=(goal_x, view.y))
        alternatives = [Option(hands, STRETCH_VALUE, 'finishing', 'stretch')]
        if base.kind == 'shoot':
            alternatives.append(Option(base, STRETCH_VALUE-1., 'finishing', 'throw'))
        if paired.enabled(view,'ep_currency'):
            from .ep_currency import price
            alternatives=price(view,tracks,alternatives,{})
        base = menu.choose('scoring_technique', alternatives).intent
    if base.kind == 'stretch':
        # Aim inside the existing goal mouth. The motor limits hand reach.
        options = [Option(replace(base, aim=(base.aim[0], y)), -abs(y-view.y), 'finishing', f'stretch:{y:.2f}')
                   for y in (50., max(48., min(52., view.y)))]
        if paired.enabled(view,'ep_currency'):
            from .ep_currency import price
            options=price(view,tracks,options,{})
        return menu.choose('finishing', options).intent
    keeper = next((t for t in tracks if t.team != view.team and t.role == 'keeper'), None)
    speed = RB.shot_speed(view)
    gx = base.aim[0]
    t = RB.release_time_s(view) + abs(gx - view.x) / max(1., speed)
    if keeper and paired.enabled(view,'projected_beliefs'):
        from .turnovers import projected
        _,ky = projected(keeper,view,t)
    else:
        ky = keeper.y + keeper.vy * t if keeper else 50.
    kz = .62 * dict(getattr(view, 'body_height', ())).get(keeper.entity, 2.39) if keeper else 1.5
    plan = RB.shot_plan(view, tracks)
    if plan is None:
        return base
    field = [t for t in tracks if t.role == 'field' and t.team != view.team]
    margin = plan['margin'] if keeper else -abs(base.aim[1]-50.) * .05
    options = [Option(replace(base, speed=speed, height=plan['z']), margin, 'finishing', 'selected_lane')]
    # Reuse the historical radial envelope. Reach is a common offset for all
    # candidates and cannot bias their rank by athlete rating.
    reach = RB.keeper_lateral_reach(view, keeper) if keeper else 0.
    for dy, z in ((-2.4, .4), (2.4, .4), (0., 2.0), (0., 1.2)):
        y = 50. + dy
        if hypot(dy, z) > view.goal_radius - RB.SHOT_BALL_R_M - RB.SHOT_EDGE_M:
            continue
        if field and RB.lane_margin(view, Aim(gx, y), field, speed) < 0:
            continue
        if (gx, y) == base.aim and z == plan['z']:
            continue
        value = (hypot(y - ky, z - kz) - reach) if keeper else -abs(dy)*.05
        options.append(Option(replace(base, aim=(gx, y), height=z, speed=speed),
                              value, 'finishing', f'shot:{dy}:{z}'))
    return menu.choose('finishing', options).intent


@dataclass(frozen=True)
class Aim:
    x: float
    y: float


def passing(menu, view, base, tracks):
    if base.technique == 'quick_led' and base.speed is not None:
        return base
    receiver = next((t for t in tracks if t.entity == base.target and t.team == view.team), None)
    distance = hypot(base.aim[0] - view.x, base.aim[1] - view.y)
    from .ladder import pass_target
    nominal = pass_target(view,base.target,distance) if paired.enabled(view,"pass_speed") else release_speed(distance, view.max_throw_speed)
    choices = [Option(replace(base, speed=nominal), 1., 'passing', 'direct')]
    if receiver is None:
        return menu.choose('passing', choices).intent
    opponents = [t for t in tracks if t.team not in (view.team, 'ball') and t.role == 'field']
    use_arrival = paired.enabled(view,'pass_clearance')
    threats = paired.opponents(view,tracks) if use_arrival else opponents
    if not threats:
        return menu.choose('passing', choices).intent
    interval = round(view.core_decision_ms * (1. + .4 * (.7 - menu.ratings.get('reaction', .7))))
    release = RB.release_time_s(view)
    nominal_margin = (paired.arrival_clearance(view,base.aim,nominal,base.height,threats)
                      if use_arrival else RB.lane_margin(view,Aim(*base.aim),opponents,nominal,release))
    for label, wait, factor, height, cost in (
            ('fast', 0, 1.20, 1.6, PASS_ARC_COST),
            ('loft', 0, .88, 2.4, PASS_ARC_COST),
            ('bounce', 0, 1.10, .1075, PASS_BOUNCE_COST),
            ('wait', interval // 2, 1., 1.6, PASS_WAIT_COST)):
        if wait and hypot(receiver.vx, receiver.vy) < PASS_WAIT_VELOCITY_MPS:
            continue
        if paired.enabled(view,'projected_beliefs'):
            from .turnovers import projected
            from .throw_speed import flight_time
            aim = projected(receiver,view,release+wait/1000+flight_time(distance,nominal))
        else:
            aim = tuple(min(98., max(2., a + vel * wait / 1000))
                        for a, vel in zip(base.aim, (receiver.vx, receiver.vy)))
        if label == 'bounce':
            aim = ((view.x + 2 * aim[0]) / 3, (view.y + 2 * aim[1]) / 3)
        if not C.in_own_zone(view.team, view.x, view.y, view) and C.in_own_zone(view.team, *aim, view):
            continue
        speed = nominal if paired.enabled(view,"pass_speed") else min(view.max_throw_speed, nominal * factor)
        margin = (paired.arrival_clearance(view,aim,speed,height,threats,wait) if use_arrival
                  else RB.lane_margin(view,Aim(*aim),opponents,speed,release+wait/1000))
        if margin < 0.:
            continue
        lane_gain = min(4., margin - nominal_margin)
        intent = replace(base, aim=aim, speed=speed, height=height, wait_ms=wait,
                         technique='bounce' if label == 'bounce' else label)
        choices.append(Option(intent, 1. + PASS_LANE_GAIN * lane_gain - cost, 'passing', label))
    return menu.choose('passing', choices).intent


def evade(menu, view, base, threat, near_held, tracks=(), record=None):
    def decide(options):
        if not paired.enabled(view,'ep_currency'):
            return menu.choose(owner, options).intent
        from .ep_currency import price
        detail={}
        candidates=price(view,tracks,options,detail)
        chosen=menu.choose(owner,candidates)
        if record is not None:
            record['ep_technique']=detail['ep_options'][candidates.index(chosen)]
            record['ep_recovery'].update(detail['ep_recovery'])
        return chosen.intent
    owner = 'evasion'
    if threat is None:
        options = [Option(replace(base, contact='run_through'), 1. - view.own_balance_load, owner, 'run_through'),
                   Option(replace(base, aim=(view.x, view.y), contact='brace'), .35, owner, 'brace')]
        return decide(options)
    d = hypot(threat.x - view.x, threat.y - view.y)
    side = -1. if threat.y >= view.y else 1.
    aim = (min(99., max(1., view.x + view.attack_sign * 3.)),
           min(97., max(3., view.y + side * 4.)))
    options = [Option(replace(base, contact='run_through'), 1. - view.own_balance_load, owner, 'run_through')]
    options += [Option(replace(base, aim=aim, contact='dodge', technique=technique),
                       1.05 - abs(d - preferred) * .25, owner, technique)
                for technique, preferred in (('juke', 2.), ('spin', 1.), ('hurdle', 3.))]
    old_motion = view.core_motion
    if old_motion and old_motion[1] in ('juke', 'spin', 'hurdle'):
        _, technique, old_aim, started = old_motion
        reflex = menu.ratings.get('reflex', .7)
        age = (view.delivered_ms - started) / 1000.
        own_vx, own_vy = (view.body.vx,view.body.vy) if view.body else (0.,0.)
        closing = ((own_vx-threat.vx)*(threat.x-view.x) + (own_vy-threat.vy)*(threat.y-view.y))/max(.01,d)
        if (old_aim and old_aim != aim and 0 < age <= LATE_REFLEX_MAX_AGE_S
                and d <= LATE_REFLEX_CLOSE_M and closing > 0. and d/closing >= .55-.35*reflex):
            blended = tuple(old + reflex * (new - old) for old, new in zip(old_aim, aim))
            options.append(Option(replace(base, aim=blended, contact='dodge', technique=technique),
                                  1.15, owner, 'late_dodge_adjustment'))
    if view.body and getattr(view, 'rb3_carrier_moves_enabled', False) and threat.role == 'field':
        if d <= view.body.reach + .35:
            options.append(Option(proposed(base,'stiff_arm',threat.entity,aim, technique='stiff_arm'),
                                  1.05 if near_held else .84, owner, 'stiff_arm'))
        if view.attack_sign * (threat.x - view.x) > 0.:
            options.append(Option(proposed(base,'truck',threat.entity,(threat.x,threat.y),technique='truck'),
                                  .7 + .05 * hypot(view.body.vx,view.body.vy), owner, 'truck'))
    return decide(options)



def _record_contact_decision(record, domain, options, selected):
    contact_opts = {o.label: round(o.value, 3) for o in options if o.label.startswith('contact:')}
    if not contact_opts:
        return
    others = [o for o in options if not o.label.startswith('contact:')]
    top_other = max(others, key=lambda o: o.value) if others else None
    record['contact_decision'] = dict(
        domain=domain,
        chosen=selected.label,
        offered=contact_opts,
        top_other=top_other.label if top_other is not None else None,
        top_other_value=round(top_other.value, 3) if top_other is not None else None,
    )


def planned_read(menu, view, tracks, base, record):
    from .read_handoff import eligible_reads, diagnosis
    target = view.play_directive[1]
    aim = next((a for k,_,a,_ in record['options'] if k=='carry' and a),
               (100.-view.own_goal_x, 50.))
    pair = next((r for r in eligible_reads(view,tracks,aim) if r.runner==target),None)
    if pair is None:
        track = next((t for t in tracks if t.entity==target),None)
        reason = diagnosis(view,track)['first_failure'] if track else 'unseen'
        record['planned_read'] = dict(choice='other',runner=target,reason=reason)
        return None
    options = [Option(proposed(base,'carry',aim=aim),pair.keep,'playmaking','play:READ_KEEP'),
               Option(proposed(base,'handoff',target,pair.spot,technique='read_handoff',
                               wait_ms=round(1000*pair.exchange_s)),pair.give,'playmaking','play:READ_GIVE')]
    intent = menu.choose('carrier',options).intent
    choice = 'give' if intent.kind=='handoff' else 'keep'
    record['planned_read'] = dict(choice=choice, **pair.evidence())
    record['read_handoff'] = dict(choice=choice,reads=[pair.evidence()],keep_runner=target,
                                  selected=menu.records[-1]['choice'],path='planned')
    return intent


def carrier(menu, view, belief, tracks, base, record):
    job = getattr(view,'play_directive',None)
    opened=paired.enabled(view,'open_menu')
    search=paired.enabled(view,'reach_by_ability') or paired.enabled(view,'throw_speed_search')
    planned=job[1] if opened and job and job[0]=='READ_EXCHANGE' else None
    if not opened and job and job[0]=='READ_EXCHANGE' and paired.enabled(view,'playbook2'):
        selection = planned_read(menu,view,tracks,base,record)
        if selection is not None:
            return selection
    near = min((t for t in tracks if t.role == 'field' and t.team != view.team
                and t.entity not in view.signals.immune),
               key=lambda t: (hypot(t.x - view.x, t.y - view.y), t.entity), default=None)
    gap = hypot(near.x - view.x, near.y - view.y) if near else 99.
    pass_fix = paired.enabled(view,'pass_clearance')
    finish_fix = paired.enabled(view,'carry_finish')
    threats = paired.opponents(view,tracks) if pass_fix or finish_fix else ()
    routes = paired.near_goal_routes(view,threats,view.zone_elapsed_ms) if finish_fix else None
    from .play_options import jet_exchange_option, lane_reading_option, quick_pass_option
    exchange = jet_exchange_option(view, tracks, base) if getattr(view,'play_directive',None) else None
    choices = [exchange] if exchange is not None else []
    lane_opt = lane_reading_option(view, belief, tracks, base)
    if lane_opt is not None:
        if routes:
            if paired.enabled(view, 'carry_value'):
                lane_val = paired.continuation_points(lane_opt.value, carry_scale=view.ladder_data[1] / 5.)
            elif paired.enabled(view, 'carry_seven'):
                lane_val = view.ladder_data[1] / (1 + paired.exp(-max(-20., min(20., (lane_opt.value - 3.) / 2.))))
            else:
                lane_val = paired.continuation_points(lane_opt.value)
            lane_opt = replace(lane_opt, value=lane_val)
        choices.append(lane_opt)
    if job and job[0]=='COUNTER':
        from .play_options import counter_option
        choices.append(counter_option(view,tracks,base))
    quick_opt = quick_pass_option(view, belief, tracks, base)
    if quick_opt is not None:
        if routes:
            if paired.enabled(view, 'carry_value'):
                q_val = paired.continuation_points(quick_opt.value, carry_scale=view.ladder_data[1] / 5.)
            elif paired.enabled(view, 'carry_seven'):
                q_val = view.ladder_data[1] / (1 + paired.exp(-max(-20., min(20., (quick_opt.value - 3.) / 2.))))
            else:
                q_val = paired.continuation_points(quick_opt.value)
            quick_opt = replace(quick_opt, value=q_val)
        choices.append(quick_opt)
    reads = ()
    meshes = ()
    if paired.enabled(view, 'read_handoff') and (opened or exchange is None and not (job and job[0]=='ATTACK')):
        from .read_handoff import eligible_reads, mesh_options, current_call

        keep_aim = next((aim for kind, _, aim, _ in record['options'] if kind == 'carry'), None)
        reads = eligible_reads(view, tracks, keep_aim)
        if record.get('mesh_end') != 'read_due':
            meshes = mesh_options(view, tracks, keep_aim)
        scale = view.ladder_data[1]/5. if routes and paired.enabled(view, 'carry_value') else 1.
        for pair, aim in meshes:
            value = max(pair.give, pair.keep)
            if routes:
                value = paired.continuation_points(value, carry_scale=scale)
            choices.append(Option(proposed(base, 'carry', pair.runner, aim, technique='mesh',
                                           wait_ms=round(1000*pair.exchange_s)),
                                  value, 'playmaking', f'mesh:{pair.runner}'))
        if reads:
            if routes:
                reads = tuple(replace(read, keep=paired.continuation_points(read.keep, carry_scale=scale),
                                      give=paired.continuation_points(read.give, carry_scale=scale))
                              for read in reads)
            reference = next((r for r in reads if r.runner==planned),None) or max(reads, key=lambda read: read.give)
            for read in reads:
                choices.append(Option(proposed(base, 'handoff', read.runner, read.spot,
                                               technique='read_handoff', wait_ms=round(1000*read.exchange_s)), read.give,
                                      'playmaking', f'read_give:{read.runner}'))
    if routes:
        for aim, value, _ in routes:
            choices.append(Option(proposed(base,'carry',aim=aim),value,'playmaking','carry_mouth'))
    for kind, target, aim, value in record['options']:
        if kind not in ('carry', 'pass', 'handoff', 'shoot', 'retain'):
            continue
        if kind == 'pass' and aim and not C.in_own_zone(view.team, view.x, view.y, view) and C.in_own_zone(view.team,*aim,view):
            mate=next((t for t in tracks if t.entity==target),None)
            if not search or not mate or C.in_own_zone(view.team,mate.x,mate.y,view):
                continue
            aim=(mate.x,mate.y)
        intent = proposed(base, kind, target, aim)
        value += SHOT_VALUE_OFFSET if kind == 'shoot' else 0.
        if kind == 'pass' and pass_fix:
            speed = release_speed(hypot(aim[0]-view.x,aim[1]-view.y),view.max_throw_speed)
            if paired.enabled(view,"pass_speed"):
                from .ladder import pass_target
                speed = pass_target(view,target,hypot(aim[0]-view.x,aim[1]-view.y))
            margin = paired.arrival_clearance(view,aim,speed,intent.height,threats)
            if margin < 0. and not paired.enabled(view,'reach_by_ability'):
                continue
            value += .12 * min(6.,margin)
        if routes:
            if paired.enabled(view, 'carry_value'):
                value = (paired.shot_points(view, RB.shot_plan(view, tracks), scoring_table=True)
                         if kind == 'shoot' else paired.continuation_points(
                             value, carry_scale=view.ladder_data[1] / 5.))
            elif paired.enabled(view,'carry_seven'):
                from .ladder import release_points
                distance = hypot(100.-view.own_goal_x-view.x,50.-view.y)
                reward = release_points(view,distance) if kind=='shoot' else view.ladder_data[1]
                value = reward / (1+paired.exp(-max(-20.,min(20.,(value-3.)/2.))))
            else:
                value = (paired.shot_points(view,RB.shot_plan(view,tracks)) if kind=='shoot'
                     else paired.continuation_points(value))
            if kind == 'carry' and reads:
                choices.append(Option(intent, reference.keep, 'playmaking', 'read_keep'))
                continue
            if kind=='carry':
                # Keep the prior diversion or Evasion option available at the
                # value of continuing, while full mouth routes use points.
                choices.append(Option(intent,value,'playmaking','carry_diversion'))
                if gap < 4. or view.own_held:
                    choices.append(Option(replace(intent,technique='evade'),value,'playmaking','evade'))
                continue
        if reads and (kind == 'carry' or kind == 'retain' and keep_aim is None):
            choices.append(Option(intent, reference.keep, 'playmaking', 'read_keep'))
            continue
        choices.append(Option(intent, value, 'playmaking', f'{kind}:{target or ""}'))
        if kind == 'carry':
            direct, _ = RB.carrier_to_goal(displayed(view), belief, intent, {})
            if direct != intent:
                choices.append(Option(direct, value + GOAL_CARRY_VALUE, 'playmaking', 'carry_goal'))
        if kind == 'carry' and (gap < 4. or view.own_held):
            choices.append(Option(replace(intent, technique='evade'), value + EVADE_PRESSURE_VALUE * max(0.,1-gap/4.),
                                  'playmaking', 'evade'))
    goal = 100. - view.own_goal_x
    if (view.role == 'field' and view.body and getattr(view,'rb3_carrier_moves_enabled',False)
            and abs(goal-view.x) <= view.body.reach + STRETCH_BELIEVED_RANGE_MARGIN and abs(view.y-50.) < view.goal_radius
            and not finish_fix and not any(choice.intent.kind == 'shoot' for choice in choices)):
        choices.append(Option(proposed(base,'stretch',aim=(goal,view.y)),STRETCH_VALUE,
                              'playmaking','commit_scoring_attempt'))
    if finish_fix and routes and paired.stretch_available(view,threats):
        bonus = (3.75 * view.ladder_data[1] / 5. if paired.enabled(view, 'carry_value')
                 else view.ladder_data[1] if paired.enabled(view, 'carry_seven') else 3.75)
        choices.append(Option(proposed(base,'stretch',aim=(goal,view.y)),bonus,
                              'playmaking','commit_scoring_attempt'))
    from .contact_layer import archer_draw_response_options, carrier_contact_options
    # D3/D4: anchor contact and Archer responses on plain carry (not boosted evade/carry_goal) so they never suppress passes.
    plain_carries = [c.value for c in choices if c.intent.kind == 'carry'
                     and c.label in ('carry:', 'carry_diversion', 'carry_lane_called', 'carry_lane_gap', 'read_keep')]
    carry_anchor = max(plain_carries, default=max((c.value for c in choices if c.intent.kind == 'carry'), default=2.0))
    contact_opts = carrier_contact_options(view, belief, tracks, base, base_carry_value=carry_anchor)
    if contact_opts:
        choices.extend(contact_opts)
    archer_opts = archer_draw_response_options(view, belief, tracks, base, base_carry_value=carry_anchor)
    if archer_opts:
        choices.extend(archer_opts)
    if paired.enabled(view,'carrier_boundary'):
        from .turnovers import LOST_POSSESSION_VALUE, boundary_risk
        choices = [replace(option,value=LOST_POSSESSION_VALUE)
                   if option.intent.kind == 'carry' and boundary_risk(view,option.intent.aim)
                   else option for option in choices]
        if view.body and boundary_risk(view,(view.x,view.y)) and RB.is_pressured(view,threats):
            # The two reactions use the current best continuation value.
            # No bonus rewards an edge approach or penalizes accepting contact.
            value = max((option.value for option in choices if option.intent.kind == 'carry'
                         and not boundary_risk(view,option.intent.aim)), default=0.)
            inside = (min(95.,max(5.,view.x)),min(95.,max(5.,view.y)))
            choices.extend((Option(proposed(base,'carry',aim=inside),value,'playmaking','cut_inside'),
                            Option(proposed(base,'carry',aim=(view.x,view.y)),value,'playmaking','brace')))
    ep=paired.enabled(view,'ep_currency')
    if search and not ep:
        from .throw_search import prepare
        choices=prepare(view,tracks,choices,record,threats,belief.own_feedback)
    if opened and not search:
        distinct={}
        for o in choices:
            if (o.intent.target,'red') in view.status_indicators:
                continue
            key=(o.intent.kind,o.intent.target) if o.intent.kind in ('pass','handoff') else o.intent
            if key not in distinct or o.value>distinct[key].value:
                distinct[key]=o
        choices=list(distinct.values())
    if not ep and planned and any(pair.runner==planned for pair in reads):
        choices=[replace(o,value=o.value+.75) if o.label in ('read_keep',f'read_give:{planned}') else o for o in choices]
    if not choices:
        choices.append(Option(proposed(base, 'retain'), 0., 'playmaking', 'retain'))
    if job and job[0]=='ATTACK':
        from .attack_options import select
        selected = select(menu,view,tracks,base,record,choices)
    else:
        if ep:
            from .ep_currency import price
            choices=price(view,tracks,choices,record)
        selected = menu.choose('carrier', choices)
    if ep:
        record['ep_selected']=next(row for row in record['ep_options'] if row[:2]==(selected.label,selected.value))
    if ep and reads:
        # Keep the exchange diagnostic in the same units as its decision.
        # Canonicalize only the public replay witness across libm versions.
        # The draw above and the private reliability record retain full precision.
        values={o[0]:round(o[1], 10) for o in record['ep_options']}
        reads=tuple(replace(r,give=values.get('read_give:'+r.runner),
                            keep=values.get('read_keep')) for r in reads)
    if meshes:
        chose_mesh = selected.label.startswith('mesh:')
        record['read_handoff_mesh'] = dict(offered=[pair.runner for pair, _ in meshes],
                                           chosen=selected.intent.target if chose_mesh else None,
                                           meet_in_ms=selected.intent.wait_ms if chose_mesh else None,
                                           call_id=current_call(view, selected.intent.target).run_id if chose_mesh else None)
    if planned:
        pair=next((r for r in reads if r.runner==planned),None)
        if pair:
            outcome='give' if selected.label==f'read_give:{planned}' else 'keep' if selected.label=='read_keep' else 'other'
            record['planned_read']=dict(choice=outcome,**pair.evidence())
            if outcome=='give':
                record['read_handoff']=dict(choice=outcome,reads=[pair.evidence()],keep_runner=planned,
                                            selected=selected.label,path='planned')
        else:
            from .read_handoff import diagnosis
            track=next((t for t in tracks if t.entity==planned),None)
            record['planned_read']=dict(choice='other',runner=planned,reason=diagnosis(view,track)['first_failure'] if track else 'unseen')
    if reads and 'read_handoff' not in record:
        read_choice = ('keep' if selected.label == 'read_keep' else
                       'give' if selected.label.startswith('read_give:') else 'other')
        record['read_handoff'] = dict(reads=[read.evidence() for read in reads],
                                      keep_runner=reference.runner, choice=read_choice,
                                      selected=selected.label,
                                      path='called' if record.get('mesh_end') == 'read_due' and
                                      any(read.runner == view.read_mesh.runner for read in reads) else 'immediate')
    _record_contact_decision(record, 'carrier', choices, selected)
    picked = selected.intent
    finish_eta = None
    if selected.label == 'carry_mouth':
        finish_eta = min(duration for aim, _, duration in routes if aim == picked.aim)
    elif finish_fix and picked.kind == 'stretch':
        finish_eta = .30
    # Keep the existing exit if the perceived scoring route has insufficient
    # time. The official zone clock still adjudicates the live race.
    context = {} if finish_eta is None else {'planned_finish_eta_s': finish_eta}
    if search and picked.kind in ('pass','shoot'):
        return picked
    if selected.label == 'play:JET_EXCHANGE':
        return picked
    picked, _ = RB.zone_behavior(displayed(view), belief, picked, context)
    if picked.kind == 'pass':
        return passing(menu, view, picked, tracks)
    if picked.kind in ('shoot', 'stretch'):
        return finish(menu, view, picked, tracks)
    if picked.kind == 'carry' and selected.label != 'brace' and not selected.label.startswith('contact:') and (picked.technique == 'evade' or view.own_held):
        picked = evade(menu, view, picked, near if gap < 4. else None, bool(view.own_held), tracks, record)
    if (paired.enabled(view,'boundary_guard') and picked.aim is not None
            and picked.kind in ('carry','truck','position','stiff_arm')):
        picked = replace(picked,aim=RB.keep_in(view,picked.aim) if paired.enabled(view,"braking") else paired.boundary_aim(view,picked.aim))
    return picked


def defender(menu, view, belief, tracks, base, record):
    opps = [t for t in tracks if t.team not in (view.team, 'ball') and t.role == 'field']
    nearest = min(opps, key=lambda t: (hypot(t.x-view.x,t.y-view.y),t.entity), default=None)
    dist = hypot(nearest.x-view.x,nearest.y-view.y) if nearest else 25.
    inside = C.in_own_zone(view.team,view.x,view.y,view)
    area = C.position_from_belief(view, view.x, True)
    options = [Option(proposed(base,'position',aim=area),
                      .5 + AREA_DISTANCE_WEIGHT * dist + (AREA_INSIDE_VALUE if inside else 0.),
                      'zone_coverage','area')]
    directive = getattr(view,'play_directive',None)
    allow_press = True
    option = None
    if directive:
        from .play_options import directive_option
        option, allow_press = directive_option(view,belief,tracks,base,record)
        if option is not None:
            options.append(option)
    own_hold = view.own_hold_target
    evidence = paired.enabled(view,'fresh_takedown')
    holder = paired.fresh_ball_holder(view,belief,tracks) if evidence else None
    if getattr(view,'release_cue',None):
        if holder==view.release_cue:
            holder=None
        if own_hold==view.release_cue:
            own_hold=None
    for kind, target, aim, value in record['options']:
        if kind == 'press' and not allow_press:
            continue
        if kind in ('mark','press','receive','pursue'):
            options.append(Option(proposed(base,kind,target,aim),value,'defending',kind))
        if kind == 'press' and target:
            opponent = next((t for t in opps if t.entity == target), None)
            from .contact_layer import (
                defender_block_shed_options,
                defender_carrier_contact_options,
                enabled as contact_on,
            )
            if contact_on(view) and opponent is not None:
                if not evidence or holder == target:
                    c_opts = defender_carrier_contact_options(view, tracks, base, opponent, value)
                    if c_opts:
                        options.extend(c_opts)
                    else:
                        options.append(Option(replace(proposed(base,kind,target,aim),contact='wrap'),value + .2,'defending','wrap'))
                shed_opts = defender_block_shed_options(view, tracks, base, opponent, value)
                if shed_opts:
                    options.extend(shed_opts)
            else:
                if not evidence or holder == target:
                    options.append(Option(replace(proposed(base,kind,target,aim),contact='wrap'),value + .2,'defending','wrap'))
                if (not evidence or holder == target) and opponent and hypot(opponent.x-view.x, opponent.y-view.y) < WRAP_TACKLE_DISTANCE_M:
                    options.append(Option(replace(proposed(base,'tackle',target,aim),contact='takedown'),
                                          value + WRAP_TACKLE_VALUE,'defending','commit_takedown'))
    carrier_id = (record.get('believed_carrier') or (None,))[0]
    if nearest and nearest.entity != carrier_id and dist <= BLOCK_DISTANCE_M and getattr(view,'rb3_handoff_block_enabled',False):
        options.append(Option(proposed(base,'block',nearest.entity,(view.own_goal_x,50.)),BLOCK_VALUE,'defending','block'))
    held = next((t for t in opps if t.entity == own_hold),None)
    if held and (not evidence or holder == held.entity):
        options = []
        for style in ('wrap','takedown'):
            for grip in ('upper','lower'):
                value = .9 + (1. - view.own_balance_load if style == 'takedown' else view.own_balance_load)
                running = hypot(held.vx, held.vy)
                value += GRIP_SPEED_WEIGHT * running if grip == 'lower' else GRIP_VALUE
                options.append(Option(replace(proposed(base,'tackle',held.entity,(held.x,held.y)),
                                              contact=style, technique=grip),value,'takedown',f'{style}:{grip}'))
        return menu.choose('takedown',options).intent, 'defending'
    from .contact_layer import offball_hand_options
    has_def_block = any(o.label == 'block' for o in options)
    if carrier_id != (nearest.entity if nearest else None):
        options.extend(offball_hand_options(view, belief, tracks, base, owner='defending',
                                            base_value=.85, contest=False, has_block_option=has_def_block))
    selected = menu.choose('defense',options)
    def_dom = ('defender_carrier' if any(o.label in ('contact:contain','contact:drive','contact:hit_stick') for o in options)
               else 'defender_block' if any(o.label.startswith('contact:shed:') for o in options)
               else 'offball')
    _record_contact_decision(record, def_dom, options, selected)
    if option is not None:
        return selected.intent, selected.owner
    result, _ = RB.defender_baseline(displayed(view),belief,selected.intent,{})
    return result, selected.owner


def keeper_options(menu, view, base, belief=None):
    original = base.auxiliary
    center = (view.own_goal_x + view.attack_sign * 2., 50.)
    if getattr(view,'play_directive',None) and view.play_directive[0]=='CENTRAL_RETURN' and original.kind!='save':
        cover=replace(base,auxiliary=replace(original,kind='position',target=center))
        return menu.choose('keeper',[Option(cover,KEEPER_SET_VALUE,'goalkeeping','play:CENTRAL_RETURN'),
                                     Option(base,0.,'goalkeeping','position')]).intent
    if original.kind == 'save':
        window = (original.intercept_window_ms[1]-view.delivered_ms)/1000.
        poised = replace(original, kind='position', target=center, course=())
        options = [Option(base, KEEPER_SAVE_VALUE + KEEPER_SAVE_TIME_VALUE * min(window,.6), 'goalkeeping','save'),
                   Option(replace(base, auxiliary=poised), KEEPER_SET_VALUE,'goalkeeping','set')]
        if paired.enabled(view,'keeper_menu') and view.body:
            from b1.emergence_intents import plan_keeper_motor
            command=plan_keeper_motor(original,view.body,now_ms=view.delivered_ms,reach_factor=.9,
                pushoff_fraction=.4,extension_fraction=.3,launch_min_s=.1,dive_hand_fraction=.3,match_lean=True)
            if command.kind in ('step','approach','launch'):
                options=options[:1]
                if len(original.course)>2:
                    later=replace(original,course=original.course[1:])
                    options.append(Option(replace(base,auxiliary=later),options[0].value,'goalkeeping','next_intercept'))
    elif original.kind == 'position':
        resting = replace(original, kind='hold', target=(view.x,view.y))
        gap = hypot(original.target[0]-view.x,original.target[1]-view.y)
        options = [Option(base, KEEPER_SET_VALUE, 'goalkeeping','position'),
                   Option(replace(base, auxiliary=resting),KEEPER_SET_VALUE-KEEPER_SHIFT_COST*min(3.,gap),
                          'goalkeeping','hold')]
    else:
        options = [Option(base,KEEPER_SET_VALUE,'goalkeeping','hold')]
    if original.kind=='position' and paired.enabled(view,'keeper_settle') and view.ball_course and view.signals.direct_team not in (None,view.team):
        c=view.ball_course
        x,y = c.x,c.y
        if paired.enabled(view,'projected_beliefs'):
            from .turnovers import projected_course
            x,y = projected_course(c,view)
        depth=max(1.,min(4.,abs(x-view.own_goal_x)*.25))
        if hypot(x-view.own_goal_x,y-50.)<=40.:
            target=(view.own_goal_x+view.attack_sign*depth,50.+(y-50.)*depth/max(1.,abs(x-view.own_goal_x)))
            if paired.enabled(view,'keeper_plant') and belief is not None:
                holder = paired.fresh_ball_holder(view,belief,belief.tracks)
                if holder in view.visible_windups and view.recognized_ball in (None,'held'):
                    planted = replace(base,auxiliary=replace(original,target=(view.x,view.y)))
                    return menu.choose('keeper',[Option(planted,KEEPER_SET_VALUE,'goalkeeping','plant')]).intent
            if hypot(view.x-target[0],view.y-target[1])<.5:
                target=(view.x,view.y)
            options=[Option(replace(base,auxiliary=replace(original,target=target)),KEEPER_SET_VALUE,'goalkeeping','settle')]
    return menu.choose('keeper', options).intent


def future_course(belief, rating):
    course = belief.ball_course
    if course is None:
        return belief
    factor = 1. - ANTICIPATION_RANGE * (.70-rating)
    return replace(belief, ball_course=replace(course, vy=course.vy * factor, vz=course.vz * factor))


def decide(view, belief, *, selector=None, learned_values=None):
    raw_view, raw_belief = view, belief
    if paired.enabled(view,'projected_beliefs'):
        from .turnovers import planning_belief
        view, belief = planning_belief(view,belief)
    intent, record = _decide(view,belief,selector=selector,learned_values=learned_values)
    if intent.contact in ('wrap','takedown'):
        stages = {m['stage']:m['choice'] for m in record.get('core_menus',())}
        path = ('defender_baseline' if record.get('rb36') else
                'prism_defender_menu' if 'takedown' in stages or stages.get('defense') in ('wrap','commit_takedown')
                else 'other')
        if paired.enabled(raw_view,'takedown_gate'):
            from .turnovers import gate_contact
            gated = gate_contact(raw_view,raw_belief,intent)
        else:
            gated = intent
        if any(paired.enabled(raw_view,key) for key in ('projected_beliefs','takedown_gate')):
            record = dict(record, contact_issue=(path,intent.contact,intent.target,gated!=intent))
        intent = gated
    neutral = getattr(raw_view,'neutral_line',None)
    if neutral is not None and intent.aim is not None and intent.kind in (*RB.MOVES,'tackle'):
        line, sign = neutral
        x,y = intent.aim
        intent = replace(intent,aim=(line+sign*max(.5,sign*(x-line)),y))
    return intent, record


def directive_record(view, menu):
    return dict(job=view.play_directive[0],
                offered=any(o[0].startswith('play:') for r in menu.records for o in r['options']),
                chosen=any(r['choice'].startswith('play:') for r in menu.records),
                choice=menu.records[-1]['choice'] if menu.records else None,
                protected=view.play_directive[1] if view.play_directive[0]=='BLOCK' else None,
                snap_flight=bool(getattr(view,'snap_flight_receiver',None)))


def _decide(view, belief, *, selector=None, learned_values=None):
    if view.observation_id != belief.observation_id:
        raise ValueError('belief/view provenance mismatch')
    baseline = displayed(view)
    if (view.restart or view.hunt and not view.hunt_cleared or view.bench_role or
            view.signals.phase != 'live' or getattr(view, 'snap_hold', False)):
        from . import cognition_v3
        base, record = RB.adjust(baseline, belief, *cognition_v3.decide(baseline, belief))
        if not view.restart or not getattr(view,'play_directive',None):
            return base, record
        from .play_options import directive_option
        coached, _ = directive_option(view,belief,belief.tracks,base,record)
        if coached is None:
            return base, record
        menu = Menu(view,selector)
        chosen = menu.choose('pre_snap',[coached,Option(base,0.,coached.owner,'formation_hold')])
        return chosen.intent, dict(record,core_menus=menu.records,
                                  play_directive=directive_record(view,menu))
    valuation = (None if learned_values is None else
                 lambda stage,options: learned_values.score(stage,view,belief,options))
    menu = Menu(view, selector, valuation, getattr(learned_values, 'stages', ('carrier','finishing')),
                getattr(learned_values, 'reference', None))
    if view.role == 'archer' and view.archer_cycle_ms:
        if view.archery_budget and 'blitz_archery_agents' in view.paired_fixes:
            from .blitz_archery import choose
            return choose(baseline,belief,menu)
        candidates, record = C.archer_cycle_options(baseline,belief)
        options = [Option(intent,value,'disruption',label) for intent,value,label in candidates]
        intent = menu.choose('archer_cycle',options).intent
        return intent, dict(record, core_menus=menu.records, prism_agent='disruption')
    if view.pending_command_id or view.role == 'keeper' and not view.holds_ball:
        forecast = belief
        course = belief.ball_course
        if view.role == 'keeper' and course and course.vx * view.attack_sign < 0:
            forecast = future_course(belief, menu.ratings.get('anticipation',.7))
        base, record = C.decide_v2(baseline,forecast)
        if view.role == 'keeper' and base.auxiliary:
            base = keeper_options(menu,view,base,belief)
        if view.role == 'archer' and base.kind == 'release_arrow':
            base = menu.choose('archer_release', [
                Option(base,1.,'disruption','release'),
                Option(replace(base,kind='continue_current'),ARCHER_WAIT_VALUE,'disruption','wait')]).intent
        return base, dict(record, core_menus=menu.records, prism_agent={'keeper':'goalkeeping','archer':'disruption'}.get(view.role,'playmaking'))
    base, record = C._base_decide(baseline,belief,compact=True)
    base = replace(base,period=view.signals.period)
    tracks = tuple(t for t in belief.tracks if 0 <= view.delivered_ms-t.captured_ms <= belief.max_track_age_ms)
    mesh = getattr(view, 'read_mesh', None)
    if mesh is not None and view.holds_ball and paired.enabled(view, 'read_handoff'):
        from .read_handoff import continue_mesh

        aim, reason = continue_mesh(view, mesh, tracks)
        if aim is not None:
            intent = proposed(base, 'carry', mesh.runner, aim, technique='mesh')
            intent, _ = RB.zone_behavior(baseline, belief, intent, {})
            if paired.enabled(view, 'boundary_guard') and intent.aim is not None:
                aim = (RB.keep_in(view, intent.aim) if paired.enabled(view, 'braking') else
                       paired.boundary_aim(view, intent.aim))
                intent = replace(intent, aim=aim)
            if intent.kind == 'carry' and intent.technique == 'mesh':
                return intent, dict(record, prism_agent='playmaking', core_menus=[], mesh_continue=True)
            reason = 'zone_exit'
        record['mesh_end'] = reason
    commitment = getattr(view, 'read_run', None)
    if commitment is not None and paired.enabled(view, 'read_handoff'):
        from .read_handoff import continue_run

        holder = (record.get('believed_carrier') or (None,))[0]
        active, reason = continue_run(view, commitment, holder, tracks)
        if active is not None:
            intent = proposed(base, 'support', active.carrier, active.plan.aim, technique='run_by')
            intent, _ = RB.zone_behavior(baseline, belief, intent, {})
            return intent, dict(record, prism_agent='playmaking', core_menus=[], run_by_plan=active,
                                final_selection=[intent.kind,intent.target,intent.aim,intent.contact])
        record['run_by_end'] = reason
    if view.holds_ball:
        intent, agent = carrier(menu,view,belief,tracks,base,record), 'playmaking'
    elif view.role == 'archer':
        eligible = {t.entity:t for t in tracks}
        options = [Option(proposed(base,k,t,a),value,'disruption',f'{k}:{t or ""}')
                   for k,t,a,value in record['options'] if k != 'draw_release' or getattr(view,'freezes_left',1)]
        intent = menu.choose('archer',options).intent
        if intent.target in eligible:
            target = eligible[intent.target]
            intent = replace(intent,aim_vel=(target.vx,target.vy))
        agent = 'disruption'
    elif record.get('believed_carrier') is None:
        agent = 'in_air_ball_pursuit' if belief.ball_course and belief.ball_course.z > .45 else 'live_ball_pursuit'
        options = []
        for k,t,a,v in record['options']:
            if k == 'pursue' and a and belief.ball_course and not paired.enabled(view,'projected_beliefs'):
                trust = 1. - ANTICIPATION_RANGE * (.7 - menu.ratings.get('anticipation',.7))
                course = belief.ball_course
                a = (course.x + (a[0]-course.x)*trust, course.y + (a[1]-course.y)*trust)
            options.append(Option(proposed(base,k,t,a),v,agent,k))
            if k == 'pursue' and a and belief.ball_course and agent == 'in_air_ball_pursuit':
                course = future_course(belief,menu.ratings.get('anticipation',.7)).ball_course
                flight = min(.8, RB.flight_horizon(course))
                if paired.enabled(view,'projected_beliefs'):
                    from .turnovers import projected_course
                    landing = tuple(max(1.,min(99.,coord)) for coord in projected_course(belief.ball_course,view,flight))
                else:
                    landing = (max(1.,min(99.,course.x + flight * course.vx)),
                               max(1.,min(99.,course.y + flight * course.vy)))
                options.append(Option(proposed(base,k,t,landing),v-PURSUIT_INTERCEPT_COST,agent,'landing'))
        improved = base
        if base.kind not in ('pursue', 'receive'):
            improved, _ = RB.missed_ball_pursuit(baseline,belief,base,{})
        if improved != base:
            options.append(Option(improved,4.,agent,'intercept'))
        if getattr(view,'play_directive',None):
            from .play_options import directive_option
            option,_ = directive_option(view,belief,tracks,base,record)
            if option is not None:
                options.append(option)
        from .contact_layer import offball_hand_options
        options.extend(offball_hand_options(view, belief, tracks, base, owner=agent, base_value=1.2, contest=True))
        selected = menu.choose(agent,options)
        _record_contact_decision(record, 'offball', options, selected)
        intent = selected.intent
    elif view.signals.passive_team != view.team:
        intent, agent = defender(menu,view,belief,tracks,base,record)
    else:
        agent = 'playmaking'
        choices = [Option(proposed(base,k,t,a),v,agent,k) for k,t,a,v in record['options']]
        screen = None
        if paired.enabled(view, 'read_handoff'):
            from . import read_handoff

            carrier_id = record['believed_carrier'][0]
            teammate = next((t for t in tracks if t.entity == carrier_id and t.team == view.team), None)
            if teammate is not None:
                screen = read_handoff.screen(view, tracks, teammate)
                support = read_handoff.support(view, tracks, teammate)
                if support:
                    plan, value = support
                    choices.append(Option(proposed(base, 'support', teammate.entity, plan.aim, technique='run_by'),
                                          value, agent, 'run_by'))
        if screen:
            choices.append(Option(proposed(base, 'block', *screen, technique='read_handoff_screen'),
                                  SUPPORT_BLOCK_VALUE, agent, 'block'))
        else:
            blocked, _ = RB.choose_block(baseline,belief,base,record)
            if blocked != base:
                choices.append(Option(blocked,SUPPORT_BLOCK_VALUE,agent,'block'))
        if getattr(view,'play_directive',None):
            from .play_options import directive_option
            option,_ = directive_option(view,belief,tracks,base,record)
            if option is not None:
                choices.append(option)
        from .contact_layer import offball_hand_options
        has_blk = any(o.label == 'block' or o.label.startswith(('play:BLOCK', 'play:LANE_')) for o in choices)
        choices.extend(offball_hand_options(view, belief, tracks, base, owner='playmaking',
                                            base_value=1.0, contest=False, has_block_option=has_blk))
        selected = menu.choose('support',choices)
        if paired.enabled(view, 'read_handoff') and (screen or selected.label == 'run_by'):
            record['read_handoff_support'] = dict(screen=screen[0] if screen else None, selected=selected.label)
            if selected.label == 'run_by':
                deadline = view.delivered_ms + round(1000*(plan.travel_s + read_handoff.exchange_seconds(view)))
                record['run_by_plan'] = read_handoff.RunCommit(teammate.entity, deadline, plan)
        _record_contact_decision(record, 'offball', choices, selected)
        intent = selected.intent
    if getattr(view,'play_directive',None):
        record['play_directive'] = directive_record(view,menu)
    active_job = record.get('play_directive',{})
    coached_route = active_job.get('chosen') and (
        active_job.get('job') == 'JET_CROSS'
        or active_job.get('job') == 'VERT' and view.play_directive[2][1] == 1.)
    if not view.holds_ball and view.role == 'field' and not coached_route:
        # Transit and pursuit still obey the same existing zone exit policy.
        intent, _ = RB.zone_behavior(baseline,belief,intent,{})
    return intent, dict(record, core_menus=menu.records, prism_agent=agent,
                        final_selection=[intent.kind,intent.target,intent.aim,intent.contact])
