import csv,collections,sys
for v in sys.argv[1:]:
    d='/home/claude/tk/'+v+'/';P=list(csv.DictReader(open(d+'plays.csv')));D=list(csv.DictReader(open(d+'drill.csv')))
    c=sum(int(r['committed']) for r in D);t=[r for r in D if int(r['tackle'])]
    print(v,len(P),dict(collections.Counter(r['end'] for r in P)),'committed',c,'tackles',len(t),dict(collections.Counter(r['cause'] for r in D)),'end line',sum(r['end']=='boundary' and float(r['x'])>99 for r in P),'median spot of tackle',sorted(float(r['x']) for r in P if r['end']=='tackle')[len([1 for r in P if r['end']=='tackle'])//2] if any(r['end']=='tackle' for r in P) else None)
