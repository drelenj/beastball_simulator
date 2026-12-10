"""Read-only logistic outcome models for belief-local possession forecasts."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from math import exp, isfinite
from pathlib import Path

SCHEMA = 'native-value-outcomes/1'
LABELS = {
    'pass': ('caught_target', 'caught_teammate', 'intercepted', 'loose_own', 'loose_opponent', 'out_of_bounds'),
    'handoff': ('complete', 'loose_own', 'loose_opponent'),
    'contact': ('continues', 'loss'),
    'contact_loss': ('tackled', 'fumble', 'strip'),
}
# Physically meaningful hinge points keep the logistic model responsive to
# tight lanes and exchange reach while allowing different slopes beyond them.
FEATURES = {
    'pass': (
        ('lane_margin', None), ('lane_margin', 0.), ('lane_margin', 2.),
        ('distance_m', None), ('distance_m', 15.), ('flight_s', None),
        ('height_m', None), ('release_height_m', None), ('release_speed', None),
        ('pressure', None), ('pressure', 3.),
        ('passer_catching', None), ('passer_throwing', None), ('passer_touch', None),
        ('receiver_catching', None), ('receiver_throwing', None)),
    'handoff': (
        ('gap_m', None), ('excess_gap_m', None), ('excess_gap_m', 0.),
        ('hand_speed', None), ('pressure', None), ('pressure', 3.),
        ('passer_catching', None), ('passer_throwing', None), ('receiver_catching', None),
        ('receiver_throwing', None)),
    'contact': (
        ('contact_s', None), ('contact_risk', None), ('pressure', None), ('held', None),
        ('balance_load', None), ('speed', None), ('strength', None), ('balance', None),
        ('handling', None), ('dodge', None), ('drive', None), ('brace', None)),
}
FEATURES['contact_loss'] = FEATURES['contact']


def feature_values(kind, features):
    return tuple(features[name] if knot is None else max(0., features[name] - knot)
                 for name, knot in FEATURES[kind])


@dataclass(frozen=True)
class Logistic:
    kind: str
    means: tuple
    scales: tuple
    coefficients: tuple

    def predict(self, features):
        x = tuple((value - mean) / scale for value, mean, scale in
                  zip(feature_values(self.kind, features), self.means, self.scales, strict=True))
        scores = [weights[0] + sum(a*b for a, b in zip(weights[1:], x, strict=True))
                  for weights in self.coefficients]
        peak = max(scores)
        weights = [exp(score - peak) for score in scores]
        z = sum(weights)
        return {name: weight/z for name, weight in zip(LABELS[self.kind], weights, strict=True)}


@dataclass(frozen=True)
class OutcomeModels:
    pass_: Logistic
    handoff: Logistic
    survival: Logistic
    loss: Logistic

    def predict(self, kind, features):
        if kind == 'contact':
            estimated = self.survival.predict(features)
            failure = self.loss.predict(features)
            return {'continues': estimated['continues'],
                    **{label: estimated['loss']*p for label, p in failure.items()}}
        return (self.pass_ if kind == 'pass' else self.handoff).predict(features)


def decode(data):
    if data['schema'] != SCHEMA:
        raise ValueError('unsupported logistic outcome model')
    models = []
    for kind in LABELS:
        row = data['models'][kind]
        means, scales = tuple(row['means']), tuple(row['scales'])
        weights = tuple(map(tuple,row['coefficients']))
        size = len(FEATURES[kind])
        if (len(means) != size or len(scales) != size or len(weights) != len(LABELS[kind])
                or any(len(w) != size + 1 for w in weights)
                or not all(isfinite(x) for x in (*means, *scales, *(x for w in weights for x in w)))
                or min(scales) <= 0):
            raise ValueError(f'invalid {kind} model')
        models.append(Logistic(kind, means, scales, weights))
    return OutcomeModels(*models)


@lru_cache(maxsize=8)
def read_models(path, expected_sha):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != expected_sha:
        raise ValueError('logistic outcome model digest mismatch')
    return decode(json.loads(raw))
