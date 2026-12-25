"""Render Beastball passing and shooting diagrams from CX traces."""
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
purple='#bdadff'
cases=[
 ('wing','The airborne relay','A   0:03 – 0:09', [800,1224,1663],[
   (0,'Show the shot','The first wing jumps with the ball above the shoulder.'),
   (450,'Send it across goal','The lob rises to 3.63 m on its way to the far wing.'),
   (1224,'Catch in the air','The receiver is 0.58 m off the ground at the catch.'),
   (1663,'Finish before landing','The ball leaves the hand 439 ms after the catch.'),
   (1904,'Across the keeper','The release is 4.92 m from the centre of goal.')]),
 ('seam','Pass into the gap','B   1:28 – 1:31',[450,922,1426],[
   (0,'Lead the runner','The receiver cuts diagonally with a marker in pursuit.'),
   (450,'Aim into space','The target moves 1.76 m during the planned flight.'),
   (922,'Gather on the move','The receiver takes the pass just before jumping.'),
   (1426,'Shoot to the far side','The shot goes to the opposite side of the goal.'),
   (1729,'Inside the curve','The ball crosses 1.80 m off centre and 1.55 m high.')]),
 ('flat','The grounded attempt','B   0:32 – 0:36',[564],[
   (0,'Test the same lane twice','First, keep the shooter on the ground.'),
   (564,'Release at 2.15 m','The blocker is already rising.'),
   (673,'The block closes the lane','The ball enters reach 109 ms after release.')]),
 ('wall','Over the block','B   0:32 – 0:36',[564,730],[
   (0,'Change only the takeoff','Keep the same target, run-up and blocker timing.'),
   (564,'Release at 3.06 m','Jumping adds 91 cm to the release height.'),
   (710,'Clear the raised hands','The ball starts above the goal and descends.'),
   (1075,'Just inside the arc','A release from 11.40 m earns three points.')]),
 ('centre','The keeper’s save','B   1:29 – 1:31',[564,880],[
   (0,'Test the central lane','Move the blocker aside and aim through the middle.'),
   (564,'Track the shot','The keeper reacts to delayed samples of the ball.'),
   (997,'No goal','The ball enters the keeper’s reach before the line.')])]
data={}
for s in csv.DictReader(open('results/paths.csv')):
    k=s.pop('drill'); data.setdefault(k,[]).append({j:float(v) if j!='result' else v for j,v in s.items()})
def frame(idx,i,hold):
    global d
    key,name,stamp,stops,notes=cases[idx];seq=data[key];r=seq[i];t=r['ms']
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    for j in range(5):
        x=31+133*j; line([(x,24),(x+124,24)],mint if j<=idx else '#28404a',5)
    tx(32,59,'BEASTBALL    /    PASSING & FINISHING',20,mint,bold)
    tx(688,59,f'0{idx+1}   /   05',20,muted,mono,'rm')
    tx(30,113,name,64,ink,title)
    tx(32,170,'REF  '+stamp,20,muted,mono)
    tx(688,170,('HOLD   ' if hold else 'SIM   ')+f'{t/1000:.3f} s',20,gold if hold else ink,mono,'rm')
    d.rounded_rectangle((28,201,692,735),19,fill=field)
    sc=[33,37,33,33,33][idx];base=[315,253,253,253,253][idx]
    def pt(z,p=''):return 360-sc*z[p+'y'],base-sc*z[p+'x']
    for j in range(-15,16):
        x=360+j*sc; y=base+j*sc
        if 39<x<681:line([(x,211),(x,725)],grid,1)
        if 217<y<722:line([(36,y),(684,y)],grid,1)
    for radius in (3,10):
        arc=[(360+sc*radius*m.cos(a*m.pi/180),base+sc*radius*m.sin(a*m.pi/180)) for a in range(181)]
        for j in range(0,180,4):
            part=arc[j:j+3]
            if all(40<x<680 and y<725 for x,y in part):line(part,'#52727a',2)
    d.rounded_rectangle((360-3*sc,base-30,360+3*sc,base),7,fill='#22474b')
    line([(38,base),(682,base)],grey,2)
    line([(360-3*sc,base),(360+3*sc,base)],ink,4)
    tx(360,base-16,'GOAL',16,ink,mono,'mm')
    tx(48,226,'PLAN',16,muted,mono)
    tx(670,226,'1 m GRID',16,muted,mono,'rm')
    for p,c,tag in [('p',mint,'P'),('b',coral,'D'),('k',purple,'K'),('r',mint,'R' if idx<2 else 'S')]:
        if p=='p' and idx>=2:continue
        x,y=pt(r,p);trail=[pt(z,p) for z in seq[:i+1]]
        if i:line(trail,{'p':'#347265','r':'#347265','k':'#675b90','b':'#965b51'}[p],5)
        lift=r[p+'z']
        if lift>.03:d.ellipse((x-20-lift*4,y-20-lift*4,x+20+lift*4,y+20+lift*4),outline=c,width=2)
        if p=='k' or (p=='b' and idx in [2,3]):
            w=sc*(1.03 if p=='k' else .68)
            line([(x-w,y),(x+w,y)],c,7)
        dot(x,y,18,bg);dot(x,y,15,c);tx(x,y,tag,17,bg,bold,'mm')
    for stage in (1,3):
        path=[pt(z) for z in seq[:i+1] if z['stage']==stage]
        if len(path)>1:line(path,gold,4)
    x,y=pt(r);dot(x,y,11,bg);dot(x,y,8,gold);dot(x-2,y-2,3,ink)
    for x,c,l in [(33,mint,'Attack'),(196,coral,'Defender'),(399,purple,'Keeper'),(583,gold,'Ball')]:
        dot(x+7,766,7,c);tx(x+24,766,l,20,ink,bold)
    line([(31,798),(689,798)],grid)
    tx(33,832,'BALL HEIGHT',17,muted,bold)
    tx(394,832,f"{r['z']:.2f} m",22,gold,mono,'rm')
    tx(558,832,'GOAL  /  FRONT',17,muted,bold,'mm')
    def chart(z):return 70+320*z['ms']/seq[-1]['ms'],1010-37*z['z']
    for v in [0,1,2,3,4]:
        y=1010-37*v;line([(69,y),(393,y)],grid,2);tx(45,y,str(v),15,muted,mono,'mm')
    for st,c in [(0,mint),(1,gold),(2,mint),(3,gold)]:
        path=[chart(z) for z in seq[:i+1] if z['stage']==st]
        if len(path)>1:line(path,c,4)
    dot(*chart(r),6,gold)
    cx=555;cy=1010;zsc=41
    d.pieslice((cx-123,cy-123,cx+123,cy+123),180,360,fill=field,outline=ink,width=3)
    for n in (-2,-1,0,1,2):
        x=cx+n*zsc;line([(x,cy-3),(x,cy-m.sqrt(9-n*n)*zsc+4)],grid,2)
    for n in (1,2):
        w=m.sqrt(9-n*n)*zsc-4;line([(cx-w,cy-n*zsc),(cx+w,cy-n*zsc)],grid,2)
    xx=cx-r['ky']*zsc;line([(xx-24,cy-55),(xx+24,cy-55)],purple,5)
    line([(xx,cy-6),(xx,cy-60)],purple,8);dot(xx,cy-72,8,purple)
    if r['stage']==3 and abs(r['y'])<3.25:
        dot(cx-r['y']*zsc,cy-r['z']*zsc,8,bg);dot(cx-r['y']*zsc,cy-r['z']*zsc,6,gold)
    line([(31,1041),(689,1041)],grid)
    label=['WINDUP','PASS IN FLIGHT','IN HAND','SHOT IN FLIGHT'][int(r['stage'])]
    res=r['result']
    if res=='goal':label=f"GOAL    +{int(r['points'])} PTS"
    elif res!='live':label=res.upper()
    tx(32,1078,label,23,coral if res in ('blocked','saved') else gold,bold)
    tx(688,1078,('GROUND SHOT' if key=='flat' else 'JUMP SHOT') if r['stage']==3 else ('AIRBORNE' if r['rz']>.01 else 'ON FOOT'),18,muted,mono,'rm')
    _,head,sub=[n for n in notes if t>=n[0]][-1]
    tx(31,1137,head,35,ink,bold);tx(32,1190,sub,23,muted)
    tx(32,1248,'CX-H12   /   HUMAN PROFILE   /   SIMULATION  0.4×',17,grey,mono)
    return im
if __name__=='__main__':
    if 'preview' in sys.argv:
        for j,(key,_,__,stops,_) in enumerate(cases):
            seq=data[key];i=min(range(len(seq)),key=lambda i:abs(seq[i]['ms']-stops[-1])) if j<2 else len(seq)-1
            frame(j,i,True).save('../sview%d.png'%j)
        sys.exit()
    out=sys.argv[1] if len(sys.argv)>1 else '../Beastball-Finishing.mp4'
    proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=sp.PIPE)
    for j,(key,_,__,stops,_) in enumerate(cases):
        seq=data[key]
        def find(t):return min(range(len(seq)),key=lambda i:abs(t-seq[i]['ms']))
        pauses={find(t):25 for t in stops}
        pauses.update({0:21,len(seq)-1:44})
        keys={find(t) for t in [n*1000/75 for n in range(int(seq[-1]['ms']*.075)+1)]}|set(pauses)
        for i in sorted(keys):
            n=pauses.get(i,1);raw=frame(j,i,n>1).tobytes()
            for h in range(n):proc.stdin.write(raw)
    proc.stdin.close();sys.exit(proc.wait())
