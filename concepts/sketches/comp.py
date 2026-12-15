"""Composition studies D1/D2 for HUMAN ON DISPLAY. mm units. Layout diagrams, not depictions."""
import math, random

BG="#100e0c"; BOARD="#241f1a"; METAL="#8a8379"; METAL2="#6f6a61"; METAL_D="#4d4740"; RUST="#7a3e1d"
FLESH="#b5675f"; FLESH_D="#7d3a37"; FAT="#d9c19a"; BLOOD="#3b0f0c"; TUBE="#c0392b"; INK="#e8e2d6"; NOTE="#9fd3ff"

def gear(cx,cy,r,teeth,fill=METAL,rot=0.0,spokes=5,rust=0.7):
    pts=[]; d=r*0.12
    for i in range(teeth*4):
        a=rot+i*math.pi*2/(teeth*4)
        rr=r+d if i%4 in (1,2) else r-d
        pts.append(f"{cx+rr*math.cos(a):.1f},{cy+rr*math.sin(a):.1f}")
    s=f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="#16130f" stroke-width="1"/>'
    s+=f'<circle cx="{cx}" cy="{cy}" r="{r*0.55:.1f}" fill="none" stroke="{METAL_D}" stroke-width="{max(2,r*0.09):.1f}"/>'
    for k in range(spokes):
        a=rot+k*2*math.pi/spokes
        s+=f'<circle cx="{cx+r*0.33*math.cos(a):.1f}" cy="{cy+r*0.33*math.sin(a):.1f}" r="{max(2,r*0.09):.1f}" fill="{BOARD}"/>'
    s+=f'<circle cx="{cx}" cy="{cy}" r="{max(2.5,r*0.13):.1f}" fill="#16130f"/>'
    if rust>0:
        s+=f'<path d="M{cx-r*0.7:.1f},{cy+r*0.15:.1f} q{r*0.3:.1f},{r*0.35:.1f} {r*0.55:.1f},{r*0.45:.1f}" stroke="{RUST}" stroke-width="{max(1.5,r*0.09):.1f}" fill="none" opacity="{rust}"/>'
    return s

def heart(cx,cy,s,rot=0):
    """Roughly anatomical half-relief heart: apex lower-left, vessels on top."""
    g=f'<g transform="rotate({rot} {cx} {cy})">'
    body=(f"M{cx-5*s},{cy+62*s} C{cx-52*s},{cy+38*s} {cx-62*s},{cy-8*s} {cx-48*s},{cy-30*s} "
          f"C{cx-38*s},{cy-48*s} {cx-18*s},{cy-52*s} {cx-4*s},{cy-42*s} "
          f"C{cx+14*s},{cy-56*s} {cx+44*s},{cy-52*s} {cx+50*s},{cy-28*s} "
          f"C{cx+58*s},{cy+2*s} {cx+40*s},{cy+38*s} {cx-5*s},{cy+62*s} Z")
    g+=f'<path d="{body}" fill="url(#hgrad)" stroke="{BLOOD}" stroke-width="2"/>'
    # coronary vessels (fatty yellow-red branching)
    random.seed(7)
    for (x1,y1,x2,y2,w) in ((-30,-28,-18,20,3.5),(4,-38,10,10,4),(30,-30,20,18,3),(-18,20,-6,48,2.5),(10,10,-2,50,2.5)):
        g+=f'<path d="M{cx+x1*s},{cy+y1*s} C{cx+(x1+x2)/2*s+6*s},{cy+(y1+y2)/2*s} {cx+(x1+x2)/2*s-6*s},{cy+(y1+y2)/2*s+8*s} {cx+x2*s},{cy+y2*s}" stroke="{FAT}" stroke-width="{w*s}" fill="none" opacity="0.75"/>'
    # great vessels on top
    for (dx,h,w) in ((-14,34,10),(2,42,12),(18,30,9)):
        g+=f'<rect x="{cx+dx*s-w*s/2:.1f}" y="{cy-46*s-h*s:.1f}" width="{w*s}" height="{h*s}" rx="{4*s}" fill="{FLESH_D}" stroke="{BLOOD}" stroke-width="1.2"/>'
    g+=f'<path d="M{cx-14*s},{cy-78*s} q{16*s},{-14*s} {32*s},{-2*s}" stroke="{FLESH_D}" stroke-width="{8*s}" fill="none"/>'
    # marker plan lines
    g+=f'<path d="M{cx-34*s},{cy-6*s} L{cx+38*s},{cy+4*s}" stroke="{NOTE}" stroke-width="1.2" stroke-dasharray="4 3"/>'
    g+=f'<rect x="{cx+6*s}" y="{cy+8*s}" width="{26*s}" height="{20*s}" fill="none" stroke="{NOTE}" stroke-width="1" stroke-dasharray="3 3" transform="rotate(8 {cx+19*s} {cy+18*s})"/>'
    # V1 bracket bolted at 2 corners
    bx,by,bw,bh=cx-46*s,cy-26*s,52*s,40*s
    g+=f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{METAL}" opacity="0.93" stroke="{RUST}" stroke-width="2"/>'
    for (x,y,bolted) in ((bx+5*s,by+5*s,True),(bx+bw-5*s,by+5*s,True),(bx+5*s,by+bh-5*s,False),(bx+bw-5*s,by+bh-5*s,False)):
        if bolted:
            g+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.5*s:.1f}" fill="#1c1c1c" stroke="{RUST}" stroke-width="0.8"/><circle cx="{x+2*s:.1f}" cy="{y+6*s:.1f}" r="{2.2*s:.1f}" fill="{BLOOD}" opacity="0.9"/>'
        else:
            g+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2.6*s:.1f}" fill="none" stroke="#0e0e0e" stroke-width="1.4"/>'
    g+=f'<text x="{bx+bw/2:.1f}" y="{by+bh/2+4*s:.1f}" font-family="Comic Sans MS,cursive" font-size="{10*s:.1f}" fill="#141414" text-anchor="middle" transform="rotate(-4 {bx+bw/2:.1f} {by+bh/2:.1f})">V1</text>'
    # hanging half-installed bracket + spare bolt
    g+=f'<g transform="rotate(32 {cx+34*s:.1f} {cy-38*s:.1f})"><rect x="{cx+28*s:.1f}" y="{cy-42*s:.1f}" width="{12*s:.1f}" height="{40*s:.1f}" fill="{METAL2}" stroke="{RUST}" stroke-width="1.5"/><circle cx="{cx+34*s:.1f}" cy="{cy-36*s:.1f}" r="{2.6*s:.1f}" fill="#1c1c1c"/></g>'
    g+=f'<circle cx="{cx+52*s:.1f}" cy="{cy+18*s:.1f}" r="{2.4*s:.1f}" fill="{METAL}" stroke="#1c1c1c"/>'
    return g+'</g>'

def lung(cx,cy,s,flip=False,rot=0):
    k=-1 if flip else 1
    g=f'<g transform="rotate({rot} {cx} {cy})">'
    p=(f"M{cx},{cy-58*s} C{cx+k*48*s},{cy-66*s} {cx+k*70*s},{cy-6*s} {cx+k*62*s},{cy+48*s} "
       f"C{cx+k*54*s},{cy+84*s} {cx+k*12*s},{cy+80*s} {cx+2*s},{cy+64*s} "
       f"C{cx-k*6*s},{cy+34*s} {cx-k*9*s},{cy-16*s} {cx},{cy-58*s} Z")
    g+=f'<path d="{p}" fill="url(#lgrad)" stroke="{FLESH_D}" stroke-width="2"/>'
    for i,(ox,oy,ex,ey) in enumerate([(4,-20,44,-6),(6,4,50,28),(4,24,42,48),(6,-38,34,-26)]):
        g+=f'<path d="M{cx+k*ox*s},{cy+oy*s} C{cx+k*(ox+14)*s},{cy+(oy+6)*s} {cx+k*(ex-10)*s},{cy+(ey-8)*s} {cx+k*ex*s},{cy+ey*s}" stroke="{FLESH_D}" stroke-width="{1.6-i*0.25}" fill="none" opacity="0.8"/>'
    g+=f'<path d="M{cx},{cy-56*s} l{-k*5*s},{-24*s}" stroke="{FAT}" stroke-width="{8*s}" stroke-linecap="round"/>'
    g+='</g>'
    return g

def bronchus(x1,y1,x2,y2,w=7):
    return f'<path d="M{x1},{y1} C{x1},{y1+40} {x2},{y2-50} {x2},{y2}" stroke="{FAT}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'

def membrane(x1,y1,x2,y2,x3,y3,seed=1,alpha=0.9):
    """Organic web stretched across a triangular zone with holes."""
    random.seed(seed)
    pts=[(x1,y1),(x2,y2),(x3,y3)]
    cx=sum(p[0] for p in pts)/3; cy=sum(p[1] for p in pts)/3
    out=f'<path d="M{x1},{y1} '
    for (px,py),(nx,ny) in zip(pts,pts[1:]+pts[:1]):
        mx,my=(px+nx)/2+random.uniform(-14,14),(py+ny)/2+random.uniform(-14,14)
        out+=f'Q{mx:.0f},{my:.0f} {nx},{ny} '
    out+=f'Z" fill="{FLESH_D}" opacity="{alpha*0.55}"/>'
    for i in range(7):
        t=random.uniform(0.15,0.85); u=random.uniform(0,1-t)
        px=x1+(x2-x1)*t+(x3-x1)*u; py=y1+(y2-y1)*t+(y3-y1)*u
        qx=cx+(px-cx)*0.3; qy=cy+(py-cy)*0.3
        out+=f'<path d="M{px:.0f},{py:.0f} L{qx:.0f},{qy:.0f}" stroke="{FLESH}" stroke-width="{random.uniform(1,2.4):.1f}" opacity="0.7"/>'
    for i in range(3):
        hx=cx+random.uniform(-1,1)*abs(x2-x1)*0.2; hy=cy+random.uniform(-1,1)*abs(y3-y1)*0.2+random.uniform(-8,8)
        out+=f'<ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="{random.uniform(3,8):.0f}" ry="{random.uniform(2,5):.0f}" fill="#0c0a08" opacity="0.85"/>'
    return out

def veinpath(x1,y1,x2,y2,w=2.2,seed=2,col="#8c2f2a"):
    random.seed(seed)
    mx=(x1+x2)/2+random.uniform(-30,30); my=(y1+y2)/2+random.uniform(-30,30)
    return f'<path d="M{x1},{y1} Q{mx:.0f},{my:.0f} {x2},{y2}" stroke="{col}" stroke-width="{w}" fill="none" opacity="0.75"/>'

def tube(d,w=5,bright=False):
    s=f'<path d="{d}" stroke="#4a1d1d" stroke-width="{w+2.5}" fill="none" opacity="0.75"/><path d="{d}" stroke="{TUBE}" stroke-width="{w}" fill="none" opacity="0.5"/>'
    if bright: s+=f'<path d="{d}" stroke="#ff6655" stroke-width="{w-1.5}" fill="none" stroke-dasharray="5 34"/>'
    return s

def eye(cx,cy,r,kind="new",look=(0,0)):
    out=f'<circle cx="{cx}" cy="{cy}" r="{r*1.3:.1f}" fill="#4a2623"/>' if kind!="trapped" else ""
    lx,ly=look
    if kind=="crossed":
        lx,ly=lx+3,ly-1
    sclera={"new":"#e9e4d8","old":"#c9c2b0","crossed":"#d8d0be","trapped":"#e0dacb","hidden":"#ddd6c6"}.get(kind,"#e9e4d8")
    out+=f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r*0.82:.1f}" fill="{sclera}" stroke="#1a1512" stroke-width="1.2"/>'
    random.seed(int(cx+cy))
    for a in (0.4,2.4,3.9):
        x0=cx+r*math.cos(a)*0.9; y0=cy+r*math.sin(a)*0.75
        out+=f'<path d="M{x0:.1f},{y0:.1f} q{-r*0.25*math.cos(a):.1f},{r*0.12:.1f} {-r*0.42*math.cos(a):.1f},{-r*0.28*math.sin(a):.1f}" stroke="#a33" stroke-width="0.7" fill="none" opacity="0.8"/>'
    ix,iy=cx+lx,cy+ly
    out+=f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{r*0.44:.1f}" fill="#46685a"/><circle cx="{ix:.1f}" cy="{iy:.1f}" r="{r*0.44:.1f}" fill="none" stroke="#2c4238" stroke-width="1"/>'
    out+=f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{r*0.19:.1f}" fill="#050505"/>'
    out+=f'<circle cx="{ix+r*0.1:.1f}" cy="{iy-r*0.12:.1f}" r="{r*0.05:.1f}" fill="#fff" opacity="0.9"/>'
    if kind=="old":
        out+=f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{r*0.44:.1f}" fill="#e8e0cc" opacity="0.4"/>'
    if kind=="new":
        out+=f'<path d="M{cx-r:.1f},{cy-r*0.3:.1f} Q{cx},{cy-r*1.15:.1f} {cx+r:.1f},{cy-r*0.3:.1f}" stroke="{FLESH}" stroke-width="{r*0.4:.1f}" fill="none" stroke-linecap="round"/>'
        out+=f'<path d="M{cx-r:.1f},{cy+r*0.35:.1f} Q{cx},{cy+r*0.95:.1f} {cx+r:.1f},{cy+r*0.35:.1f}" stroke="{FLESH_D}" stroke-width="{r*0.22:.1f}" fill="none"/>'
    if kind=="crossed":
        for (sx1,sy1,sx2,sy2) in ((-0.8,-0.66,0.8,0.66),(-0.8,0.66,0.8,-0.66)):
            out+=f'<line x1="{cx+sx1*r:.1f}" y1="{cy+sy1*r:.1f}" x2="{cx+sx2*r:.1f}" y2="{cy+sy2*r:.1f}" stroke="{BLOOD}" stroke-width="2.6"/>'
            for t in (-0.55,-0.28,0.28,0.55):
                px=cx+t*r*(sx2-sx1)*0.5+ (sx1)*r*0; py=cy+t*r*(sy2-sy1)*0.5
                mx2,my2=cx+(sx1+sx2)/2*r,cy+(sy1+sy2)/2*r
                px=mx2+t*r*(sx2-sx1)*0.62; py=my2+t*r*(sy2-sy1)*0.62
                nx,ny=-(sy2-sy1),(sx2-sx1); n=math.hypot(nx,ny); nx,ny=nx/n*r*0.16,ny/n*r*0.16
                out+=f'<line x1="{px-nx:.1f}" y1="{py-ny:.1f}" x2="{px+nx:.1f}" y2="{py+ny:.1f}" stroke="#8f8a80" stroke-width="1.7"/><circle cx="{px+nx:.1f}" cy="{py+ny+1:.1f}" r="1.3" fill="{RUST}"/><circle cx="{px-nx:.1f}" cy="{py-ny+2:.1f}" r="1" fill="{BLOOD}"/>'
    return out

def throat(x,y,s,rot=0):
    g=f'<g transform="rotate({rot} {x} {y})">'
    g+=f'<path d="M{x-13*s},{y} C{x-17*s},{y+46*s} {x-9*s},{y+92*s} {x-13*s},{y+130*s} L{x+13*s},{y+130*s} C{x+9*s},{y+92*s} {x+17*s},{y+46*s} {x+13*s},{y} Z" fill="{FLESH}" stroke="{FLESH_D}" stroke-width="1.5"/>'
    for i in range(8):
        yy=y+10*s+i*14*s
        g+=f'<path d="M{x-12*s:.1f},{yy:.1f} q{12*s:.1f},{5*s:.1f} {24*s:.1f},0" stroke="{FAT}" stroke-width="1.8" fill="none" opacity="0.85"/>'
    g+=f'<ellipse cx="{x}" cy="{y}" rx="{22*s:.1f}" ry="{11*s:.1f}" fill="{FLESH_D}" stroke="{BLOOD}" stroke-width="1.5"/>'
    g+=f'<rect x="{x-25*s:.1f}" y="{y-5*s:.1f}" width="{50*s:.1f}" height="{10*s:.1f}" fill="{METAL}" stroke="{RUST}" stroke-width="1.5"/>'
    for i in range(4):
        g+=f'<circle cx="{x-17*s+i*11.5*s:.1f}" cy="{y}" r="{1.7*s:.1f}" fill="#161616"/>'
    g+='</g>'
    return g

def bellows(x,y,w,h):
    out=""
    for i in range(6):
        yy=y+i*h/6
        inset=5 if i%2 else 0
        out+=f'<polygon points="{x+inset},{yy:.0f} {x+w-inset},{yy:.0f} {x+w-(5-inset)},{yy+h/6:.0f} {x+(5-inset)},{yy+h/6:.0f}" fill="#39271f" stroke="#16130f" stroke-width="0.8"/>'
    out+=f'<rect x="{x-4}" y="{y-6}" width="{w+8}" height="7" fill="{METAL}" stroke="#16130f"/><rect x="{x-4}" y="{y+h-1}" width="{w+8}" height="7" fill="{METAL}" stroke="#16130f"/>'
    return out

def crankrod(gx,gy,r,ang,tx,ty):
    px,py=gx+r*0.62*math.cos(ang),gy+r*0.62*math.sin(ang)
    return (f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{tx}" y2="{ty}" stroke="{METAL}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{METAL_D}" stroke="#111"/><circle cx="{tx}" cy="{ty}" r="3.5" fill="{METAL_D}" stroke="#111"/>')

def ratchet(cx,cy,r):
    pts=[]
    for i in range(15):
        a=i*2*math.pi/15
        pts+=[f"{cx+r*math.cos(a):.1f},{cy+r*math.sin(a):.1f}",f"{cx+r*0.76*math.cos(a+0.06):.1f},{cy+r*0.76*math.sin(a+0.06):.1f}",f"{cx+r*0.76*math.cos(a+0.42):.1f},{cy+r*0.76*math.sin(a+0.42):.1f}"]
    return (f'<polygon points="{" ".join(pts)}" fill="{METAL2}" stroke="#111"/><circle cx="{cx}" cy="{cy}" r="{r*0.2:.1f}" fill="#111"/>'
            f'<line x1="{cx-r*1.5:.1f}" y1="{cy-r*1.3:.1f}" x2="{cx-r*0.55:.1f}" y2="{cy-r*0.7:.1f}" stroke="{METAL_D}" stroke-width="4" stroke-linecap="round"/>')

def plate(x,y,w,h,holes,rot=0,fill="#1c1815"):
    cx,cy=x+w/2,y+h/2
    s=f'<g transform="rotate({rot} {cx} {cy})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#0b0908" stroke-width="1.5"/>'
    for (hx,hy,hr) in holes:
        s+=f'<circle cx="{x+hx}" cy="{y+hy}" r="{hr}" fill="#080605"/>'
    for bx,by in ((6,6),(w-6,6),(6,h-6),(w-6,h-6)):
        s+=f'<circle cx="{x+bx}" cy="{y+by}" r="2.2" fill="{METAL_D}"/>'
    return s+'</g>'

def plaque(x,y,w=150):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="26" fill="#bdbab2" stroke="#666" rx="2"/>'
            f'<text x="{x+w/2}" y="{y+18}" font-family="Times New Roman,serif" font-size="14" letter-spacing="3" fill="#222" text-anchor="middle">STOP TALKING</text>'
            +"".join(f'<circle cx="{xx}" cy="{y+13}" r="2" fill="#555"/>' for xx in (x+6,x+w-6)))

def note(x,y,txt,size=9,rot=0):
    return f'<text x="{x}" y="{y}" font-family="Comic Sans MS,cursive" font-size="{size}" fill="#151310" opacity="0.9" transform="rotate({rot} {x} {y})">{txt}</text>'

def cavity(cx,cy,rx,ry):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#cav)"/>'

def label(n,x,y,tx,ty,col=INK):
    return (f'<line x1="{x}" y1="{y}" x2="{tx}" y2="{ty}" stroke="{col}" stroke-width="0.7" opacity="0.65"/>'
            f'<circle cx="{tx}" cy="{ty}" r="9" fill="{BG}" stroke="{col}" stroke-width="0.9"/><text x="{tx}" y="{ty+3.5}" font-family="Helvetica,Arial" font-size="10" fill="{col}" text-anchor="middle">{n}</text>')


def deep(cx,cy,r,teeth=14,rot=0.0,op=0.16):
    return gear(cx,cy,r,teeth,fill="#3a352f",rot=rot).replace('fill="#3a352f"',f'fill="#3a352f" opacity="{op}"').replace('stroke="#16130f"','stroke="none"')

def deepplate(x,y,w,h,rot=0,op=0.2):
    cx,cy=x+w/2,y+h/2
    return f'<g opacity="{op}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#221d18" transform="rotate({rot} {cx} {cy})"/></g>'

def fleshstrands(x1,y1,x2,y2,n=5,seed=40):
    random.seed(seed)
    out=""
    for i in range(n):
        t=i/max(1,n-1)
        sx=x1+(x2-x1)*t+random.uniform(-8,8); sy=y1+random.uniform(-6,6)
        ex=x1+(x2-x1)*t+random.uniform(-8,8); ey=y2+random.uniform(-6,6)
        mx=(sx+ex)/2+random.uniform(-20,20)
        out+=f'<path d="M{sx:.0f},{sy:.0f} Q{mx:.0f},{(sy+ey)/2:.0f} {ex:.0f},{ey:.0f}" stroke="{FLESH_D}" stroke-width="{random.uniform(1.5,3.5):.1f}" fill="none" opacity="0.8"/>'
    return out

DEFS=(f'<defs><radialGradient id="cav"><stop offset="0" stop-color="#000" stop-opacity="0.96"/><stop offset="0.72" stop-color="#000" stop-opacity="0.62"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
      f'<radialGradient id="hgrad"><stop offset="0" stop-color="#a34a41"/><stop offset="0.6" stop-color="#7d3a37"/><stop offset="1" stop-color="#5c2a28"/></radialGradient>'
      f'<radialGradient id="lgrad"><stop offset="0" stop-color="#c47a70"/><stop offset="0.65" stop-color="#a85c53"/><stop offset="1" stop-color="#7d3a37"/></radialGradient>'
      f'<pattern id="wood" width="46" height="914" patternUnits="userSpaceOnUse"><rect width="46" height="914" fill="{BOARD}"/>'
      f'<path d="M6,0 C11,220 2,430 9,914 M24,0 C19,320 29,520 21,914 M38,0 C42,260 34,600 40,914" stroke="#1c1712" stroke-width="2.4" fill="none"/></pattern></defs>')

def svg(w,h,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{BG}"/>{DEFS}{body}</svg>'

def legend(x,y,title,sub,items):
    s=f'<text x="{x}" y="{y}" font-family="Helvetica,Arial" font-size="19" fill="{INK}" font-weight="bold">{title}</text>'
    for i,ln in enumerate(sub):
        s+=f'<text x="{x}" y="{y+20+i*15}" font-family="Helvetica,Arial" font-size="11" fill="{INK}" opacity="0.75">{ln}</text>'
    yy0=y+20+len(sub)*15+18
    for i,(n,t) in enumerate(items):
        yy=yy0+i*19.5
        s+=f'<circle cx="{x+8}" cy="{yy-4}" r="8" fill="{BG}" stroke="{INK}" stroke-width="0.8"/><text x="{x+8}" y="{yy-0.5}" font-family="Helvetica,Arial" font-size="9" fill="{INK}" text-anchor="middle">{n}</text>'
        s+=f'<text x="{x+23}" y="{yy}" font-family="Helvetica,Arial" font-size="11" fill="{INK}">{t}</text>'
    return s,yy0+len(items)*19.5

def board(x0,y0):
    return f'<rect x="{x0}" y="{y0}" width="610" height="914" fill="url(#wood)" stroke="#0a0806" stroke-width="3"/>'

# ============ D1: THE FLOW (diagonal) ============
ox,oy=30,30
T=lambda x,y:(ox+x,oy+y)
b=board(ox,oy)
# cavities: sparse zone upper right, dark pockets
b+=cavity(*T(500,130),120,90)+cavity(*T(120,380),90,110)+cavity(*T(320,760),80,70)
# tubes from heart (heart upper-left) — one to gears, one CUT toward throat, one down-left edge
hx,hy=T(175,240)
b+=tube(f"M{hx+30},{hy+50} C{hx+90},{hy+110} {hx+150},{hy+150} {hx+205},{hy+200}",bright=True)
tx,ty=T(520,150)  # throat
b+=tube(f"M{hx+40},{hy-30} C{hx+150},{hy-90} {tx-120},{ty-60} {tx-60},{ty-10}",4)
# severed end near throat: capped
sx,sy=T(455,140)
b+=f'<line x1="{sx}" y1="{sy}" x2="{sx+14}" y2="{sy+4}" stroke="{METAL_D}" stroke-width="7" stroke-linecap="round"/><circle cx="{sx+15}" cy="{sy+4}" r="4" fill="{METAL}"/>'
ex,ey=T(70,700)
b+=tube(f"M{hx-30},{hy+30} C{hx-120},{hy+80} {ex+30},{ey-260} {ex},{ey-40}",3.5)
# plates (machinery layers)
px,py=T(255,330); b+=plate(px,py,150,120,[(40,40,22),(105,70,26)],rot=-6)
px2,py2=T(360,480); b+=plate(px2,py2,140,130,[(50,55,24),(100,30,18)],rot=4)
# gear train diagonal: ratchet by heart -> cascade to bellows
rx_,ry_=T(240,300)
b+=ratchet(rx_,ry_,24)
gx1,gy1=T(310,390); b+=gear(gx1,gy1,52,18,rot=0.2)
gx2,gy2=T(390,470); b+=gear(gx2,gy2,38,14,fill=METAL2,rot=0.5)
gx3,gy3=T(330,540); b+=gear(gx3,gy3,30,11,rot=0.1)
gx4,gy4=T(430,590); b+=gear(gx4,gy4,62,22,rot=0.35)
gx5,gy5=T(510,545); b+=gear(gx5,gy5,26,10,fill=METAL2)
gx6,gy6=T(150,430); b+=gear(gx6,gy6,44,16,fill="#5e5952",rot=0.7)
# traped eye inside gx2 cluster + hidden eye dotted in left cavity
b+=eye(gx2+14,gy2-8,13,"trapped",look=(2,1))
hex,hey=T(120,380)
b+=f'<circle cx="{hex+30}" cy="{hey-30}" r="11" fill="none" stroke="{NOTE}" stroke-width="1" stroke-dasharray="2 2"/>'
# bellows right side + cranks
bx,by=T(470,660)
b+=bellows(bx,by,52,86)
b+=crankrod(gx4,gy4,62,1.2,bx+26,by-7)
# lungs asymmetric: big lower-right sunk among gears, smaller sideways lower-center
lx1,ly1=T(500,800); b+=lung(lx1,ly1,1.5,flip=True,rot=8)
lx2,ly2=T(310,790); b+=lung(lx2,ly2,1.15,rot=-95)
# bronchi from bellows bottom
b+=bronchus(bx+26,by+86,lx1-40,ly1-70,7)
b+=bronchus(bx+18,by+86,lx2+30,ly2-30,5.5)
# heart
b+=heart(*T(175,240),1.25,rot=-8)
# flesh membranes connecting
b+=membrane(gx1,gy1,lx2+20,ly2-60,gx3,gy3+30,seed=3)
b+=membrane(hx+40,hy+60,gx1-30,gy1-20,rx_,ry_+40,seed=5,alpha=0.75)
b+=membrane(bx,by+40,lx1-60,ly1-40,gx4+30,gy4+40,seed=8,alpha=0.8)
# veins
b+=veinpath(hx,hy+80,gx1-20,gy1+30,seed=11)
b+=veinpath(gx4-30,gy4+20,lx1-30,ly1-30,seed=12)
b+=veinpath(lx2,ly2-60,gx3,gy3,seed=13,col="#5c2231")
# throat upper-right, isolated; dead tube end nearby
b+=throat(*T(520,150),1.0,rot=6)
# eyes: dominant upper-center; rev4 right-mid; crossed left-low
ex1,ey1=T(330,120); b+=eye(ex1,ey1,27,"new",look=(3,2))
ex2,ey2=T(548,430); b+=eye(ex2,ey2,17,"old",look=(-2,1)); b+=note(*T(522,462),"REV 4")
ex3,ey3=T(95,600); b+=eye(ex3,ey3,21,"crossed",look=(1,-1))
# small gears filler near clusters
b+=gear(*T(250,640),20,9,fill=METAL2,rot=0.9)
b+=gear(*T(430,700),16,8,fill="#5e5952")

# deep-layer texture in sparse zones
b+=deep(*T(480,420),70,20,rot=0.3)+deep(*T(560,330),36,12,op=0.12)+deep(*T(150,180),46,15,op=0.13)+deepplate(*T(440,300),150,120,rot=-5)
b+=deep(*T(90,760),54,16,op=0.14)+deepplate(*T(60,640),110,150,rot=3,op=0.16)
# throat anchored: flesh strands to the frame edge and into the dark
txa,tya=T(520,150)
b+=fleshstrands(txa+20,tya-40,txa+60,tya+140,n=4,seed=41)
# stronger flesh web over gear/lung junction
b+=membrane(gx4-20,gy4-30,bx+26,by+10,lx1-30,ly1-60,seed=42,alpha=1.0)
# marker notes
b+=note(*T(210,180),"drill 4mm  x2  -&gt;",9,-6)
b+=note(*T(365,425),"|||| |||",9,8)
# plaque bottom-center-right
b+=plaque(*T(390,862))
# labels
D1L=[("1","lungs - primary mass, asymmetric, out of phase"),("2","heart - upper-left, V1 bracket, marker plan"),
 ("3","ratchet - ticked by heartbeat, drives gear train"),("4","dominant eye (lids)"),("5","REV 4 eye, cloudy, laggy"),
 ("6","crossed-out eye, stapled X"),("7","trapped eye inside gear cluster"),("8","hidden eye - peeks out only when alone"),
 ("9","throat, plated - isolated; its tube is CUT and capped"),("10","light-pulse tubes radiate from heart"),
 ("11","plaque"),("12","machinery layers - plates w/ cutouts, flesh webs over")]
marks=[(lx1-20,ly1-30,*T(560,880)),(hx,hy,*T(60,110)),(rx_,ry_,*T(215,345)),(ex1,ey1,*T(390,95)),(ex2,ey2,*T(575,470)),
 (ex3,ey3,*T(50,560)),(gx2+14,gy2-8,*T(455,440)),(hex+30,hey-30,*T(150,320)),(tx,ty,*T(565,210)),(hx+120,hy+80,*T(255,190)),
 (465,875,*T(330,878)),(px+70,py+60,*T(300,300))]
for i,(x,y,lxx,lyy) in enumerate(marks): b+=label(i+1,x,y,lxx,lyy)
leg,yend=legend(680,60,"D1. THE FLOW",["Diagonal dependency path made visible: heart (upper-left) ticks the ratchet,","the gear train cascades down-right into the bellows and lungs.","Dense band on the diagonal; sparse darkness top-right and mid-left."],D1L)
body=b+leg
body+=f'<text x="680" y="{yend+30}" font-family="Helvetica,Arial" font-size="11" fill="{INK}" opacity="0.8"><tspan x="680" dy="0">Visual flow: enters at dominant eye -&gt; heart -&gt; gears -&gt; lungs.</tspan><tspan x="680" dy="17">The machine reads as a PROCESS. The story chain is physically visible.</tspan><tspan x="680" dy="17">Empty regions are not empty: hidden eye, severed tube, the throat alone.</tspan></text>'
open("D1_flow.svg","w").write(svg(1000,985,body))

# ============ D2: THE KNOTS (two clusters + dark middle) ============
b=board(ox,oy)
# big dark middle diagonal: cavities
b+=cavity(*T(160,300),100,120)+cavity(*T(340,470),130,110)+cavity(*T(180,560),90,80)+cavity(*T(480,330),80,80)
# CLUSTER A: heart knot upper-right
hx,hy=T(450,180)
# dense gears around/behind heart
for (dx,dy,r,t,f,rot) in [(-70,-60,40,14,METAL,0.3),(-95,10,28,11,METAL2,0.6),(-40,70,34,12,"#5e5952",0.1),(60,-70,30,11,METAL2,0.45),(75,20,44,16,METAL,0.15),(20,95,24,9,METAL2,0.8)]:
    b+=gear(hx+dx,hy+dy,r,t,fill=f,rot=rot)
rx_,ry_=T(375,245); b+=ratchet(rx_,ry_,22)
b+=heart(hx,hy,1.3,rot=10)
# flesh growing over cluster gears
b+=membrane(hx-70,hy-40,hx+30,hy+80,hx-90,hy+40,seed=21,alpha=0.8)
# CLUSTER B: lung/bellows knot lower-left
lx1,ly1=T(190,760)
for (dx,dy,r,t,f,rot) in [(-80,-90,48,17,METAL,0.2),(-30,-130,26,10,METAL2,0.5),(60,-100,34,13,"#5e5952",0.35),(110,-40,22,9,METAL2,0.7)]:
    b+=gear(lx1+dx,ly1+dy,r,t,fill=f,rot=rot)
bx,by=T(120,560)
b+=bellows(bx,by,48,80)
b+=crankrod(lx1-80,ly1-90,48,2.4,bx+24,by-6)
b+=lung(lx1,ly1,1.55,flip=True,rot=-6)
lx2,ly2=T(330,830); b+=lung(lx2,ly2,1.05,rot=75)
b+=bronchus(bx+24,by+80,lx1-35,ly1-70,7)
b+=bronchus(bx+16,by+80,lx2-10,ly2-50,5)
b+=membrane(lx1-80,ly1-90,bx+24,by+30,lx1-10,ly1-40,seed=22,alpha=0.85)
# long connecting tubes across the dark middle
b+=tube(f"M{hx-40},{hy+70} C{hx-160},{hy+180} {bx+60},{by-140} {bx+24},{by-10}",bright=True)
b+=tube(f"M{hx+20},{hy+90} C{hx+40},{hy+300} {lx2+60},{ly2-160} {lx2+20},{ly2-60}",4,bright=True)
# throat isolated center-right in the dark zone, tube cut
txx,tyy=T(540,470)
b+=throat(txx,tyy,0.95,rot=-10)
sx,sy=T(500,430)
b+=tube(f"M{hx+60},{hy+40} C{hx+110},{hy+140} {sx+10},{sy-60} {sx},{sy}",3.5)
b+=f'<line x1="{sx}" y1="{sy}" x2="{sx-12}" y2="{sy+8}" stroke="{METAL_D}" stroke-width="7" stroke-linecap="round"/><circle cx="{sx-13}" cy="{sy+9}" r="4" fill="{METAL}"/>'
# eyes scattered in dark middle - the dark is where eyes live
ex1,ey1=T(210,330); b+=eye(ex1,ey1,28,"new",look=(4,2))
ex3,ey3=T(480,790); b+=eye(ex3,ey3,20,"crossed",look=(0,-2))
ex2x,ex2y=T(527,262); b+=eye(ex2x,ex2y,15,"old",look=(-2,2)); b+=note(ex2x-24,ex2y+30,"REV 4")
b+=eye(hx+75,hy+20,12,"trapped",look=(1,1))  # trapped inside cluster A gears
hex,hey=T(340,470)
b+=f'<circle cx="{hex}" cy="{hey}" r="11" fill="none" stroke="{NOTE}" stroke-width="1" stroke-dasharray="2 2"/>'
# veins across dark zone
b+=veinpath(hx-60,hy+90,ex1+30,ey1+40,seed=31)
b+=veinpath(ex1,ey1+50,bx+40,by+10,seed=32,col="#5c2231")
b+=veinpath(txx-20,tyy+100,ex3,ey3-40,seed=33)
# filler gears small, sparse in dark middle
b+=gear(*T(285,420),18,8,fill="#4e4a44",rot=0.4)
b+=gear(*T(120,470),14,7,fill="#4e4a44",rot=0.9)

# deep texture: the dark middle is layered depth, not void
for (ddx,ddy,rr,op) in [(200,430,64,0.15),(290,540,44,0.12),(120,380,36,0.12),(420,380,58,0.14),(480,600,40,0.12),(250,180,50,0.13),(350,650,60,0.13)]:
    b+=deep(*T(ddx,ddy),rr,14,op=op)
b+=deepplate(*T(150,350),130,170,rot=6,op=0.15)+deepplate(*T(380,520),150,130,rot=-4,op=0.15)
b+=veinpath(*T(210,400),*T(340,560),seed=51,col="#4a1f28")+veinpath(*T(300,300),*T(430,470),seed=52,col="#4a1f28")
b+=veinpath(*T(160,480),*T(260,600),seed=53,col="#4a1f28")+veinpath(*T(400,300),*T(300,420),seed=54,col="#4a1f28")
# throat anchored by strands into the dark and toward the cut tube
b+=fleshstrands(txx+15,tyy-30,txx-50,tyy+120,n=4,seed=55)
# notes
b+=note(*T(395,120),"drill 4mm  x2  -&gt;",9,-5)
b+=note(*T(90,520),"|||| |||| |||",9,6)
b+=plaque(*T(90,862))
D2L=[("1","lungs - lower-left knot with bellows + gears"),("2","heart - upper-right knot, half-embedded in gears"),
 ("3","ratchet"),("4","dominant eye alone in the dark middle"),("5","REV 4 eye at cluster edge"),("6","crossed-out eye low-right, near plaque"),
 ("7","trapped eye inside heart knot"),("8","hidden eye in the dark"),("9","throat exiled to empty edge; tube cut"),
 ("10","long tubes sag across the dark - the connections ARE the piece"),("11","plaque"),("12","flesh webs inside clusters only")]
marks=[(lx1-20,ly1-20,*T(240,880)),(hx,hy,*T(500,90)),(rx_,ry_,*T(340,290)),(ex1,ey1,*T(160,290)),(ex2x,ex2y,*T(570,300)),
 (ex3,ey3,*T(540,830)),(hx+75,hy+20,*T(575,190)),(hex,hey,*T(390,430)),(txx,tyy,*T(570,520)),(hx-100,hy+160,*T(300,330)),
 (165,875,*T(230,840)),(lx1-60,ly1-70,*T(60,660))]
for i,(x,y,lxx,lyy) in enumerate(marks): b+=label(i+1,x,y,lxx,lyy)
leg,yend=legend(680,60,"D2. THE KNOTS",["Two dense knots - heart machinery upper-right, lung machinery lower-left -","separated by a dark sparse middle where the eyes live.","The connecting tubes cross the darkness; distance itself becomes visible."],D2L)
body=b+leg
body+=f'<text x="680" y="{yend+30}" font-family="Helvetica,Arial" font-size="11" fill="{INK}" opacity="0.8"><tspan x="680" dy="0">Visual flow: enter at the dominant eye in the dark, then follow tubes</tspan><tspan x="680" dy="17">to the two knots. The body is TORN APART - organs exiled from each other.</tspan><tspan x="680" dy="17">More empty darkness = more hiding places, but less machinery overall.</tspan></text>'
open("D2_knots.svg","w").write(svg(1000,985,body))
print("ok")
