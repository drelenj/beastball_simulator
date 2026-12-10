"""Fit carrier outcomes or score the recorded live-policy forecasts by decile."""
import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from math import fsum
from pathlib import Path

from native.outcome_models import FEATURES, LABELS, SCHEMA, decode, feature_values
from native.paired_policy import pass_release_height
from .outcomes import OUTCOMES


def complete_release_heights(games, book):
    """Recover the exact self-body estimate in pre-height training records."""
    missing = [
        (game, row, forecast['features'])
        for game in games for row in game['outcome_moments']['pass_']
        if (forecast := row['forecast']) is not None and 'release_height_m' not in forecast['features']
    ]
    if not missing:
        return

    from openpyxl import load_workbook

    book_sha = sha256(book.read_bytes()).hexdigest()
    if any(game['workbook_sha256'] != book_sha for game, _, _ in missing):
        raise ValueError('release height reconstruction requires the original ratings workbook')
    workbook = load_workbook(book, data_only=True, read_only=True)
    try:
        rows = workbook['All 712 Players'].values
        columns = {label: i for i, label in enumerate(next(rows))}
        ids, heights = columns['Player ID'], columns['Height (m)']
        release = {str(row[ids]): pass_release_height(float(row[heights]))
                   for row in rows if row[ids] is not None}
    finally:
        workbook.close()
    for _, row, features in missing:
        features['release_height_m'] = release[row['athlete'].split(':', 1)[1]]


def load(paths, book):
    games = []
    for path in sorted(paths):
        row = json.loads(gzip.decompress(path.read_bytes()))
        if row['status'] != 'final' or row['invariants'] != 'passed':
            raise ValueError(f'unfinished game {path}')
        games.append(row)
    if not games or len({row['game_id'] for row in games}) != len(games):
        raise ValueError('empty or duplicated games')
    complete_release_heights(games, book)
    return games


def samples(games):
    grouped = defaultdict(list)
    exclusions = Counter()
    for game in games:
        for kind, rows in game['outcome_moments'].items():
            for row in rows:
                if row['outcome'] not in OUTCOMES[kind]:
                    exclusions[kind + '/unresolved'] += 1
                elif row['forecast'] is None:
                    exclusions[kind + '/unlinked'] += 1
                else:
                    key = 'pass' if kind == 'pass_' else kind
                    grouped[key].append(row)
    return grouped, dict(exclusions)


def fit_stage(kind, rows):
    """Deterministic, standardized softmax with L2 slopes and intercept half-counts."""
    import numpy as np
    from scipy.optimize import minimize
    from scipy.special import logsumexp

    labels = LABELS[kind]
    cases = []
    for row in rows:
        outcome = row['outcome']
        if kind == 'contact':
            outcome = 'continues' if outcome == 'continues' else 'loss'
        if outcome in labels:
            cases.append((feature_values(kind, row['forecast']['features']), labels.index(outcome)))
    if not cases:
        raise ValueError(f'no training outcomes for {kind}')
    raw = np.array([x for x, _ in cases], dtype=float)
    mean, sd = raw.mean(axis=0), raw.std(axis=0)
    sd[sd < 1e-8] = 1.
    matrix = np.column_stack((np.ones(len(raw)), (raw-mean)/sd))
    y = np.array([label for _, label in cases])
    rows_index = np.arange(len(y))
    shape = len(labels), matrix.shape[1]
    # Never assign a structural zero to an outcome absent in this sample.
    prior = .5
    penalty = 2.

    def objective(flat):
        beta = flat.reshape(shape)
        logits = matrix @ beta.T
        logp = logits - logsumexp(logits, axis=1, keepdims=True)
        p = np.exp(logp)
        loss = -logp[rows_index, y].sum() + .5*penalty*(beta[:, 1:]**2).sum()
        p[rows_index, y] -= 1.
        grad = p.T @ matrix
        grad[:, 1:] += penalty*beta[:, 1:]
        prior_logp = beta[:, 0] - logsumexp(beta[:, 0])
        loss -= prior*prior_logp.sum()
        grad[:, 0] += prior*(len(labels)*np.exp(prior_logp) - 1.)
        return loss, grad.ravel()

    fit = minimize(objective, np.zeros(shape).ravel(), jac=True, method='L-BFGS-B',
                   options={'maxiter': 750, 'ftol': 1e-12, 'gtol': 1e-6})
    if not fit.success:
        raise RuntimeError(f'{kind}: {fit.message}')
    return dict(n=len(y), means=mean.tolist(), scales=sd.tolist(),
                coefficients=fit.x.reshape(shape).tolist(),
                features=FEATURES[kind], labels=labels,
                counts=dict(zip(labels, np.bincount(y, minlength=len(labels)).tolist(), strict=True)))


def report(rows, predict):
    out = {}
    for kind, samples_ in rows.items():
        labels = OUTCOMES['pass_' if kind == 'pass' else kind]
        listed = [(p, r['outcome']) for r in samples_ if (p := predict(kind, r)) is not None]
        if not listed:
            continue
        brier = fsum(fsum((p[label]-(label == actual))**2 for label in labels)
                     for p, actual in listed)/len(listed)
        metrics = {label: (label,) for label in labels}
        if kind == 'pass':
            metrics['complete_any'] = ('caught_target', 'caught_teammate')
        bins = {}
        for metric, members in metrics.items():
            ranked = sorted(((fsum(p[label] for label in members), actual in members)
                             for p, actual in listed), key=lambda x: x[0])
            n = len(ranked)
            groups = [ranked[i*n//10:(i+1)*n//10] for i in range(10)]
            bins[metric] = dict(brier=fsum((p-observed)**2 for p, observed in ranked)/n,
                                deciles=[dict(n=len(bucket), predicted=fsum(p for p,_ in bucket)/len(bucket),
                                              observed=sum(actual for _,actual in bucket)/len(bucket))
                                         if bucket else dict(n=0, predicted=None, observed=None)
                                         for bucket in groups])
        out[kind] = dict(n=len(listed), brier=brier, metrics=bins)
    return out


def fit(games):
    train, held = ([g for g in games if (1 <= g['seed'] <= 5) == arm] for arm in (True, False))
    samples_train, excluded_train = samples(train)
    samples_test, excluded_test = samples(held)
    models = {kind: fit_stage(kind, samples_train['contact' if kind.startswith('contact') else kind])
              for kind in LABELS}
    artifact = dict(schema=SCHEMA, models=models, train_games=[g['game_id'] for g in train],
                    holdout_games=[g['game_id'] for g in held],
                    exclusions=dict(train=excluded_train, holdout=excluded_test))
    model = decode(artifact)
    cal = report(samples_test, lambda kind, row: model.predict(kind, row['forecast']['features']))
    old = report(samples_test, lambda kind, row: row['forecast']['prediction'])
    failures = []
    required = {'pass': ('intercepted', 'caught_target', 'complete_any'), 'handoff': ('complete',)}
    for kind, metrics in required.items():
        if kind not in cal:
            continue
        for label in metrics:
            for i, bucket in enumerate(cal[kind]['metrics'][label]['deciles'], 1):
                if bucket['n'] >= 50 and abs(bucket['predicted'] - bucket['observed']) > .03:
                    failures.append(dict(kind=kind, metric=label, decile=i, **bucket))
    return artifact, dict(fitted=cal, in_use=old, gate_failures=failures)


def write(path, body):
    path.write_text(json.dumps(body, sort_keys=True, indent=2, allow_nan=False)+'\n')
    return sha256(path.read_bytes()).hexdigest()


def main():
    from audit.native.soak.run import BOOK

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('fit','probe'))
    parser.add_argument('games', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--book', type=Path, default=BOOK)
    args = parser.parse_args()
    rows = load(args.games.glob('*.json.gz'), args.book)
    args.output.mkdir(parents=True,exist_ok=True)
    if args.command == 'fit':
        if len(rows) != 210 or any(g['config'] != 'FINAL3_K10_V1' for g in rows):
            raise ValueError('expected all 210 V1 training games')
        artifact, result = fit(rows)
        digest = write(args.output/'outcome_models.json', artifact)
        (args.output/'outcome_models.sha256').write_text(digest+'\n')
        write(args.output/'calibration.json',result)
        print(digest, 'holdout gate violations', len(result['gate_failures']))
    else:
        selected, excluded = samples(rows)
        write(args.output/'probe.json', dict(exclusions=excluded, calibration=report(
            selected, lambda kind, row: row['forecast']['prediction'])))


if __name__ == '__main__':
    main()
