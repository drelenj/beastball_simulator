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
EB_PRIOR = PRIOR.parents[1] / 'atlas49c/prior.json'
EB_SHA = 'f956010de1096aa7ef244535074159cb6ce259865290e9ca3b1bc3faa22c336d'
EB2_PRIOR = PRIOR.parents[1] / 'atlas49d/prior-v2.json'
EB2_SHA = '6d5e6af3946d2f80cc69b8192b9adb1fd84e6da6376b66313146bfe24fe39fb6'
N0 = 5
MIX_WEIGHT = 2


EB3_PRIOR = PRIOR.parents[1] / 'atlas49e/prior-v3.json'
EB3_SHA = '051b436d4f0d4cca41cf62654a481c92b6bf1fabb953d8cb46e26cce58e8d095'


EB4_PRIOR = PRIOR.parents[1] / 'atlas50a/prior-v4.json'
EB4_SHA = 'ea2bd57ff88dffadcf3b36d83a7808f2f7c5e1d7e08af106d45e1f21f4f3a4ef'


EB5_PRIOR = PRIOR.parents[1] / 'atlas50b/prior-v5.json'
EB5_SHA = '95a651c449c66976177ec2773cb80e9280e23efa91c17164655f119b1b1dc3df'


EB6_PRIOR = PRIOR.parents[1] / 'atlas50c/prior-v6.json'
EB6_SHA = '3b13e70a0b601d277a805942b1ac4480c089c2c32b6d2acc6d9ab720102cfa84'


def load(eb=False, *, v2=False, v3=False, v4=False, v5=False, v6=False):
    path, expected = (EB_PRIOR, EB_SHA) if eb else (PRIOR, SHA)
    if v2:
        eb = True
        path, expected = EB2_PRIOR, EB2_SHA
    if v3:
        eb = True
        path, expected = EB3_PRIOR, EB3_SHA
    if v4:
        eb = True
        path, expected = EB4_PRIOR, EB4_SHA
    if v5:
        eb = True
        path, expected = EB5_PRIOR, EB5_SHA
    if v6:
        eb = True
        path, expected = EB6_PRIOR, EB6_SHA
    data = path.read_bytes()
    if sha256(data).hexdigest()!=expected:
        raise ValueError('ATLAS prior checksum mismatch')
    table = json.loads(data)
    if table['schema']!=('atlas-league/3' if eb else 'atlas-league/2'):
        raise ValueError('unsupported ATLAS table')
    cells = {(r['bucket'],tuple(r['offence']),tuple(r['defence'])):
             (r['prior'],r['observation_variance']) for r in table['joint']}
    if v2:
        # The PC2 source has only man-aligned (SET) defences.
        cells = {(b,o,('SET',*d)):params for (b,o,d),params in cells.items()}
    prior = cells, {key:r['epv'] for key,r in table['epv'].items()}
    if eb:
        return (*prior, {side:r['n0'] for side,r in table['eb'].items()})
    return prior


@dataclass
class Posterior:
    prior: float
    variance: float
    n: int = 0
    total: float = 0.

    @property
    def mean(self):
        return self.weighted_mean(N0)

    def weighted_mean(self, weight):
        if weight is None:
            return self.prior
        return (weight*self.prior+self.total)/(weight+self.n)

    def draw(self, rng, weight=N0):
        if weight is None:
            return self.prior
        return rng.gauss(self.weighted_mean(weight),sqrt(self.variance/(weight+self.n)))

    def update(self, reward):
        self.n += 1
        self.total += reward


def rated_choice(values, rating):
    """Single RB-3.49f seam. Lower ratings currently make the same choice."""
    return max(values,key=values.get)


def name(call):
    return '/'.join(call)


class AdaptiveCoach(Coach):
    def __init__(self, cells, offence_rating=100, defence_rating=100, *, weights=None):
        super().__init__(offence_rating, defence_rating)
        self.cells = {key:Posterior(*params) for key,params in cells.items()}
        self.counts = Counter()
        self.last = None
        if weights is not None:
            self.weights = weights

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
        attack = legal_calls[0][-1] in ('N','M')
        own = tuple(dict.fromkeys(c[:2] for c in legal_calls)) if attack else legal_calls
        other = sorted({key[2 if attack else 1] for key in self.cells if key[0]==b})
        sign = 1 if attack else -1
        rating = self.offence_rating if attack else self.defence_rating
        def cell(x,y):
            return self.cells[b,x,y] if attack else self.cells[b,y,x]
        side = 'offence' if attack else 'defence'
        weight = getattr(self,'weights',{}).get(side,N0)
        draws = {(x,y):cell(x,y).draw(rng,weight) for x in own for y in other}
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
        if hasattr(self,'weights'):
            self.last.update(policy='adaptive_eb', n0=weight)
        return rng.choice([c for c in legal_calls if c[:2]==chosen]) if attack else chosen

    def observe(self, public_state, call, result):
        b,o,d = result['cell']
        self.cells[b,o,d].update(result['reward'])
        if call[-1] in ('N','M'):
            self.counts[b,'defence',d] += 1
        else:
            self.counts[b,'offence',o] += 1
