"""Render numeric evidence directly from fit output, without rerunning a simulation."""


def estimate(row):
    if row['se'] is None:
        return f"{row['mean']:.5f} (one moment)"
    return f"{row['mean']:.5f} ± {row['se']:.5f}"


def render(report, model):
    lines=['# DRILL v2 results','',
           'Pilot in-sample smoke, seed 2001.' if report['pilot_in_sample'] else
           'Training used games 2001–2032. All prediction and Gauge rows use games 2033–2040.',
           '', 'Uncertainty is one standard error across moments. Each difference uses paired observations.', '']

    def table(title, headers, rows):
        lines.extend([f'## {title}', '', '| '+' | '.join(headers)+' |',
                      '| '+' | '.join('---' for _ in headers)+' |'])
        lines.extend('| '+' | '.join(str(v) for v in row)+' |' for row in rows)
        lines.append('')

    stages=report['stages']
    table('Prediction error', ['Stage','Train','Evaluation','Hand MSE','D2 MSE','D2 − hand'],
          ((stage,s['train'],s['holdout'],estimate(s['hand_mse']),estimate(s['corrected_mse']),
            estimate(s['delta'])) for stage,s in stages.items()))
    table('Fit', ['Stage','Hand-only slope','Joint slope','Selected k','Zero-SE options','Fallback SE'],
          ((stage,f"{stages[stage]['hand_scale']:.6f}",f"{s['scale']:.6f}",s['k'],s['zero_se'],
            f"{s['fallback_se']:.6f}") for stage,s in model['stages'].items()))
    table('Shrinkage validation MSE', ['Stage','Scale','k','MSE'],
          ((stage,mode,k,f'{mse:.6f}') for stage,s in stages.items()
           for mode,curve in s['cv'].items() for k,mse in curve.items()))
    table('Scale selection', ['Stage','Unit MSE','Fitted MSE','Choice','Return signal'],
          ((stage,f"{s['scale_errors']['unit']:.6f}",f"{s['scale_errors']['fitted']:.6f}",
            s['scale_choice'],s['scale_signal']) for stage,s in stages.items()))
    table('Archer strike outcomes', ['Group','Rollouts','Release','Hit','Freeze'],
          ((group,row['rollouts'],*(estimate(row[key]) for key in ('released','hit','froze')))
           for group,row in report['archer']['groups'].items()))
    if report['pilot_in_sample']:
        table('Pilot strikes versus hold', ['Moment','Option','Release','Hit','Freeze','Paired return ± SE'],
              ((row['moment'],row['option'],*(f"{row[key]:.1%}" for key in ('released','hit','froze')),
                f"{row['paired_return']:.5f} ± {row['se']:.5f}")
               for row in report['archer']['options']))
    lines.extend([f"Archer V_ref was {estimate(report['v_ref'])} points per freeze point "
                  f"across {report['v_ref']['n']} training moments.",''])
    table('Gauge regret in points', ['Stage','Values / rating','Moments','Mean regret'],
          ((stage,key,row['n'],estimate(row)) for stage,s in stages.items()
           for key,row in s['gauge']['regret'].items()))
    table('Paired Gauge differences', ['Stage','D2 1.00 − 0.40','D2 − hand at 0.70'],
          ((stage,estimate(s['gauge']['high_minus_low']),estimate(s['gauge']['D2_minus_hand_070']))
           for stage,s in stages.items()))
    table('Choice shares at 0.70', ['Stage','Values','Option kind','Share'],
          ((stage,values,kind,f'{v:.2%}') for stage,s in stages.items()
           for values,by_kind in s['gauge']['choice_share'].items() for kind,v in sorted(by_kind.items())))
    table('Cell corrections', ['Stage','Cell','Options','Weighted mean residual','Correction'],
          ((stage,key,row['n'],f"{row['mean_resid']:.5f}",f"{row['correction']:.5f}")
           for stage,fit in model['stages'].items() for key,row in sorted(fit['cells'].items())))
    table('Continuation values in points', ['Side / attacking x band / start type','Starts','Mean net points'],
          ((key,row['n'],f"{row['mean']:.5f}") for key,row in sorted(report['continuation'].items())))
    table('Runtime', ['Stage','Rollouts','CPU seconds','CPU seconds / rollout'],
          ((stage,row['rollouts'],f"{row['cpu_s']:.2f}",f"{row['cpu_s_per_rollout']:.5f}")
           for stage,row in report['timing'].items() if isinstance(row,dict)))
    lines.extend([f"Mining used {report['timing']['mine_cpu_s']:.1f} CPU seconds. "
                  f"Fit and Gauge used {report['timing']['fit_gauge_cpu_s']:.2f} CPU seconds.",''])
    return '\n'.join(lines)
