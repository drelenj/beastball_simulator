"""RB-3.48 exchange planning from self knowledge and perceived tracks."""
from dataclasses import dataclass, replace
from math import ceil, hypot, sqrt
from typing import NamedTuple

from . import cognition as C, cognition_rb3 as RB
from .paired_policy import enabled, opponents
from .turnovers import projected

# Relative speed as a fraction of the runner's individual top speed.
PASSING_SHARE = .25
APPROACH_EXTRA_S = 1.


@dataclass(frozen=True)
class Read:
    runner: str
    spot: tuple
    defender: str | None
    assignment: str | None
    keep: float
    give: float
    exchange_s: float
    gap_m: float

    def evidence(self):
        return dict(runner=self.runner, conflict_defender=self.defender,
                    assignment=self.assignment, keep=self.keep, give=self.give,
                    exchange_s=self.exchange_s, gap_m=self.gap_m)


class RunPlan(NamedTuple):
    aim: tuple
    exchange: tuple
    heading: tuple
    side: int
    travel_s: float


class RunCommit(NamedTuple):
    carrier: str
    deadline_ms: int
    plan: RunPlan
    call_id: str | None = None


class MeshCommit(NamedTuple):
    runner: str
    chosen_ms: int
    meet_ms: int
    read_ms: int
    call_id: str | None = None


def schedule_mesh(view, runner, wait_ms, call_id=None):
    from .prism_registry import reflex_seconds

    reflex_ms = round(1000 * reflex_seconds(dict(view.registry_ratings).get('reflex', .70)))
    now = view.delivered_ms
    read_ms = now + max(reflex_ms, wait_ms - round(1000 * exchange_seconds(view)))
    return MeshCommit(runner, now, now + wait_ms, read_ms, call_id)


def current_call(view, runner):
    return next((call for call in getattr(view, 'read_run_calls', ())
                 if call.runner == runner and call.carrier == view.athlete and call.team == view.team
                 and call.due_ms <= view.delivered_ms <= call.expires_ms), None)


def run_deadline(commit, answer, now):
    if (answer is not None and answer.run_id == commit.call_id and answer.carrier == commit.carrier
            and answer.due_ms <= min(now, commit.deadline_ms) and now <= answer.expires_ms):
        return max(commit.deadline_ms, answer.expires_ms)
    return commit.deadline_ms


def exchange_seconds(view):
    from .rulebook.handoff_block import handoff_delay_ms

    return handoff_delay_ms(dict(view.own_skills).get('ball_handling', .70)) / 1000


def top_speed(view, track):
    # Same-team scouting is optional. Use the existing typical athlete
    # estimate when a roster speed is unavailable.
    return dict(getattr(view, 'read_team_speeds', ())).get(track.entity, RB.TYPICAL_TOP)


def own_track(view):
    return C.Track(view.athlete, view.team, view.role, view.x, view.y,
                   view.body.vx, view.body.vy, view.delivered_ms)


def stride(vx, vy, giver_vx, giver_vy):
    speed = hypot(vx, vy)
    past_speed = (speed * speed - vx*giver_vx - vy*giver_vy) / speed if speed else 0.
    return speed, past_speed


def closest_time(separation, relative_velocity, duration):
    speed_squared = sum(v*v for v in relative_velocity)
    if not speed_squared:
        return 0.
    return max(0., min(duration, -sum(d*v for d, v in zip(separation, relative_velocity))/speed_squared))


def body_sizes(view, athlete):
    return (dict(view.body_reach).get(athlete, view.body.reach),
            dict(view.body_height).get(athlete, view.body.height))


def carry_view(view, track, spot):
    own = view.athlete == track.entity
    reach, height = body_sizes(view, track.entity)
    body = replace(view.body, x=spot[0], y=spot[1], vx=track.vx, vy=track.vy,
                   reach=reach, height=height,
                   maximum_speed=view.body.maximum_speed if own else top_speed(view, track),
                   acceleration=view.body.acceleration if own else RB.TYPICAL_ACCEL,
                   braking=view.body.braking if own else view.typical_braking or RB.TYPICAL_ACCEL)
    return replace(view, x=spot[0], y=spot[1], body=body)


def ahead(spot, heading):
    return tuple(max(0., min(100., x + RB.CARRY_FREE_MAX_M*u)) for x, u in zip(spot, heading))


def toward(track, spot):
    dx, dy = spot[0]-track.x, spot[1]-track.y
    return (track.vx*dx + track.vy*dy) / max(hypot(dx, dy), 1e-9)


def closest_on_run(defender, start, end):
    dx, dy = end[0]-start[0], end[1]-start[1]
    fraction = ((defender.x-start[0])*dx + (defender.y-start[1])*dy) / max(dx*dx+dy*dy, 1e-9)
    fraction = max(0., min(1., fraction))
    return start[0]+fraction*dx, start[1]+fraction*dy


def carry_time(view, distance, heading):
    return approach(view.body, distance, heading)[0] if distance > 0. else 0.


def carry_value(view, threats, aim):
    return RB.carry_value(view, threats, aim, travel=carry_time)[0]


def read(view, carrier, runner, carrier_spot, runner_spot, keep_aim, travel, threats):
    """Price the two sides on the same free-run scale and charge defender denial once."""
    heading = RB._unit(0., 0., runner.vx, runner.vy) or (view.attack_sign, 0.)
    give_aim = ahead(runner_spot, heading)
    keep_view = carry_view(view, carrier, carrier_spot)
    give_view = carry_view(view, runner, runner_spot)
    future = tuple(replace(o, x=x, y=y) for o in threats for x, y in (projected(o, view, travel),))
    def arrival(other):
        reach = RB.opp_reach(view, other)
        path = closest_on_run(other, runner_spot, give_aim)
        return min(RB.typical_time_to(other, *spot, reach, view)
                   for spot in (carrier_spot, runner_spot, path, give_aim)), other.entity

    conflict = min(future, key=arrival, default=None)
    assignment = None
    if conflict is not None:
        to_carrier = toward(conflict, carrier_spot)
        # Read the runner's trajectory from the exchange toward the downfield
        # continuation, using the point closest to the defender.
        to_runner = toward(conflict, closest_on_run(conflict, runner_spot, give_aim))
        if to_carrier > max(0., to_runner):
            assignment = 'carrier'
        elif to_runner > max(0., to_carrier):
            assignment = 'runner'
    others = tuple(o for o in future if o != conflict) if assignment else future
    keep = carry_value(keep_view, others, keep_aim)
    give = carry_value(give_view, others, give_aim)
    if assignment:
        # The play's unmarked continuation is shared across the read; the
        # committed defender reduces only the matched route's free-run value.
        common = (keep + give) / 2
        if assignment == 'carrier':
            keep = common - max(0., keep - carry_value(keep_view, future, keep_aim))
            give = common
        else:
            give = common - max(0., give - carry_value(give_view, future, give_aim))
            keep = common
    gap = hypot(runner_spot[0]-carrier_spot[0], runner_spot[1]-carrier_spot[1],
                .62*(give_view.body.height-keep_view.body.height))
    return Read(runner.entity, runner_spot, conflict.entity if conflict else None, assignment,
                round(keep, 6), round(give, 6), travel, gap)


class Meet(NamedTuple):
    seconds: float
    carrier: tuple
    runner: tuple
    gap: float


def forecast_meet(view, runner, horizon):
    start = projected(runner, view)
    end = projected(runner, view, horizon)
    motion = ((end[0]-start[0])/horizon, (end[1]-start[1])/horizon)
    vx, vy = view.body.vx, view.body.vy
    time = closest_time((start[0]-view.x, start[1]-view.y),
                        (motion[0]-vx, motion[1]-vy), horizon)
    carrier = view.x+vx*time, view.y+vy*time
    spot = start[0]+motion[0]*time, start[1]+motion[1]*time
    _, height = body_sizes(view, runner.entity)
    gap = hypot(spot[0]-carrier[0], spot[1]-carrier[1], .62*(height-view.body.height))
    return Meet(time, carrier, spot, gap)


def stride_failure(view, runner):
    if (runner.team != view.team or runner.entity == view.athlete or runner.role == 'archer'
            or (runner.entity, 'red') in view.status_indicators):
        return 'unavailable'
    _, past = stride(runner.vx, runner.vy, view.body.vx, view.body.vy)
    if past < PASSING_SHARE*top_speed(view, runner):
        return 'passing_speed'
    if runner.vx*view.attack_sign <= 0:
        return 'forward'
    return None


def exchange_failure(view, runner, meet):
    reach, _ = body_sizes(view, runner.entity)
    if meet.gap > view.body.reach + reach:
        return 'reach_in_window'
    if not C.in_own_zone(view.team, *meet.carrier, view) and C.in_own_zone(view.team, *meet.runner, view):
        return 'zone'
    if view.handed_by and view.handed_by[0] == runner.entity and view.handed_by[1] < RB.HANDBACK_MS:
        return 'handback'
    return None


def diagnosis(view, runner):
    window = exchange_seconds(view)
    distant = forecast_meet(view, runner, window + APPROACH_EXTRA_S)
    failed = stride_failure(view, runner) or exchange_failure(view, runner, forecast_meet(view, runner, window))
    return dict(first_failure=failed or 'none', closest_s=distant.seconds, closest_m=distant.gap)


def carrier_caught(view, start, end, seconds, tracks):
    """Apply the existing free-run arrival model along the projected carrier path."""
    if seconds <= 0.:
        return False
    frozen = {entity for entity, status in view.status_indicators if status == 'red'}
    # Freeze immunity alone does not prevent a defender from reaching the carrier.
    denials = [(replace(track, x=x, y=y), RB.opp_reach(view, track))
               for track in tracks
               if track.team != view.team and track.role in ('field', 'keeper') and track.entity not in frozen
               for x, y in (projected(track, view),)]
    if not denials:
        return False
    dx, dy = end[0]-start[0], end[1]-start[1]
    steps = max(ceil(hypot(dx,dy)/RB.CARRY_PATH_STEP_M), ceil(seconds/RB.PURSUIT_STEP_S))
    for index in range(steps+1):
        fraction = index/steps
        elapsed = fraction*seconds
        x, y = start[0]+fraction*dx, start[1]+fraction*dy
        for other, reach in denials:
            arrival = RB.typical_time_to(other, x, y, reach, view)
            if arrival <= elapsed and arrival < seconds:
                return True
    return False


class CalledForecast(NamedTuple):
    runner: C.Track | None
    meet: Meet | None
    speed_share: float | None
    relative_mps: float | None
    failure: str | None


def called_motion(view, call, runner, at_ms):
    """Project a time on the called path using the runner's run-up model."""
    if view.body is None or runner is None:
        return CalledForecast(None, None, None, None, 'unobserved')
    seconds = (at_ms - view.delivered_ms) / 1000
    if seconds < 0:
        return CalledForecast(None, None, None, None, 'called_time_passed')
    start = projected(runner, view)
    duration = call.exchange_ms - view.delivered_ms
    progress = 1. if duration == 0 else min(1., (at_ms-view.delivered_ms)/duration)
    spot = tuple(x + (y-x)*progress for x,y in zip(start,call.exchange))
    carrier = view.x + view.body.vx*seconds, view.y + view.body.vy*seconds
    _, height = body_sizes(view, runner.entity)
    gap = hypot(spot[0]-carrier[0], spot[1]-carrier[1], .62*(height-view.body.height))
    meet = Meet(seconds, carrier, spot, gap)
    heading = RB._unit(*start, *call.exchange)
    if heading is None:
        return CalledForecast(None, meet, None, None, 'no_path')
    top = top_speed(view, runner)
    acceleration, braking = dict(view.read_team_drive).get(
        runner.entity, (RB.TYPICAL_ACCEL, view.typical_braking or RB.TYPICAL_ACCEL))
    body = replace(view.body, vx=runner.vx, vy=runner.vy, maximum_speed=top,
                   acceleration=acceleration, braking=braking)
    if progress > 0.:
        _, v = approach(body, hypot(spot[0]-start[0], spot[1]-start[1]), heading)
    else:
        v = min(top, max(0., runner.vx*heading[0]+runner.vy*heading[1]))
    arrival = replace(runner, vx=v*heading[0], vy=v*heading[1])
    _, past = stride(arrival.vx, arrival.vy, view.body.vx, view.body.vy)
    return CalledForecast(arrival, meet, v/top, past, None)


def forecast_call(view, call, runner, tracks):
    forecast = called_motion(view, call, runner, call.exchange_ms)
    if forecast.failure is not None:
        return forecast
    meet = forecast.meet
    failure = stride_failure(view, forecast.runner) or exchange_failure(view, forecast.runner, meet)
    if failure is None and carrier_caught(view, (view.x, view.y), meet.carrier, meet.seconds, tracks):
        failure = 'carrier_caught'
    return forecast._replace(failure=failure)


def call_offer_failure(view, forecast):
    if forecast.failure is not None:
        return forecast.failure
    if forecast.meet.seconds <= exchange_seconds(view):
        return 'inside_window'
    timing = schedule_mesh(view, forecast.runner.entity, round(1000*forecast.meet.seconds))
    if timing.read_ms > timing.meet_ms:
        return 'read_after_meet'
    return None


def exchange_options(view, tracks, keep_aim, *, mesh=False):
    if (not enabled(view, 'read_handoff') or not view.rb3_handoff_block_enabled
            or view.snap_hold or view.body is None):
        return ()
    carrier = own_track(view)
    threats = opponents(view, tracks)
    rows = []
    for runner in sorted(tracks, key=lambda t: t.entity):
        if mesh:
            call = current_call(view, runner.entity)
            if call is None:
                continue
            forecast = forecast_call(view, call, runner, tracks)
            if call_offer_failure(view, forecast) is not None:
                continue
            runner, meet = forecast.runner, forecast.meet
        else:
            failure=stride_failure(view, runner)
            if failure and (failure=='unavailable' or not enabled(view,'stride_as_value')):
                continue
            meet = forecast_meet(view, runner, exchange_seconds(view))
            if exchange_failure(view, runner, meet):
                continue
        aim = keep_aim or ahead(meet.carrier, RB._unit(0.,0.,carrier.vx,carrier.vy) or (view.attack_sign,0.))
        pair = read(view, carrier, runner, meet.carrier, meet.runner, aim, meet.seconds, threats)
        if not mesh and enabled(view,'stride_as_value') and not enabled(view,'ep_currency'):
            from dataclasses import replace
            _,past=stride(runner.vx,runner.vy,carrier.vx,carrier.vy)
            share=top_speed(view,runner)*PASSING_SHARE
            rhythm=min(1.,max(0.,past/share),max(0.,runner.vx*view.attack_sign/share))
            reach=body_sizes(view,runner.entity)[0]+view.body.reach
            pair=replace(pair,give=pair.give + .75*(rhythm-meet.gap/reach))
        rows.append((pair, meet.carrier) if mesh else pair)
    return tuple(rows)


def eligible_reads(view, tracks, keep_aim):
    return exchange_options(view, tracks, keep_aim)


def mesh_options(view, tracks, keep_aim):
    return exchange_options(view, tracks, keep_aim, mesh=True)


def continue_mesh(view, commit, tracks):
    if view.delivered_ms > commit.meet_ms:
        return None, 'meet_passed'
    call = current_call(view, commit.runner)
    if call is None or call.run_id != commit.call_id:
        return None, 'run_call_ended'
    if view.delivered_ms >= commit.read_ms:
        return None, 'read_due'
    runner = next((track for track in tracks if track.entity == commit.runner), None)
    forecast = forecast_call(view, call, runner, tracks)
    if forecast.failure is not None:
        ends = {'unobserved': 'runner_unavailable', 'unavailable': 'runner_unavailable',
                'called_time_passed': 'meet_passed', 'carrier_caught': 'carrier_caught'}
        return None, ends.get(forecast.failure, 'runner_left_route')
    return forecast.meet.carrier, None


def approach(body, distance, heading):
    """Forecast run-up time and speed along a proposed line from own motion."""
    along = body.vx*heading[0] + body.vy*heading[1]
    speed = min(body.maximum_speed, max(0., along))
    reverse = min(0., along)
    distance += reverse*reverse / (2*body.braking)
    ramp = (body.maximum_speed**2-speed**2)/(2*body.acceleration)
    if distance <= ramp:
        arrival = sqrt(speed*speed+2*body.acceleration*distance)
        time = 2*distance/(speed+arrival)
    else:
        arrival = body.maximum_speed
        time = (arrival-speed)/body.acceleration + (distance-ramp)/arrival
    return time - reverse/body.braking, arrival


def route(view, carrier, side, seconds):
    offset = .5*(view.body.reach + body_sizes(view,carrier.entity)[0])
    travel = 0.
    for _ in range(3):
        spot = projected(carrier, view, travel)
        exchange = spot[0], spot[1]+side*offset
        if not 0. <= exchange[1] <= 100.:
            return None
        heading = RB._unit(view.x, view.y, *exchange)
        if heading is None or heading[0]*view.attack_sign <= 0.:
            return None
        travel, speed = approach(view.body, hypot(exchange[0]-view.x, exchange[1]-view.y), heading)
        if travel > seconds:
            return None
    return (RunPlan(RB.keep_in(view, ahead(exchange, heading)), exchange, heading, side, travel),
            projected(carrier,view,travel), speed)


def support(view, tracks, carrier):
    if view.body is None or view.role != 'field' or not view.rb3_handoff_block_enabled:
        return None
    prior = view.read_handoff_given
    if prior and prior[0] == carrier.entity and prior[1] < RB.HANDBACK_MS:
        return None
    seconds = exchange_seconds(view) + APPROACH_EXTRA_S
    current = projected(carrier, view)
    if (hypot(current[0]-view.x, current[1]-view.y) > view.body.maximum_speed*seconds
            or view.attack_sign*(current[0]-view.x) <= 0):
        return None
    threats = opponents(view, tracks)
    nearest = min(threats, key=lambda o: (hypot(o.x-current[0], o.y-current[1]),o.entity), default=None)
    side = -1 if nearest and nearest.y >= current[1] else 1
    planned = route(view, carrier, side, seconds)
    if planned is None:
        return None
    plan, spot, speed = planned
    if carrier_caught(view, current, spot, plan.travel_s, tracks):
        return None
    heading = plan.heading
    if stride(speed*heading[0],speed*heading[1],carrier.vx,carrier.vy)[1] < PASSING_SHARE*view.body.maximum_speed:
        return None
    runner = replace(own_track(view), vx=speed*heading[0], vy=speed*heading[1])
    value = read(view, carrier, runner, spot, plan.exchange, ahead(spot, (view.attack_sign,0.)),
                 plan.travel_s, threats)
    return plan, value.give


RELEASE_STATUSES = ('pass_in_flight', 'shot_in_flight', 'loose')


def run_release_status(view, commitment):
    if view.signals.ball_status not in RELEASE_STATUSES:
        return None
    cue = getattr(view, 'read_ball_cue', None)
    if cue is not None and cue[1] == 'carried' and cue[2] == commitment.carrier:
        return 'superseded'
    return 'ball_released'


def continue_run(view, commitment, believed_holder, tracks):
    """Re-aim an admitted movement command using only its owner's beliefs."""
    if run_release_status(view, commitment) == 'ball_released':
        return None, 'ball_released'
    if (view.holds_ball or view.signals.passive_team not in (None,view.team)
            or believed_holder and believed_holder != commitment.carrier):
        return None, 'carrier_changed'
    deadline_ms = run_deadline(commitment, getattr(view, 'read_mesh_answer', None), view.delivered_ms)
    if view.delivered_ms >= deadline_ms:
        return None, 'deadline'
    plan = commitment.plan
    if sum((own-point)*u for own, point, u in zip((view.x,view.y),plan.exchange,plan.heading)) >= 0.:
        return None, 'exchange_point_passed'
    carrier = next((t for t in tracks if t.entity == commitment.carrier and t.team == view.team),None)
    if carrier is not None:
        remaining = (deadline_ms-view.delivered_ms)/1000
        updated = route(view,carrier,plan.side,exchange_seconds(view) + APPROACH_EXTRA_S)
        travel = (updated[0].travel_s if updated is not None else
                  min(remaining, approach(view.body, hypot(plan.exchange[0]-view.x,
                                                          plan.exchange[1]-view.y), plan.heading)[0]))
        start = projected(carrier,view)
        end = projected(carrier,view,travel)
        if carrier_caught(view,start,end,travel,tracks):
            return None, 'carrier_caught'
        if updated is not None:
            plan = updated[0]
            deadline = view.delivered_ms + round(1000*(plan.travel_s + exchange_seconds(view)))
            return commitment._replace(plan=plan, deadline_ms=deadline), None
    return commitment, None


def screen(view, tracks, carrier):
    memory = view.read_handoff_given
    if memory is None or memory[0] != carrier.entity or memory[1] >= RB.HANDBACK_MS or view.role != 'field':
        return None
    point = projected(carrier, view)
    threats = (o for o in opponents(view, tracks) if o.role == 'field'
               and (o.entity, 'red') not in view.status_indicators
               and hypot(o.x-point[0], o.y-point[1]) <= RB.BLOCK_FAR_M
               and RB.ttc_at(view, o, *point) < RB.BLOCK_THREAT_S)
    target = min(threats, key=lambda o: (RB.ttc_at(view, o, *point),o.entity), default=None)
    return (target.entity, point) if target else None
