"""Refit DRILL v2b and cross-score the Gauge from archived grades."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

from native.blitz_archery import REFERENCE_PER_POINT
from native.drill2_values import REFIT_SCHEMA, corrected_value
from .fit import LEVELS, check_grade, choice, relative, summary, train
from .grade import load_mines
from .mine import BOOK_SHA, write_json

ARMS = ('HAND', 'D2-H', 'D2-P')


def split_returns(moment):
    options = moment['options']
    for half in (slice(0, 12), slice(12, 24)):
        values = {o['index']: mean(s['net'] + s['continuation'] for s in o['samples'][half])
                  for o in options}
        if moment['stage'] == 'archery':
            ref = next(values[o['index']] for o in options if not o['cost'])
        else:
            ref = mean(values.values())
        yield {idx: value - ref for idx, value in values.items()}


def strike_reference(moments):
    estimates = []
    for moment in moments:
        strikes = [o for o in moment['options'] if o['cost']]
        first, second = split_returns(moment)
        scored = []
        for pick, score in ((first, second), (second, first)):
            best = max(strikes, key=lambda o: (pick[o['index']], -o['index']))
            scored.append(score[best['index']] / best['cost'])
        estimates.append(mean(scored))
    return summary(estimates)


def arm_menu(moment, model, arm, reference):
    options = []
    for option in moment['options']:
        hand = option['hand']
        key = option['cell']
        if arm != 'HAND' and key is not None:
            hand = corrected_value(hand, model['scale'],
                                   model['cells'].get(key, {}).get('correction', 0.),
                                   arm == 'D2-H')
        price = option['price']
        if arm == 'D2-P':
            price *= reference / REFERENCE_PER_POINT
        options.append(dict(option, hand=hand, price=price))
    return dict(moment, options=options)


def gauge(moments, model, reference):
    outcomes = {(arm, rating): [] for arm in ARMS for rating in LEVELS}
    ceiling = []
    choices = {arm: Counter() for arm in ARMS}
    for moment in moments:
        first, second = split_returns(moment)
        scores = (second, first)
        ceiling.append(mean(score[max(pick, key=lambda idx: (pick[idx], -idx))]
                            for pick, score in ((first, second), (second, first))))
        by_id = {o['index']: o for o in moment['options']}
        for arm in ARMS:
            menu = arm_menu(moment, model, arm, reference)
            for rating in LEVELS:
                # All deployed values are frozen from TRAIN (or hand-set).
                # No holdout return enters the menu, so the same seeded
                # selections serve both scoring halves.
                chosen = [choice(menu, None, rating, draw) for draw in range(20)]
                outcomes[arm, rating].append(mean(score[idx] for score in scores for idx in chosen))
                if rating == .70:
                    for idx in chosen:
                        option = by_id[idx]
                        kind = (option['cell'] or 'hold').split('/')[0]
                        if kind == 'carry' and option['kind'] == 'shoot':
                            kind = 'shoot-release-carry'
                        choices[arm][kind] += 1
    results = []
    for (arm, rating), draws in outcomes.items():
        hand = outcomes['HAND', rating]
        results.append(dict(arm=arm, rating=rating, relative_return=summary(draws),
                            versus_hand=summary([a-b for a,b in zip(draws,hand,strict=True)])))
    return dict(rows=results, split_oracle=summary(ceiling), choice_share={
        arm: {kind:n / counts.total() for kind,n in sorted(counts.items())}
        for arm,counts in choices.items()})


def read_archive(directory, grades):
    mines = load_mines(directory)
    if [g['seed'] for g in mines] != list(range(2001, 2041)):
        raise ValueError('expected all 40 mining records')
    mined = {m['rank']:m for game in mines for m in game['moments']}
    fingerprints = sha256()
    moments = []
    ranks = set()
    for path in sorted(grades.glob('*.json.gz')):
        payload = path.read_bytes()
        fingerprints.update(path.name.encode() + sha256(payload).digest())
        row = json.loads(gzip.decompress(payload))
        rank = row['rank']
        if rank in ranks or path.name != rank + '.json.gz':
            raise ValueError('duplicate or misnamed grade ' + rank)
        ranks.add(rank)
        check_grade(row, mined[rank])
        moments.append(relative(row))
    if ranks != set(mined):
        raise ValueError('incomplete production inputs')
    return moments, fingerprints.hexdigest()


def refit(directory, grades, out):
    moments, fingerprint = read_archive(directory, grades)
    source = dict(workbook_sha256=BOOK_SHA, grade_set_sha256=fingerprint, config='FINAL2',
                  train_seeds=list(range(2001, 2033)), holdout_seeds=list(range(2033, 2041)),
                  weighting='unit-per-moment', price='split-replicate')
    archers = [m for m in moments if m['stage']=='archery' and m['seed']<=2032]
    price = strike_reference(archers)
    model = dict(schema=REFIT_SCHEMA, source=source, v_ref=max(0., price['mean']), stages={})
    report = dict(source=source, grades=len(moments), strike_reference=price, stages={})
    for stage in ('carrier','archery'):
        group = [m for m in moments if m['stage']==stage]
        train_data = [m for m in group if m['seed']<=2032]
        holdout = [m for m in group if m['seed']>=2033]
        fitted, metrics = train(train_data, holdout, False, equal_moments=True)
        model['stages'][stage] = fitted
        report['stages'][stage] = dict(metrics, train=len(train_data), holdout=len(holdout),
                                      gauge=gauge(holdout,fitted,model['v_ref']))
    out.mkdir(parents=True,exist_ok=True)
    write_json(out/'drill-v2b.json',model)
    write_json(out/'results-42b.json',report)
    (out/'RESULTS-42b.md').write_text(render(report, model))


def estimate(row):
    return f"{row['mean']:.6f} ± {row['se']:.6f}"


def render(report, model):
    lines = [
        '# DRILL v2b refit results', '',
        f"Recomputed from {report['grades']:,} archived moment grades. "
        'Training uses games 2001–2032 and evaluation uses games 2033–2040.', '',
        'Each moment contributes one unit of weight, shared across its options. The fixed Archer hold row '
        'contributes zero residual. Shrinkage uses the existing median option-weight units.', '',
        f"Split-replicate TRAIN V_ref is **{estimate(report['strike_reference'])} points per freeze point** "
        f"across {report['strike_reference']['n']} moments. The runtime reference is {model['v_ref']:.6f}.", '',
        'The Gauge reports chosen relative return in points. Carrier returns are centered within each '
        'scoring-half menu and Archer returns are relative to hold on that half. The oracle chooses the best '
        'mean on the opposite half. HAND, D2-H and D2-P use only frozen hand or TRAIN values, so their seeded '
        'selections can score against both halves. Standard errors use moments as paired units.', '',
    ]
    def table(heading, headers, rows):
        lines.extend([f'## {heading}', '', '| ' + ' | '.join(headers) + ' |',
                      '| ' + ' | '.join(['---']*len(headers)) + ' |'])
        lines.extend('| ' + ' | '.join(map(str,row)) + ' |' for row in rows)
        lines.append('')

    stages = report['stages']
    table('Scale and shrinkage', ['Stage','Train','Holdout','Scale','Choice','k','Unit CV MSE','Fitted CV MSE'],
          ((stage,row['train'],row['holdout'],f"{model['stages'][stage]['scale']:.6f}",row['scale_choice'],
            model['stages'][stage]['k'],f"{row['scale_errors']['unit']:.6f}",f"{row['scale_errors']['fitted']:.6f}")
           for stage,row in stages.items()))
    table('Fold curve', ['Stage','Scale mode','k','CV MSE'],
          ((stage,mode,k,f'{loss:.6f}') for stage,row in stages.items()
           for mode,curve in row['cv'].items() for k,loss in curve.items()))
    table('Held-out prediction', ['Stage','Hand-only MSE','Corrected MSE','Corrected minus hand MSE'],
          ((stage,estimate(row['hand_mse']),estimate(row['corrected_mse']),estimate(row['delta']))
           for stage,row in stages.items()))
    table('Held-out Gauge', ['Stage','Arm','Rating','Relative return','Paired difference from HAND'],
          ((stage,g['arm'],f"{g['rating']:.2f}",estimate(g['relative_return']),estimate(g['versus_hand']))
           for stage,row in stages.items() for g in row['gauge']['rows']))
    table('Split oracle', ['Stage','Relative return'],
          ((stage,estimate(row['gauge']['split_oracle'])) for stage,row in stages.items()))
    table('Choice shares at 0.70', ['Stage','Arm','Option kind','Share'],
          ((stage,arm,kind,f'{share:.2%}') for stage,row in stages.items()
           for arm,kinds in row['gauge']['choice_share'].items() for kind,share in kinds.items()))
    table('Cell corrections', ['Stage','Cell','Options','Weighted mean residual','Correction in points'],
          ((stage,key,cell['n'],f"{cell['mean_resid']:.6f}",f"{cell['correction']:.6f}")
           for stage,row in model['stages'].items() for key,cell in row['cells'].items()))
    return '\n'.join(lines)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('directory','grades','out'):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    refit(args.directory,args.grades,args.out)
