"""Read-only league field-position knowledge, loaded before kickoff."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from types import MappingProxyType

from .outcome_models import OutcomeModels

SCHEMA = 'native-possession-value/1'
MIN_SAMPLES = 30
TACKLE_LIMIT = 3
OUTCOME_SCHEMA = "native-possession-outcomes/1"


def bins(distance_m, lateral_m, tackle_count, clock_ms, nearest_opponent_m):
    lateral = 0 if lateral_m < 15 else 1 if lateral_m < 30 else 2
    pressure = nearest_opponent_m is not None and nearest_opponent_m <= 3
    return (int(distance_m // 10), tackle_count, lateral, int(clock_ms <= 10_000), int(pressure))


def keys(cell):
    """Drop pressure, clock, then lateral; preserve distance and tackle count."""
    return tuple(':'.join(map(str, cell[:n])) for n in (5, 4, 3, 2))


@dataclass(frozen=True)
class PossessionValues:
    digest: str
    cells: MappingProxyType
    pooled_mean: float
    tackle_rate: float = .5
    loose_bands: tuple = ()
    loose_rate: float = .5
    models: OutcomeModels | None = None

    def __reduce__(self):
        return self.from_cells, (self.digest, dict(self.cells), self.pooled_mean,
                                 self.tackle_rate, self.loose_bands, self.loose_rate, self.models)

    @classmethod
    def from_cells(cls, digest, cells, pooled_mean, *outcomes):
        return cls(digest, MappingProxyType(cells), pooled_mean, *outcomes)

    def recovery(self, distance):
        band = int(distance // 10)
        return next((rate for key, rate in self.loose_bands if key == band), self.loose_rate)

    def value(self, distance_m, lateral_m, tackle_count, clock_ms, nearest_opponent_m):
        if tackle_count >= TACKLE_LIMIT or clock_ms <= 0:
            return 0.
        candidates = keys(bins(distance_m, lateral_m, tackle_count, clock_ms, nearest_opponent_m))
        for key in candidates:
            cell = self.cells.get(key)
            if cell is not None and cell[0] >= MIN_SAMPLES:
                return cell[1]
        # Preserve a sparse distance/tackle cell before falling back to the league.
        cell = self.cells.get(candidates[-1])
        return cell[1] if cell is not None else self.pooled_mean


@lru_cache(maxsize=8)
def read_values(path, expected_sha, outcomes_path=None, outcomes_sha=None):
    raw = Path(path).read_bytes()
    digest = sha256(raw).hexdigest()
    if digest != expected_sha:
        raise ValueError('possession value table hash mismatch')
    data = json.loads(raw)
    if data['schema'] != SCHEMA or data['min_samples'] != MIN_SAMPLES:
        raise ValueError('unsupported possession value table')
    cells = {key: (row['n'], row['mean']) for key, row in data['cells'].items()}
    pooled = data['pooled']['mean']
    if not cells or not isfinite(pooled) or pooled < 0 or any(
            type(n) is not int or n <= 0 or not isfinite(mean) or mean < 0
            for n, mean in cells.values()):
        raise ValueError('invalid possession value cells')
    outcomes = ()
    if outcomes_path is not None:
        outcome_bytes = Path(outcomes_path).read_bytes()
        if sha256(outcome_bytes).hexdigest() != outcomes_sha:
            raise ValueError('possession outcome rates hash mismatch')
        fit = json.loads(outcome_bytes)
        if fit['schema'] != OUTCOME_SCHEMA:
            raise ValueError('unsupported possession outcomes')
        rate = fit['contact']['rate']
        recovery = tuple((int(key), row['rate']) for key, row in fit['loose']['bands'].items()
                         if row['n'] >= MIN_SAMPLES)
        loose = fit['loose']['pooled']['rate']
        if not all(0 <= p <= 1 for p in [rate, loose, *(p for _, p in recovery)]):
            raise ValueError('invalid possession outcome rates')
        outcomes = rate, recovery, loose
    return PossessionValues.from_cells(digest, cells, pooled, *outcomes)
