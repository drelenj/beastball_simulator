"""Compare predictors of future heading on pre-intervention route runs."""
import csv,sys,math,collections
traces=collections.defaultdict(list)
for row in csv.DictReader(open(sys.argv[1])):
    traces[row['seed'],row['runner']].append(row)
def diff(a,b):
    return math.remainder(float(a)-float(b),math.tau)
dv=dc=0
n=0
for rows in traces.values():
    for a,b in zip(rows,rows[10:]):
        if float(a['speed'])>0 and float(b['speed'])>0:
            dv+=diff(a['angle'],b['angle'])**2
            dc+=diff(a['torso'],b['angle'])**2
            n+=1
print(n,dv/n,dc/n)
