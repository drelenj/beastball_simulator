"""RB-3.48 exchange planning from self knowledge and perceived tracks."""
from dataclasses import dataclass, replace
from math import hypot, sqrt

from . import cognition as C, cognition_rb3 as RB
from .paired_policy import enabled, opponents
from .turnovers import projected

# Fractions of the runner's individual top speed, from the read-handoff brief.
STRIDE_SHARE = .50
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

    def evidence(self):
        return dict(runner=self.runner, conflict_defender=self.defender,
                    assignment=self.assignment, keep=self.keep, give=self.give)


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
    return Read(runner.entity, runner_spot, conflict.entity if conflict else None, assignment,
                round(keep, 6), round(give, 6))


def eligible_reads(view, tracks, keep_aim):
    if (not enabled(view, 'read_handoff') or not view.rb3_handoff_block_enabled
            or view.snap_hold or view.body is None):
        return ()
    carrier = own_track(view)
    seconds = exchange_seconds(view)
    own_spot = (view.x + view.body.vx*seconds, view.y + view.body.vy*seconds)
    if keep_aim is None:
        # A menu with only retain keeps the current line of motion.
        heading = RB._unit(0., 0., carrier.vx, carrier.vy) or (view.attack_sign, 0.)
        keep_aim = ahead(own_spot, heading)
    threats = opponents(view, tracks)
    rows = []
    for runner in sorted(tracks, key=lambda t: t.entity):
        if (runner.team != view.team or runner.entity == view.athlete or runner.role == 'archer'
                or (runner.entity, 'red') in view.status_indicators):
            continue
        if view.handed_by and view.handed_by[0] == runner.entity and view.handed_by[1] < RB.HANDBACK_MS:
            continue
        top = top_speed(view, runner)
        speed, past = stride(runner.vx, runner.vy, carrier.vx, carrier.vy)
        if speed < STRIDE_SHARE*top or past < PASSING_SHARE*top or runner.vx*view.attack_sign <= 0:
            continue
        current = projected(runner, view)
        spot = projected(runner, view, seconds)
        reach, height = body_sizes(view, runner.entity)
        gap = hypot(spot[0]-own_spot[0], spot[1]-own_spot[1], .62*(height-view.body.height))
        if gap > view.body.reach + reach:
            continue
        # The teammate traverses the plane through the carrier normal to
        # his running direction during the same window as hand contact.
        if ((current[0]-view.x)*runner.vx + (current[1]-view.y)*runner.vy > 0
                or (spot[0]-own_spot[0])*runner.vx + (spot[1]-own_spot[1])*runner.vy < 0):
            continue
        if not C.in_own_zone(view.team, *own_spot, view) and C.in_own_zone(view.team, *spot, view):
            continue
        rows.append(read(view, carrier, runner, own_spot, spot, keep_aim, seconds, threats))
    return tuple(rows)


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


def support(view, tracks, carrier):
    if view.body is None or view.role != 'field':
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
    # Half of combined reach leaves room for a body screen and a hand exchange.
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
    # Keep running through the exchange; don't stop at the hands.
    aim = RB.keep_in(view, ahead(exchange, heading))
    if (speed < STRIDE_SHARE*view.body.maximum_speed
            or stride(speed*heading[0],speed*heading[1],carrier.vx,carrier.vy)[1]
            < PASSING_SHARE*view.body.maximum_speed):
        return None
    runner = replace(own_track(view), vx=speed*heading[0], vy=speed*heading[1])
    value = read(view, carrier, runner, spot, exchange, ahead(spot, (view.attack_sign,0.)), travel, threats)
    return aim, value.give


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
