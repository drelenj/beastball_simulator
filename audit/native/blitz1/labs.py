"""Balanced synthetic choices through the production selector and budget price."""
import json
from collections import Counter
from types import SimpleNamespace
from statistics import mean
from native.blitz_archery import choose_groups, shadow_price
from native.prism_core import Menu, Option


def menu(seed, ratings):
    return Menu(SimpleNamespace(registry_ratings=tuple(ratings.items()),core_entropy=seed))


def choices(n=3600):
    records=[]
    for tested in ('archery','disruption','suppression'):
        for rating in (.55,.70,.90):
            counts=Counter()
            for seed in range(n):
                rates={name:.70 for name in ('archery','disruption','suppression')}
                rates[tested]=rating
                m=menu(seed,rates)
                options=[Option(None,0.,owner,owner+str(i)) for owner in ('disruption','suppression') for i in range(2)]
                waits=[Option(None,0.,'archery','wait')]
                chosen=choose_groups(m,options,waits)
                counts[chosen.label.rstrip('01')]+=1
                # Use the same hierarchy for a second discrimination task.
                # A real disruption menu has only one carrier. The child can
                # nominate it or abstain; only the top agent can act.
                fav=seed%2
                if tested=='disruption':
                    candidates=[Option(None,.12 if fav else -.12,'disruption','strike')]
                    expected='strike' if fav else 'wait'
                else:
                    owners=('disruption','suppression') if tested=='archery' else ('suppression','suppression')
                    candidates=[Option(None,.65+.12*(i==fav),o,str(i)) for i,o in enumerate(owners)]
                    expected=str(fav)
                actual=choose_groups(menu(seed,rates),candidates,waits)
                counts['best']+=actual.label==expected
            shots=counts['disruption']+counts['suppression']
            records.append(dict(owner=tested,rating=rating,n=n,carrier_share=counts['disruption']/shots,
                                shoot_share=shots/n,best_pick=counts['best']/n))
    return records


def spending(n=400):
    rows=[]
    for seed in range(n):
        remaining=5
        spent=[0]*10
        # Each 24-second cycle contains an 11-second defensive possession;
        # a low-value off-ball strike is the available opportunity.
        for i in range(25):
            left=(25-i)*24000
            price=shadow_price(remaining,left,11000)
            if remaining:
                m=menu(f'{seed}/{i}',{'archery':.7,'suppression':.7})
                decision=choose_groups(m,[Option(None,.42-price,'suppression','strike')],
                                           [Option(None,0.,'archery','wait')])
                if decision.label=='strike':
                    spent[(600000-left)//60000]+=1
                    remaining-=1
        rows.append(spent)
    return dict(n=n,budget=5,raw_value=.42,mean_spent_by_minute=[mean(col) for col in zip(*rows)],
                first_2_min_share=mean(sum(r[:2])/5 for r in rows),used_share=mean(sum(r)/5 for r in rows))


def main():
    rows=choices()
    period=spending()
    print(json.dumps({'symmetric':rows,'period':period},indent=2))


if __name__=='__main__':
    main()
