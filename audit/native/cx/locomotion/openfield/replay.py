"""Portrait replay from recorded CX open-field positions."""
import os,sys,csv,subprocess as sp,math as m
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H=720,1280
bg='#091620'; ink='#f5f5eb'; muted='#a7bec8'; field='#0e2930'; grid='#1a3a40'
mint='#4ce7bd'; coral='#ff886b'; gold='#fada75'; grey='#678690'
def fontpath(name,fallback):
    path='/usr/share/fonts/truetype/artifacts/'+name
    return path if os.path.exists(path) else fallback
reg=fontpath('inter/Inter_400Regular.ttf','DejaVuSans.ttf')
bold=fontpath('inter/Inter_700Bold.ttf','DejaVuSans-Bold.ttf')
title=fontpath('barlow-condensed/BarlowCondensed_700Bold.ttf','DejaVuSansCondensed-Bold.ttf')
mono='DejaVuSansMono.ttf'
@lru_cache(None)
def font(f,n):return ImageFont.truetype(f,n)
def tx(x,y,s,n,col=ink,f=reg,a='lm',limit=655):
    while d.textlength(s,font(f,n))>limit:n-=1
    d.text((x,y),s,font=font(f,n),anchor=a,fill=col)
def line(pts,c,w=2):d.line(pts,fill=c,width=w,joint='curve')
def dot(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
cases=[
 ('draw','keep','Stay on the line','0:26 – 0:29',[500],[
  (0,'Attack the gap','The wing runs ahead and the trail runner stays behind.'),
  (500,'Two defenders close in','The carrier keeps running toward the first defender.'),
  (982,'The carrier runs out of room','The nearest defender is within 0.95 m after 8.14 m.')]),
 ('draw','lead','Send the wing ahead','0:26 – 0:29',[839,1290],[
  (0,'Same start, different choice','Keep the outside runner wide and ahead of the ball.'),
  (400,'Turn while running','The carrier opens the shoulders toward the wing.'),
  (839,'Lead by another 3.96 m','At release the wing is already 4.36 m ahead.'),
  (1290,'Catch at speed','The closest defender is 9.34 m from the receiver.'),
  (2281,'Bend toward goal','The wing enters the zone with possession at 2.28 s.')]),
 ('wide','lead','Test the same pass','1:57 – 2:00',[839],[
  (0,'The defence stays wide','The deep defender tracks the wing from the start.'),
  (839,'The target is still ahead','The same throw now leads straight into coverage.'),
  (1284,'The defender reaches the ball','The ball enters defensive reach before the catch.')]),
 ('wide','trail','Find the trailing runner','2:23 – 2:26',[839,1255],[
  (0,'Keep a second option','As the defence covers the wing, look back inside.'),
  (839,'Throw back across the body','The receiver is 2.77 m behind at release.'),
  (1255,'Momentum carries the ball forward','The pass moves upfield even though the arm throws back.'),
  (2000,'Turn back toward goal','The chaser has to turn back toward the new carrier.'),
  (2992,'The trailing runner gets through','At entry the nearest defender is still 4.13 m away.')]),
 ('split','cut','Keep it and cut inside','0:26 – 0:29',[400,1160],[
  (0,'Read the first defender','The defender starts closer to the wing this time.'),
  (400,'Sell the outside step','The carrier slows and redirects off the next plant.'),
  (1160,'Slip through the seam','Only 1.24 m separates the carrier and nearest defender.'),
  (1810,'Accelerate out of the cut','The carrier straightens upfield and pulls clear.'),
  (2758,'Keep possession through the arc','The carrier gains 22.02 m without risking a pass.')])]
data={}
for row in csv.DictReader(open('results/paths.csv')):
    key=row.pop('setup'),row.pop('call')
    data.setdefault(key,[]).append({k:float(v) if k!='result' else v for k,v in row.items()})
def frame(idx,i,hold):
    global d
    setup,call,name,stamp,stops,notes=cases[idx]
    seq=data[setup,call];r=seq[i];t=r['ms'];owner=int(r['owner'])
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    for j in range(5):
        x=31+133*j;line([(x,24),(x+124,24)],mint if j<=idx else '#28404a',5)
    tx(32,59,'BEASTBALL    /    OPEN FIELD',21,mint,bold)
    tx(688,59,f'0{idx+1}   /   05',20,muted,mono,'rm')
    tx(30,113,name,62,ink,title)
    tx(32,167,'FILM CUE   '+stamp,19,muted,mono)
    tx(688,167,('HOLD   ' if hold else 'SIM   ')+f'{t/1000:.3f} s',20,gold if hold else ink,mono,'rm')
    sc=22;zero=804
    def xy(x,y):return 360-sc*y,zero-sc*x
    def pt(z,p=''):return xy(z[p+'x'],z[p+'y'])
    d.rounded_rectangle((28,199,692,928),18,fill=field)
    arc=[xy(42-m.sqrt(400-(j/10)**2),j/10) for j in range(-135,136)]
    arc=[z for z in arc if z[1]>=199]
    d.polygon(arc,fill='#164441')
    for j in range(-14,15,2):
        x=360+sc*j;line([(x,209),(x,920)],grid,1)
    for j in range(-4,28,2):
        y=zero-j*sc;line([(36,y),(684,y)],grid,1)
    line(arc,'#5aa99a',3)
    tx(360,226,'KEEPER ZONE',19,mint,bold,'mm')
    for j in [0,5,10,15,20]:
        y=zero-j*sc
        for x in range(91,680,14):line([(x,y),(x+6,y)],'#3a575c',1)
        tx(79,y,f'{j} m',15,muted,mono,'rm')
    tx(48,901,'ATTACK  ↑',17,muted,mono)
    tx(670,901,'2 m GRID',16,muted,mono,'rm')
    if 839<=t<1350 and call in ('lead','trail'):
        release=next(z for z in seq if z['ms']==839)
        y=pt(release,'c')[1]
        for x in range(100,666,16):line([(x,y),(x+8,y)],'#ac9855',2)
        tx(47,y-17,'RELEASE',16,gold,mono)
        tag='w' if call=='lead' else 't'
        target=xy(release[tag+'x']+(3.956 if tag=='w' else 3.655),release[tag+'y'])
        xx,yy=target
        d.ellipse((xx-21,yy-21,xx+21,yy+21),outline=gold,width=2)
        tx(xx+(-33 if tag=='t' else 33),yy,'LEAD',15,gold,mono,'rm' if tag=='t' else 'lm')
    for p in 'depctw':
        if i:
            trail=[pt(z,p) for z in seq[:i+1] if pt(z,p)[1]>205]
            if len(trail)>1:line(trail,('#774a45' if p in 'dep' else '#26665c'),4)
    flight=[pt(z) for z in seq[:i+1] if z['owner']<0]
    if len(flight)>1:
        line(flight,gold,4);dot(*flight[0],5,gold)
    for p in 'depctw':
        x,y=pt(r,p)
        if y<216:continue
        a=r[p+'a'];attack=p in 'ctw';has=owner>=0 and p=='cwt'[owner]
        shade=(owner>0 or (t>=839 and call in ('lead','trail'))) and attack and p!=('w' if call=='lead' else 't')
        col=('#367164' if shade else mint) if attack else coral
        sz=15 if has else 12 if attack else 10
        if has:d.ellipse((x-21,y-21,x+21,y+21),outline=gold,width=2)
        def off(k,v):return (x-k*m.sin(a)+v*m.cos(a),y-k*m.cos(a)-v*m.sin(a))
        d.polygon([off(sz,-5),off(sz+8,0),off(sz,5)],fill=col)
        dot(x,y,sz+2,bg);dot(x,y,sz,col)
        if attack:tx(x,y+1,p.upper(),15,bg,bold,'mm')
    if owner<0:
        x,y=pt(r);dot(x,y,10,bg);dot(x,y,8,gold);dot(x-2,y-2,2,ink)
    if r['result'] in ('reach','cut_pass','entry'):
        x,y=pt(r) if owner<0 else pt(r,'cwt'[owner])
        d.ellipse((x-30,y-30,x+30,y+30),outline=(coral if owner<0 or r['result']=='reach' else mint),width=3)
    for x,label,col in [(44,'C  Carrier',mint),(182,'W  Wing',mint),(308,'T  Trail',mint),(422,'Defence',coral),(573,'Ball',gold)]:
        if x>=422:dot(x,958,6,col);x+=17
        tx(x,958,label,19,col,bold)
    line([(31,991),(689,991)],grid)
    label={'live':'CARRY' if owner==0 else 'IN FLIGHT' if owner<0 else 'IN HAND','entry':'ZONE ENTRY','reach':'WITHIN REACH','cut_pass':'PASS DENIED'}[r['result']]
    tx(32,1034,label,23,coral if r['result'] in ('reach','cut_pass') else gold,bold)
    stat=('BALL HEIGHT   %.2f m'%r['z']) if owner<0 else ('GAIN   %.2f m'%r['gain'])
    tx(688,1034,stat,21,ink,mono,'rm')
    _,head,sub=[n for n in notes if t>=n[0]][-1]
    tx(31,1101,head,36,ink,bold);tx(32,1156,sub,23,muted)
    line([(31,1209),(689,1209)],grid)
    tx(32,1243,'CX-H12   /   HUMAN PROFILE   /   SIMULATION  0.5×',17,grey,mono)
    return im
def recap():
    global d
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    line([(32,26),(688,26)],mint,5)
    tx(32,70,'BEASTBALL    /    OPEN FIELD',21,mint,bold)
    tx(30,146,'Read the pressure',68,ink,title)
    tx(32,218,'Controlled entries into the Keeper Zone',28,muted)
    rows=list(csv.DictReader(open('results/holdout.csv')))
    tx(32,300,'120 FRESH STARTS   /   SAME DEFENCE PER PAIR',19,muted,mono)
    for i,(key,name) in enumerate([('pressure','Read pressure and support'),('cut','Always cut inside'),('read','Read lateral spacing alone'),('lead','Always lead the wing'),('trail','Always use the trail runner'),('keep','Always hold the line')]):
        val=sum(z[key]=='entry' for z in rows)
        y=365+i*98
        col=mint if i==0 else '#80a6b1'
        tx(32,y,name,25,ink,bold)
        tx(688,y,str(val)+' / 120',24,col,mono,'rm')
        line([(32,y+36),(688,y+36)],grid,12)
        if val:line([(32,y+36),(32+val/120*656,y+36)],col,12)
    d.rounded_rectangle((29,962,691,1176),20,fill=field)
    tx(57,1007,'THE FORWARD OPTION',20,gold,bold)
    n=sum(r['lead']=='entry' and all(r[k]!='entry' for k in ['keep','cut','trail']) for r in rows)
    tx(57,1060,f'In {n} starts, only the forward pass',29,ink,bold)
    tx(57,1103,'got through among the four calls.',29,ink,bold)
    tx(32,1240,'CX-H12   /   SIMULATED DRILLS   /   NO SCORING',18,muted,mono)
    return im

if __name__=='__main__':
    if 'preview' in sys.argv:
        for j,(setup,call,_,__,stops,notes) in enumerate(cases):
            seq=data[setup,call]
            for k,t in enumerate([0,stops[-1],seq[-1]['ms']]):
                i=min(range(len(seq)),key=lambda i:abs(seq[i]['ms']-t))
                frame(j,i,True).save('../op%d%d.png'%(j,k))
        recap().save('../op5.png')
        sys.exit()
    out=sys.argv[1] if len(sys.argv)>1 else '../Beastball-OpenField.mp4'
    proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=sp.PIPE)
    for j,(setup,call,_,__,stops,notes) in enumerate(cases):
        seq=data[setup,call]
        def find(t):return min(range(len(seq)),key=lambda i:abs(t-seq[i]['ms']))
        pauses={find(t):34 for t in stops}
        pauses.update({0:29,len(seq)-1:55})
        keys={find(t) for t in [n*1000/60 for n in range(int(seq[-1]['ms']*.060)+1)]}|set(pauses)
        for i in sorted(keys):
            n=pauses.get(i,1);raw=frame(j,i,n>1).tobytes()
            for h in range(n):proc.stdin.write(raw)
    raw=recap().tobytes()
    for _ in range(195):proc.stdin.write(raw)
    proc.stdin.close();sys.exit(proc.wait())
