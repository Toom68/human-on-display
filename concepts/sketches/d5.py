# D5: FINAL COMPOSITION - LANDSCAPE (914 x 610)
exec(open('comp.py').read().split('# ============ D1')[0])
import random, math

ox,oy=30,30
T=lambda x,y:(ox+x,oy+y)
b=f'<rect x="{ox}" y="{oy}" width="914" height="610" fill="url(#wood)" stroke="#0a0806" stroke-width="3"/>'

random.seed(11)
# ---- dark inlets first (under gears) ----
b+=cavity(*T(440,330),85,60)+cavity(*T(880,300),60,80)+cavity(*T(490,120),70,45)+cavity(*T(200,540),80,45)

# ---- gear field ----
field=""
# deep faint layer
for (x,y,r) in [(90,80,54),(250,60,48),(430,75,56),(620,70,50),(800,85,52),(60,215,50),(350,160,44),(560,165,46),(760,180,44),
                (115,345,52),(305,300,46),(480,290,50),(660,270,44),(90,470,48),(280,440,52),(455,420,46),(640,410,48),(820,450,44),
                (185,555,44),(400,540,48),(600,530,44),(780,555,46)]:
    field+=deep(*T(x,y),r,16,rot=random.uniform(0,1),op=random.uniform(0.11,0.19))
# mid layer
mids=[(95,140,34),(200,70,28),(330,90,30),(480,60,30),(610,110,32),(730,80,28),(860,120,30),
      (60,290,30),(180,220,32),(300,180,26),(420,200,30),(560,230,28),(680,150,30),(800,240,26),
      (70,400,28),(210,350,30),(340,330,28),(560,330,30),(700,320,32),(830,380,28),
      (130,520,30),(300,500,26),(470,480,30),(610,470,28),(740,500,30),(870,520,26),(380,560,26)]
for (x,y,r) in mids:
    field+=gear(*T(x,y),r,random.choice([10,12,14]),fill=random.choice([METAL,METAL2,"#5e5952","#7b756b"]),rot=random.uniform(0,1))
# small front gears
smalls=[(150,110,16),(260,130,14),(390,130,16),(520,100,14),(660,60,14),(770,140,16),(900,180,14),
        (40,180,14),(240,260,16),(350,250,14),(470,160,14),(620,200,16),(740,210,14),(880,330,14),
        (30,340,14),(140,290,14),(270,410,16),(410,380,14),(520,380,16),(630,370,14),(770,420,14),
        (60,560,14),(240,560,16),(340,470,14),(540,440,14),(680,560,16),(800,560,14),(900,470,14),
        (200,470,14),(450,540,14),(580,530,14)]
for (x,y,r) in smalls:
    field+=gear(*T(x,y),r,random.choice([8,9,10]),fill=random.choice([METAL,"#8f887c",METAL2]),rot=random.uniform(0,1))
b+=field

# ---- blood spatter arcs flung from a few moving gears ----
def spatter(cx,cy,r,seed):
    random.seed(seed); out=""
    for i in range(3):
        a0=random.uniform(0,6.28); rr=r+random.uniform(15,50); sw=random.uniform(0.5,1.4)
        x1,y1=cx+rr*math.cos(a0),cy+rr*math.sin(a0)
        x2,y2=cx+rr*math.cos(a0+0.9),cy+rr*math.sin(a0+0.9)
        mx,my=cx+(rr+18)*math.cos(a0+0.45),cy+(rr+18)*math.sin(a0+0.45)
        out+=f'<path d="M{x1:.0f},{y1:.0f} Q{mx:.0f},{my:.0f} {x2:.0f},{y2:.0f}" stroke="{BLOOD}" stroke-width="{sw}" fill="none" opacity="0.55" stroke-dasharray="{random.randint(2,5)} {random.randint(2,4)}"/>'
    return out
b+=spatter(*T(300,180),26,101)+spatter(*T(560,330),30,102)+spatter(*T(200,470),30,103)


# metal plates - flat covers with bolt holes, part of the layered metal
for (plx,ply,plw,plh,prot) in [(95,160,95,60,-4),(440,70,80,52,3),(590,420,105,62,-2),(185,520,75,48,5),(700,60,70,44,-6)]:
    pxX,pyY=T(plx,ply)
    b+=plate(pxX,pyY,plw,plh,[],rot=prot,fill="#23201b")

# ---- organs & chain: heart left -> machine flows right ----
hx,hy=T(190,240)
rx_,ry_=T(280,300)
bx,by=T(540,280)      # bellows vertical center
lx1,ly1=T(710,440)    # big lung right
lx2,ly2=T(400,470)    # small lung lower-center, sideways
txx,tyy=T(855,140)    # throat exiled upper-right corner

# arteries: bright, pulsing, long horizontal runs
b+=tube(f"M{hx+30},{hy+55} C{hx+70},{hy+80} {rx_+10},{ry_+20} {rx_+30},{ry_+40}",5,bright=True)
b+=tube(f"M{rx_+30},{ry_+40} C{rx_+120},{ry_+60} {bx-60},{by-30} {bx+20},{by+10}",4.5,bright=True)
b+=tube(f"M{bx+20},{by+10} C{bx+120},{by+40} {lx1-80},{ly1-100} {lx1-30},{ly1-70}",4.5,bright=True)
b+=tube(f"M{bx+20},{by+10} C{bx-60},{by+90} {lx2+40},{ly2-80} {lx2+20},{ly2-40}",4,bright=True)
b+=tube(f"M{rx_+30},{ry_+40} C{rx_+200},{ry_+20} {txx-140},{tyy+40} {txx-80},{tyy+80}",3.5,bright=True)

# PIPE HIGHWAY: paired thick clear mains, supply (bright) + return (dark), straight+level, flange clamps
hy1=365; hy2=392  # board-relative y
x0h,x1h=T(70,0)[0],T(865,0)[0]
yy1,yy2=T(0,hy1)[1],T(0,hy2)[1]
for yy,col,pulse in ((yy1,"#c0392b",True),(yy2,"#5c2231",False)):
    b+=f'<path d="M{x0h},{yy} L{x1h},{yy}" stroke="#1a1512" stroke-width="15" opacity="0.85"/>'
    b+=f'<path d="M{x0h},{yy} L{x1h},{yy}" stroke="{col}" stroke-width="9" opacity="0.55"/>'
    if pulse: b+=f'<path d="M{x0h},{yy} L{x1h},{yy}" stroke="#ff7766" stroke-width="5" stroke-dasharray="8 46"/>'
    b+=f'<path d="M{x0h},{yy-5} L{x1h},{yy-5}" stroke="#ffffff" stroke-width="1.5" opacity="0.25"/>'
    for cxp in range(130,860,105):
        cxpX=T(cxp,0)[0]
        b+=f'<rect x="{cxpX-5}" y="{yy-11}" width="10" height="22" rx="2" fill="{METAL_D}" stroke="#111" stroke-width="0.8"/>'
        b+=f'<circle cx="{cxpX}" cy="{yy-8}" r="1.4" fill="#0d0d0d"/><circle cx="{cxpX}" cy="{yy+8}" r="1.4" fill="#0d0d0d"/>'
# tee flanges where organic arteries splice into the mains
for txx2,tyy2 in [(300,hy1),(520,hy1),(650,hy2),(430,hy2)]:
    tX,tY=T(txx2,tyy2)
    b+=f'<circle cx="{tX}" cy="{tY}" r="9" fill="{METAL2}" stroke="#111"/><circle cx="{tX}" cy="{tY}" r="4" fill="#3a2018"/>'
# organic artery splices down into lungs zone from supply main
b+=tube(f"M{T(520,hy1)[0]},{T(520,hy1)[1]+6} C{T(560,hy1)[0]},{T(560,hy1+40)[1]} {lx1-70},{ly1-80} {lx1-35},{ly1-55}",4,bright=True)
b+=tube(f"M{T(300,hy1)[0]},{T(300,hy1)[1]+6} C{T(330,hy1)[0]},{T(330,hy1+50)[1]} {lx2+30},{ly2-30} {lx2+15},{ly2-15}",3.5,bright=True)
# feed pipe from heart/pump up into supply main left end
b+=tube(f"M{hx+35},{hy+70} C{hx+60},{hy+120} {x0h+30},{yy1+60} {x0h+40},{yy1+5}",5,bright=True)
# return main drains back to heart
b+=tube(f"M{x0h+40},{yy2+5} C{x0h+20},{yy2+70} {hx-10},{hy+120} {hx-5},{hy+75}",4.5)

# veins: darker returns, low paths
def vein(d,w=4):
    return f'<path d="{d}" stroke="#31131f" stroke-width="{w+2.5}" fill="none" opacity="0.8"/><path d="{d}" stroke="#5c2231" stroke-width="{w}" fill="none" opacity="0.65"/>'
b+=vein(f"M{lx1+20},{ly1+50} C{lx1-60},{ly1+90} {hx+180},580 {hx+20},{hy+90}")
b+=vein(f"M{lx2-10},{ly2+60} C{lx2-80},{ly2+80} {hx-20},{hy+140} {hx-10},{hy+80}")
b+=vein(f"M{txx+30},{tyy+110} C{txx+40},{tyy+200} {txx-20},480 {txx-60},500",3.5)
# cut artery near throat: capped
# throat artery = pipe branch off supply main with VALVE WHEEL closed
vx,vy=T(770,300)
b+=tube(f"M{T(770,hy1)[0]},{T(770,hy1)[1]-4} L{vx},{vy+10}",4,bright=False)
b+=tube(f"M{vx},{vy-8} L{txx-40},{tyy+90}",3.5)
b+=f'<circle cx="{vx}" cy="{vy}" r="7" fill="{METAL2}" stroke="#111"/>'
b+=f'<circle cx="{vx}" cy="{vy-16}" r="9" fill="none" stroke="{METAL}" stroke-width="3"/><circle cx="{vx}" cy="{vy-16}" r="2.4" fill="{METAL}"/>'+"".join(f'<line x1="{vx+9*math.cos(a):.1f}" y1="{vy-16+9*math.sin(a):.1f}" x2="{vx+13*math.cos(a):.1f}" y2="{vy-16+13*math.sin(a):.1f}" stroke="{METAL}" stroke-width="2.4"/>' for a in [i*math.pi/4 for i in range(8)])
b+=f'<line x1="{vx}" y1="{vy-7}" x2="{vx}" y2="{vy+8}" stroke="{METAL}" stroke-width="4"/>'
sx,sy=T(770,300)
# capillary fans into flesh zones
for (cxp,cyp,seed) in [(T(380,110)[0],T(380,110)[1],61),(T(650,500)[0],T(650,500)[1],62),(T(130,560)[0],T(130,560)[1],63)]:
    random.seed(seed)
    for i in range(5):
        ang=random.uniform(0,6.28); ln=random.uniform(18,40)
        b+=veinpath(cxp,cyp,cxp+math.cos(ang)*ln,cyp+math.sin(ang)*ln,w=1.2,seed=seed*10+i,col="#7a3040")

# drive train gears near heart/ratchet/bellows
b+=ratchet(rx_,ry_,22)
b+=gear(*T(300,180),40,15,fill=METAL,rot=0.25)
b+=gear(*T(430,280),30,11,fill=METAL2,rot=0.55)
b+=crankrod(*T(430,280),30,2.0,bx+25,by-6)
# heart with ribcage: draw ribs over heart
b+=heart(hx,hy,1.25,rot=-6)
# ribcage: curved steel ribs arching over heart, half-built (4 present, mounts for more)
def rib(x,y,w,h,rot=0,broken=False):
    p=f"M{x},{y} q{w*0.5},{-h} {w},0"
    col=METAL if not broken else METAL2
    return (f'<path d="{p}" stroke="{col}" stroke-width="10" fill="none" stroke-linecap="round" transform="rotate({rot} {x+w/2} {y})"/>'
            f'<circle cx="{x}" cy="{y}" r="3" fill="#1c1c1c"/><circle cx="{x+w}" cy="{y}" r="3" fill="#1c1c1c"/>')
b+=rib(hx-58,hy-30,70,26,rot=-8)+rib(hx-60,hy+2,78,30,rot=-4)+rib(hx-56,hy+32,74,28,rot=2)
b+=rib(hx+10,hy-32,52,22,rot=6,broken=True)
# empty mounts + marker lines for planned ribs
for my in (-46,48):
    b+=f'<circle cx="{hx-52}" cy="{hy+my}" r="2.5" fill="none" stroke="#0e0e0e" stroke-width="1.3"/><circle cx="{hx+30}" cy="{hy+my}" r="2.5" fill="none" stroke="#0e0e0e" stroke-width="1.3"/>'
b+=f'<path d="M{hx-56},{hy-46} L{hx+34},{hy-46}" stroke="{NOTE}" stroke-width="1" stroke-dasharray="3 3"/>'
# bellows + lungs
b+=bellows(bx,by,50,82)
b+=lung(lx1,ly1,1.55,flip=True,rot=-8)
b+=lung(lx2,ly2,1.1,rot=-95)
b+=bronchus(bx+25,by+82,lx2+20,ly2-30,6)
b+=bronchus(bx+32,by+82,lx1-60,ly1-60,7)

# trachea: merged airway runs toward throat - TORN apart mid-run
tj1x,tj1y=T(640,300); tj2x,tj2y=T(760,230); tkx,tky=T(830,185)
b+=f'<path d="M{bx+30},{by+86} C{tj1x-80},{tj1y+60} {tj1x-30},{tj1y+20} {tj1x},{tj1y}" stroke="{FAT}" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.9"/>'
b+=f'<path d="M{tj1x},{tj1y} C{tj1x+40},{tj1y-25} {tj2x-30},{tj2y+15} {tj2x},{tj2y}" stroke="{FAT}" stroke-width="10" fill="none" opacity="0.9"/>'
# torn end 1: jagged
for i in range(4):
    b+=f'<path d="M{tj2x+i*2-4},{tj2y+i-3} l{3+i%2*2},{-4+i*2}" stroke="{FLESH_D}" stroke-width="2.5" fill="none"/>'
b+=f'<ellipse cx="{tj2x+2}" cy="{tj2y+2}" rx="6" ry="4" fill="{BLOOD}"/>'
# other torn end near throat, clamped with vice clamp
b+=f'<path d="M{tkx},{tky} C{tkx-15},{tky+20} {tkx-8},{tky+40} {txx-15},{tyy+55}" stroke="{FAT}" stroke-width="9" fill="none" opacity="0.85"/>'
b+=f'<rect x="{tkx-12}" y="{tky-6}" width="20" height="12" rx="2" fill="{METAL}" stroke="#111" transform="rotate(-30 {tkx} {tky})"/><line x1="{tkx+6}" y1="{tky+2}" x2="{tkx+16}" y2="{tky-6}" stroke="{METAL}" stroke-width="3"/>'
b+=f'<ellipse cx="{tkx-6}" cy="{tky+4}" rx="5" ry="3.5" fill="{BLOOD}"/>'
# throat + strands
b+=throat(txx,tyy,0.95,rot=8)
b+=fleshstrands(txx-25,tyy-20,txx+20,tyy+110,n=4,seed=71)
# flesh patches
b+=membrane(*T(330,60),*T(450,80),*T(370,160),seed=81,alpha=0.95)
b+=membrane(*T(600,440),*T(700,490),*T(620,545),seed=82,alpha=0.95)
b+=membrane(*T(70,510),*T(180,530),*T(110,595),seed=83,alpha=0.95)
# jammed gears: flesh-choked, bloodied, broken teeth - drawn as gear + heavy membrane + blood blob
for jx,jy,jr in [(260,390,30),(700,210,26)]:
    jX,jY=T(jx,jy)
    b+=gear(jX,jY,jr,12,fill="#4e4038",rot=0.4)
    b+=membrane(jX-jr,jY-jr,jX+jr,jY-jr//2,jX,jY+jr,seed=jx,alpha=1.0)
    b+=f'<ellipse cx="{jX+4}" cy="{jY+6}" rx="{jr*0.55:.0f}" ry="{jr*0.35:.0f}" fill="{BLOOD}" opacity="0.75"/>'
    b+=f'<ellipse cx="{jX-jr//2}" cy="{jY+jr//2}" rx="5" ry="8" fill="{BLOOD}" opacity="0.85"/>'
# eyes

# voice machinery next to throat: mini bellows + drive pulley with SLACK BELT slipped off
vmx,vmy=T(872,260)
b+=bellows(vmx,vmy,26,40)
pvx,pvy=T(835,300)
b+=f'<circle cx="{pvx}" cy="{pvy}" r="12" fill="{METAL2}" stroke="#111"/><circle cx="{pvx}" cy="{pvy}" r="3.5" fill="#111"/>'
b+=f'<circle cx="{vmx+13}" cy="{vmy+48}" r="7" fill="{METAL2}" stroke="#111"/>'
b+=f'<path d="M{pvx+8},{pvy+9} C{pvx+30},{pvy+30} {vmx+30},{vmy+60} {vmx+18},{vmy+52}" stroke="#2c2721" stroke-width="4" fill="none"/>'
b+=f'<path d="M{pvx-10},{pvy+6} C{pvx-16},{pvy+26} {pvx+2},{pvy+34} {pvx+14},{pvy+24}" stroke="#2c2721" stroke-width="4" fill="none" opacity="0.8"/>'
ex1,ey1=T(370,140); b+=eye(ex1,ey1,27,"new",look=(3,2))
ex2,ey2=T(795,330); b+=eye(ex2,ey2,16,"old",look=(-2,1)); b+=note(ex2-26,ey2+28,"REV 4")
ex3,ey3=T(110,470); b+=eye(ex3,ey3,20,"crossed",look=(1,-1))

# occluding gear in front of REV4 eye - wide teeth, eye covered intermittently
ogx,ogy=ex2,ey2
b+=gear(ogx,ogy,24,5,fill=METAL,rot=0.15)

trx,try_=T(505,250)
b+=gear(trx,try_,32,12,fill="#5e5952",rot=0.2)
b+=eye(trx+6,try_-4,12,"trapped",look=(2,1))
hex,hey=T(440,330)
b+=f'<circle cx="{hex}" cy="{hey}" r="10" fill="none" stroke="{NOTE}" stroke-width="1" stroke-dasharray="2 2"/>'
# little mechanisms
esx,esy=T(330,230)
b+=ratchet(esx,esy,12)+f'<line x1="{esx-4}" y1="{esy-24}" x2="{esx+6}" y2="{esy-8}" stroke="{METAL}" stroke-width="3"/><circle cx="{esx-5}" cy="{esy-26}" r="4" fill="{METAL2}"/>'
cmx,cmy=T(655,500)
b+=f'<ellipse cx="{cmx}" cy="{cmy}" rx="13" ry="9" fill="{METAL2}" stroke="#111" transform="rotate(30 {cmx} {cmy})"/><line x1="{cmx+4}" y1="{cmy-11}" x2="{cmx+10}" y2="{cmy-40}" stroke="{METAL}" stroke-width="3.5"/><circle cx="{cmx+10}" cy="{cmy-42}" r="3" fill="{METAL_D}"/>'
wmx,wmy=T(60,300)
b+=f'<rect x="{wmx-4}" y="{wmy-28}" width="8" height="56" rx="4" fill="{METAL2}" stroke="#111"/>'+"".join(f'<line x1="{wmx-4}" y1="{wmy-26+i*6}" x2="{wmx+4}" y2="{wmy-22+i*6}" stroke="#16130f" stroke-width="1.2"/>' for i in range(8))
chx,chy=T(660,570)
b+=f'<path d="M{chx},{chy} L{chx+150},{chy-14}" stroke="#2c2721" stroke-width="7" fill="none" stroke-dasharray="4 3"/>'
twx,twy=T(480,300)
b+=f'<path d="M{twx},{twy} C{twx+30},{twy+50} {twx+90},{twy+90} {twx+130},{twy+150}" stroke="#cbb" stroke-width="1.8" fill="none" opacity="0.8"/>'
# notes + plaque
b+=note(*T(130,160),"drill 4mm  x2  -&gt;",9,-6)
b+=note(*T(470,420),"|||| |||",9,7)
b+=note(*T(230,540),"v2?",9,-4)
b+=plaque(*T(600,568),w=155)

labelsmap={1:"lungs - primary mass lower-right, embedded",2:"heart in half-built RIBCAGE (ribs don't pierce)",3:"ratchet - heartbeat ticks the machine",
 4:"dominant eye",5:"REV 4 eye",6:"crossed-out eye",7:"trapped eye in gears",8:"hidden eye in dark inlet",9:"throat exiled to far corner; artery CUT",
 10:"arteries - bright, pulsing, long horizontal runs",13:"veins return low + capillary fans",11:"plaque",
 12:"dense gear field, 3 depths, mostly passive",14:"little mechanisms: escapement, cam-tapper, worm, chain, twitch cable",
 15:"flesh patches + JAMMED gears: flesh-choked, bloodied, stripped"}
order=[1,2,3,4,5,6,7,8,9,10,13,11,12,14,15]
marks=[(lx1-30,ly1-20,*T(800,490)),(hx,hy,*T(80,80)),(rx_,ry_,*T(330,345)),(ex1,ey1,*T(420,100)),(ex2,ey2,*T(845,370)),
 (ex3,ey3,*T(60,430)),(trx+6,try_-4,*T(555,215)),(hex,hey,*T(480,370)),(txx,tyy,*T(895,200)),(rx_+180,ry_+50,*T(430,210)),
 (lx1-40,ly1+80,*T(700,585)),(680,582,*T(560,590)),(esx,esy,*T(285,265)),(cmx,cmy,*T(700,540)),(260,390,*T(215,430))]
items=[]
for (x,y,lxx,lyy),n in zip(marks,order):
    b+=label(n,x,y,lxx,lyy)
    items.append((n,labelsmap[n]))
leg,yend=legend(985,60,"D5. HUMAN ON DISPLAY - FINAL COMPOSITION",["914 x 610 landscape. The dependency chain reads left-to-right like a","production line: heart ticks machine, machine breathes lungs. Pipe highway: paired","mains carry blood. Throat silenced twice: valve CLOSED on its artery, trachea TORN.","Eyes follow you walking past. Some eyes blink behind slow wide-toothed gears."],items)
body=b+leg
open("D5_final.svg","w").write(svg(1350,680,body))
print("ok")
