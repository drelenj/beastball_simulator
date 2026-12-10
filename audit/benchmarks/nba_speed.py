import sys,json,math,statistics as st
FT=.3048; tops=[]
for f in sys.argv[1:]:
    d=json.load(open(f)); seen={}; 
    for e in d['events']:
        for m in e['moments']:
            if len(m)<6 or not m[5]: continue
            seen[m[1]]=m[5]
    ts=sorted(seen); pos={}
    for t in ts:
        for p in seen[t][1:]: pos.setdefault(p[1],[]).append((t,p[2]*FT,p[3]*FT))
    for pid,tr in pos.items():
        v=[]
        j=0
        for i in range(0,len(tr),5):
            while j<len(tr) and tr[j][0]<tr[i][0]+1000: j+=1
            if j<len(tr) and tr[j][0]-tr[i][0]<=1080:
                v.append(math.hypot(tr[j][1]-tr[i][1],tr[j][2]-tr[i][2])*1000/(tr[j][0]-tr[i][0]))
        if len(v)>500: tops.append(sorted(v)[int(.999*(len(v)-1))])
print(json.dumps(dict(n=len(tops),median=st.median(tops),lo=min(tops),hi=max(tops))))
