# D3: dense full-coverage composition. Reuses helpers from comp.py
exec(open('comp.py').read().split('# ============ D1')[0])
import random, math

ox,oy=30,30
T=lambda x,y:(ox+x,oy+y)
b=board(ox,oy)

# ---------- dense gear field ----------
random.seed(9)
placed=[]  # (x,y,r) for overlap control
def put(x,y,r,teeth,fill,rot,op=1.0):
    placed.append((x,y,r))
    g=gear(x,y,r,teeth,fill=fill,rot=rot)
    if op<1: g=g.replace('stroke="#16130f"','stroke="none"').replace(f'fill="{fill}"',f'fill="{fill}" opacity="{op}"',1)
    return g

field=""
# deep layer: faint large gears everywhere (the depths)
for (x,y,r) in [(80,80,60),(240,90,50),(420,70,64),(560,80,52),(60,260,56),(530,240,60),(80,480,58),(250,300,48),(560,430,54),(60,660,52),(250,560,56),(430,540,48),(560,640,56),(140,850,54),(420,860,58),(330,150,44),(330,700,60),(480,760,44)]:
    field+=deep(*T(x,y),r,16,rot=random.uniform(0,1),op=random.uniform(0.12,0.2))
# mid layer: medium gears dense
mids=[(95,150,38),(200,60,30),(310,90,34),(470,120,36),(560,170,30),(70,340,34),(180,380,30),(300,420,36),(430,330,32),(540,360,30),(90,540,30),(200,520,34),(330,500,28),(470,470,34),(560,520,30),(90,760,28),(300,640,32),(180,860,30),(480,860,34),(560,760,28),(420,640,26),(260,760,26),(350,220,30),(150,220,26)]
for (x,y,r) in mids:
    field+=put(*T(x,y),r,random.choice([10,12,14]),random.choice([METAL,METAL2,"#5e5952","#7b756b"]),random.uniform(0,1))
# front layer: small bright gears scattered between
smalls=[(150,110,18),(260,150,16),(390,160,18),(510,90,16),(40,200,16),(230,260,18),(140,300,14),(480,220,16),(590,290,14),(40,420,16),(260,460,14),(370,380,16),(510,420,14),(40,600,14),(150,600,18),(270,600,14),(390,560,16),(540,590,16),(120,700,14),(230,700,16),(360,740,14),(540,700,18),(60,860,16),(330,860,16),(560,860,14),(420,760,14),(60,90,14),(330,330,18),(450,390,14)]
for (x,y,r) in smalls:
    field+=put(*T(x,y),r,random.choice([8,9,10]),random.choice([METAL,"#8f887c",METAL2]),random.uniform(0,1))
b+=field

# ---------- organs ----------
# heart upper-left, nestled in gears
hx,hy=T(150,180)
rx_,ry_=T(215,230); 
# lungs lower area
lx1,ly1=T(430,790)   # big right lung
lx2,ly2=T(180,700)   # smaller left lung rotated
# bellows center-left
bx,by=T(90,430)
# throat upper-right embedded
txx,tyy=T(520,230)

# liquid network first (behind some gears visually, draw mid-order)
# arteries: bright red tree from heart across the board
art=(f"M{hx+20},{hy+60} C{hx+60},{hy+90} {rx_+20},{ry_+30} {rx_+40},{ry_+70}")
b+=tube(art,5,bright=True)
a2=(f"M{rx_+40},{ry_+70} C{rx_+90},{ry_+120} {bx+130},{by-40} {bx+90},{by+20}")
b+=tube(a2,4.5,bright=True)
a3=(f"M{rx_+40},{ry_+70} C{rx_+160},{ry_+60} {txx-60},{tyy+30} {txx-30},{tyy+60}")
b+=tube(a3,3.5,bright=True)
a4=(f"M{bx+90},{by+20} C{bx+180},{by+120} {lx1-60},{ly1-140} {lx1-30},{ly1-90}")
b+=tube(a4,4.5,bright=True)
a5=(f"M{bx+90},{by+20} C{bx+60},{by+120} {lx2+40},{ly2-120} {lx2+30},{ly2-60}")
b+=tube(a5,4,bright=True)
# veins: darker purple-red return paths, different routes
def vein(d,w=4):
    return f'<path d="{d}" stroke="#31131f" stroke-width="{w+2.5}" fill="none" opacity="0.8"/><path d="{d}" stroke="#5c2231" stroke-width="{w}" fill="none" opacity="0.65"/>'
b+=vein(f"M{lx1+30},{ly1-40} C{lx1+90},{ly1-160} {txx+40},{tyy+160} {txx+20},{tyy+90}")
b+=vein(f"M{lx2-20},{ly2+30} C{lx2-90},{ly2+60} {hx-70},{hy+140} {hx-30},{hy+70}")
b+=vein(f"M{txx+10},{tyy+70} C{txx+60},{tyy+30} {hx+160},{hy-20} {hx+40},{hy-10}",3.5)
# capillary fans into flesh patch zones
for (cxp,cyp,seed) in [(T(330,300)[0],T(330,300)[1],61),(T(500,600)[0],T(500,600)[1],62),(T(120,830)[0],T(120,830)[1],63)]:
    random.seed(seed)
    for i in range(5):
        ang=random.uniform(0,6.28); ln=random.uniform(20,45)
        b+=veinpath(cxp,cyp,cxp+math.cos(ang)*ln,cyp+math.sin(ang)*ln,w=1.2,seed=seed*10+i,col="#7a3040")

# throat cut tube: artery a3 ends capped before throat
sx,sy=T(455,270)
b+=f'<line x1="{sx}" y1="{sy}" x2="{sx+13}" y2="{sy+8}" stroke="{METAL_D}" stroke-width="6" stroke-linecap="round"/><circle cx="{sx+14}" cy="{sy+9}" r="3.5" fill="{METAL}"/>'

# ratchet + heart + drive gears
b+=ratchet(rx_,ry_,22)
b+=gear(*T(160,320),46,16,fill=METAL,rot=0.3)
b+=gear(*T(250,420),30,11,fill=METAL2,rot=0.5)
b+=crankrod(*T(160,320),46,2.1,bx+24,by-6)
b+=heart(hx,hy,1.25,rot=-6)
# bellows + lungs
b+=bellows(bx,by,50,82)
b+=lung(lx1,ly1,1.55,flip=True,rot=5)
b+=lung(lx2,ly2,1.15,rot=-80)
b+=bronchus(bx+25,by+82,lx2+10,ly2-40,6.5)
b+=bronchus(bx+32,by+82,lx1-50,ly1-80,7)
# throat embedded
b+=throat(txx,tyy,1.0,rot=8)
b+=fleshstrands(txx-25,tyy-30,txx+30,tyy+130,n=4,seed=71)

# flesh patches growing over gears
b+=membrane(*T(300,260),*T(400,330),*T(290,360),seed=81,alpha=0.95)
b+=membrane(*T(480,560),*T(580,620),*T(490,680),seed=82,alpha=0.95)
b+=membrane(*T(60,800),*T(180,830),*T(90,890),seed=83,alpha=0.95)
b+=membrane(*T(340,60),*T(450,90),*T(380,150),seed=84,alpha=0.9)

# eyes
ex1,ey1=T(320,200); b+=eye(ex1,ey1,27,"new",look=(3,2))
ex2,ey2=T(565,470); b+=eye(ex2,ey2,16,"old",look=(-2,1)); b+=note(ex2-26,ey2+28,"REV 4")
ex3,ey3=T(70,640); b+=eye(ex3,ey3,20,"crossed",look=(1,-1))
b+=eye(*T(250,420),0.1)  # placeholder overwritten tiny - skip
b=b.replace('<circle cx="0"','<circle cx="-999"')  # safety no-op
# trapped eye in gear cluster mid-right
trx,try_=T(430,410)
b+=gear(trx,try_,34,12,fill="#5e5952",rot=0.2)
b+=eye(trx+6,try_-4,12,"trapped",look=(2,1))
hex,hey=T(360,540)
b+=f'<circle cx="{hex}" cy="{hey}" r="10" fill="none" stroke="{NOTE}" stroke-width="1" stroke-dasharray="2 2"/>'

# little mechanisms: escapement, cam-tapper, worm drive, chain run, twitch cable
# 1 small escapement near top center
esx,esy=T(380,200)
b+=ratchet(esx,esy,12)+f'<line x1="{esx-4}" y1="{esy-24}" x2="{esx+6}" y2="{esy-8}" stroke="{METAL}" stroke-width="3"/><circle cx="{esx-5}" cy="{esy-26}" r="4" fill="{METAL2}"/>'
# 2 cam + follower rod tapping a membrane patch
cmx,cmy=T(520,620)
b+=f'<ellipse cx="{cmx}" cy="{cmy}" rx="14" ry="10" fill="{METAL2}" stroke="#111" transform="rotate(30 {cmx} {cmy})"/><line x1="{cmx+4}" y1="{cmy-12}" x2="{cmx+10}" y2="{cmy-44}" stroke="{METAL}" stroke-width="3.5"/><circle cx="{cmx+10}" cy="{cmy-46}" r="3" fill="{METAL_D}"/>'
# 3 worm drive lower left
wmx,wmy=T(120,480)
b+=f'<rect x="{wmx-4}" y="{wmy-30}" width="8" height="60" rx="4" fill="{METAL2}" stroke="#111"/>'+"".join(f'<line x1="{wmx-4}" y1="{wmy-28+i*6}" x2="{wmx+4}" y2="{wmy-24+i*6}" stroke="#16130f" stroke-width="1.2"/>' for i in range(9))
# 4 chain run across bottom gears
chx,chy=T(320,850)
b+=f'<path d="M{chx},{chy} L{chx+130},{chy-30}" stroke="#2c2721" stroke-width="7" fill="none" stroke-dasharray="4 3"/>'
# 5 twitch cable (mechanical tendon) pulling flesh patch edge
twx,twy=T(300,300)
b+=f'<path d="M{twx},{twy} C{twx+40},{twy+60} {twx+90},{twy+80} {twx+130},{twy+130}" stroke="#cbb" stroke-width="1.8" fill="none" opacity="0.8"/>'

# notes
b+=note(*T(120,140),"drill 4mm  x2  -&gt;",9,-6)
b+=note(*T(420,350),"|||| |||",9,7)
b+=note(*T(200,800),"v2?",9,-4)
b+=plaque(*T(370,872),w=160)

D3L=[("1","lungs - embedded in dense machinery"),("2","heart - gear-nested, V1 bracket"),
 ("3","ratchet - heartbeat ticks the machine"),("4","dominant eye"),("5","REV 4 eye"),("6","crossed-out eye"),
 ("7","trapped eye in gear cluster"),("8","hidden eye"),("9","throat in the gears; artery CUT + capped"),
 ("10","arteries - bright, pulse outward from heart"),("13","veins - darker return paths + capillary fans"),
 ("11","plaque"),("12","field: ~60 gears in 3 depths; most are PASSIVE, driven by meshing"),
 ("14","little mechanisms: escapement, cam-tapper, worm drive, chain, twitch cable"),("15","flesh patches growing over the gear field")]
marks=[(lx1-30,ly1-30,*T(560,880)),(hx,hy,*T(60,80)),(rx_,ry_,*T(250,270)),(ex1,ey1,*T(375,170)),(ex2,ey2,*T(590,510)),
 (ex3,ey3,*T(40,600)),(trx+6,try_-4,*T(480,380)),(hex,hey,*T(395,575)),(txx,tyy,*T(575,270)),(hx+140,hy+130,*T(285,120)),
 (lx1+70,ly1-90,*T(585,700)),(450,885,*T(330,880)),(esx,esy,*T(430,230)),(cmx,cmy,*T(565,655)),(wmx,wmy,*T(60,510)),
 (300,270,*T(240,310))]
# adjust legend numbering order to match list above
order=[1,2,3,4,5,6,7,8,9,10,13,11,12,14,15]
items=[]
num=1
labelsmap={1:"lungs - embedded in dense machinery",2:"heart - gear-nested, V1 bracket",3:"ratchet - heartbeat ticks the machine",
 4:"dominant eye",5:"REV 4 eye",6:"crossed-out eye",7:"trapped eye in gear cluster",8:"hidden eye",9:"throat in the gears; artery CUT + capped",
 10:"arteries - bright, pulse outward from heart",13:"veins - darker return paths + capillary fans",11:"plaque",
 12:"field: ~60 gears in 3 depths; most PASSIVE, driven by meshing",14:"little mechanisms: escapement, cam-tapper, worm, chain, twitch cable",15:"flesh patches over the field"}
for (x,y,lxx,lyy),n in zip(marks,order):
    b+=label(n,x,y,lxx,lyy)
    items.append((n,labelsmap[n]))
leg,yend=legend(690,60,"D3. THE FIELD",["Full-coverage gear field in three depths. Organs embedded, not placed on top.","Liquid circulation returns: closed loop, arteries pulse outward, veins return.","Little mechanisms everywhere - most motion comes free from meshing."],items)
body=b+leg
open("D3_field.svg","w").write(svg(1040,985,body))
print("ok")
