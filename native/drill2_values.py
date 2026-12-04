"""Frozen DRILL v2 corrections. All feature inputs come from the deciding athlete."""
from dataclasses import dataclass
from hashlib import sha256
from math import hypot, isfinite
from pathlib import Path
import json

from .cognition_rb3 import is_pressured
from .ladder import release_points

SCHEMA = 'oracle-drill-v2/1'
REFIT_SCHEMA = 'oracle-drill-v2/2'
STAGES = ('carrier', 'disruption', 'suppression')


def goal_distance(view):
    return hypot(100.-view.own_goal_x-view.x, 50.-view.y)


def cell(view, belief, stage, option):
    if stage == 'carrier':
        distance = goal_distance(view)
        if distance >= 40:
            return None
        opponents = [t for t in belief.tracks if t.team not in (view.team, 'ball') and t.role != 'archer'
                     and 0 <= view.delivered_ms-t.captured_ms <= belief.max_track_age_ms]
        kind = option.intent.kind
        if kind == 'shoot':
            points = release_points(view, distance)
            kind = f'shoot-{points}' if points in (2, 3, 4) else 'carry'
        elif kind not in ('carry', 'stretch', 'pass'):
            kind = 'other'
        band = 'under20' if distance < 20 else '20to40'
        return f'{kind}/{band}/{int(is_pressured(view, opponents))}'
    if option.intent is None or option.intent.target is None:
        return None
    target = next((t for t in belief.tracks if t.entity == option.intent.target), None)
    if target is None:
        return None
    distance = hypot(target.x-view.x, target.y-view.y)
    band = 'under30' if distance < 30 else '30to60' if distance <= 60 else 'over60'
    if stage == 'disruption':
        return f'carrier/{band}'
    course = belief.ball_course
    if course is None:
        return f'offball/{band}/unknown'
    distance = hypot(target.x-course.x, target.y-course.y)
    ball_band = 'under10' if distance < 10 else '10to25' if distance <= 25 else 'over25'
    return f'offball/{band}/{ball_band}'


@dataclass(frozen=True)
class Corrections:
    digest: str
    scales: dict
    cells: dict
    reference: float
    hand_units: bool = False
    stages = STAGES

    def score(self, stage, view, belief, options):
        name = 'carrier' if stage == 'carrier' else 'archery'
        result = []
        for option in options:
            key = cell(view, belief, stage, option)
            correction = self.cells[name].get(key, 0.)
            result.append(option.value if key is None else
                          corrected_value(option.value, self.scales[name], correction, self.hand_units))
        return result


def corrected_value(hand, scale, correction, hand_units):
    return hand + correction / scale if hand_units else scale * hand + correction


def read_corrections(path, expected_digest, *, refit=False, hand_units=False):
    payload = Path(path).read_bytes()
    fingerprint = sha256(payload).hexdigest()
    if fingerprint != expected_digest:
        raise ValueError('DRILL v2 artifact sha256 mismatch')
    data = json.loads(payload)
    if data['schema'] != (REFIT_SCHEMA if refit else SCHEMA) or set(data['stages']) != {'carrier', 'archery'}:
        raise ValueError('unsupported DRILL v2 schema')
    scales = {name: row['scale'] for name, row in data['stages'].items()}
    cells = {name: {key: value['correction'] for key, value in row['cells'].items()}
             for name, row in data['stages'].items()}
    reference = data['v_ref']
    numbers = [reference, *scales.values(), *(v for table in cells.values() for v in table.values())]
    if reference < 0 or any(type(v) not in (int, float) or not isfinite(v) for v in numbers):
        raise ValueError('invalid DRILL v2 coefficient')
    if refit and any(scale <= 0 for scale in scales.values()):
        raise ValueError('DRILL v2 refit requires positive scales for hand units')
    return Corrections(fingerprint, scales, cells, reference, hand_units)
