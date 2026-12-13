"""ATLAS at rating 100. Coaches receive public inputs and a fixed league prior."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path

from .atlas import Coach, bucket

PRIOR = Path(__file__).resolve().parents[2] / 'audit/native/atlas49b/prior.json'
SHA = 'f7878139ba1fdb2733cff2b684154d906c6d7acb276627e02583407d149fec1f'
N0 = 5
MIX_WEIGHT = 2


def load():
    data = PRIOR.read_bytes()
    if sha256(data).hexdigest()!=SHA:
        raise ValueError('ATLAS prior checksum mismatch')
    table = json.loads(data)
    if table['schema']!='atlas-league/2':
        raise ValueError('unsupported ATLAS table')
    cells = {(r['bucket'],tuple(r['offence']),tuple(r['defence'])):
             (r['prior'],r['observation_variance']) for r in table['joint']}
    return cells, {key:r['epv'] for key,r in table['epv'].items()}


@dataclass
class Posterior:
    prior: float
    variance: float
    n: int = 0
    total: float = 0.

    @property
    def mean(self):
        return (N0*self.prior+self.total)/(N0+self.n)

    def draw(self, rng):
        return rng.gauss(self.mean,sqrt(self.variance/(N0+self.n)))

    def update(self, reward):
        self.n += 1
        self.total += reward


def rated_choice(values, rating):
    """Single RB-3.49f seam. Lower ratings currently make the same choice."""
    return max(values,key=values.get)


def name(call):
    return '/'.join(call)


class AdaptiveCoach(Coach):
    def __init__(self, cells, offence_rating=100, defence_rating=100):
        super().__init__(offence_rating, defence_rating)
        self.cells = {key:Posterior(*params) for key,params in cells.items()}
        self.counts = Counter()
        self.last = None

    def concentration(self, b, opponent, options):
        # Uniform prior of total mass two, plus up to two plays of evidence
        # from the other tackle counts. Local observations enter exactly once.
        band = b.rsplit('/',1)[0]
        pooled = Counter()
        for (other,role,call),n in self.counts.items():
            if role==opponent and other!=b and other.rsplit('/',1)[0]==band and call in options:
                pooled[call] += n
        factor = MIX_WEIGHT/(MIX_WEIGHT+pooled.total())
        return {x:MIX_WEIGHT/len(options)+self.counts[b,opponent,x]+factor*pooled[x] for x in options}

    def choose(self, public_state, legal_calls, rng):
        v = public_state
        b = bucket(v.restart,v.distance,v.tackles)
        attack = len(legal_calls[0])==3
        own = tuple(dict.fromkeys(c[:2] for c in legal_calls))
        other = sorted({key[2 if attack else 1] for key in self.cells if key[0]==b})
        sign = 1 if attack else -1
        rating = self.offence_rating if attack else self.defence_rating
        def cell(x,y):
            return self.cells[b,x,y] if attack else self.cells[b,y,x]
        draws = {(x,y):cell(x,y).draw(rng) for x in own for y in other}
        alpha = self.concentration(b,'defence' if attack else 'offence',other)
        gamma = {y:rng.gammavariate(alpha[y],1.) for y in other}
        total = sum(gamma.values())
        mix = {y:g/total for y,g in gamma.items()}
        values = {x:sign*sum(mix[y]*draws[x,y] for y in other) for x in own}
        prior = {x:sign*sum(cell(x,y).prior for y in other)/len(other) for x in own}
        chosen = rated_choice(values,rating)
        best = max(prior,key=prior.get)
        self.last = dict(policy='adaptive',rating=rating,prior_best=name(best),
                         differed=chosen!=best,values={name(x):v for x,v in values.items()},
                         opponent_mix={name(y):p for y,p in mix.items()})
        return rng.choice([c for c in legal_calls if c[:2]==chosen]) if attack else chosen

    def observe(self, public_state, call, result):
        b,o,d = result['cell']
        self.cells[b,o,d].update(result['reward'])
        if len(call)==3:
            self.counts[b,'defence',d] += 1
        else:
            self.counts[b,'offence',o] += 1
