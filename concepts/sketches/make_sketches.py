"""Rough composition sketches for HUMAN ON DISPLAY. Units: mm. Not to scale-accurate; layout only."""
import math, random

BG = "#141210"; BOARD = "#2a241e"; METAL = "#8a8379"; METAL_D = "#4d4740"; RUST = "#7a3e1d"
FLESH = "#b5675f"; FLESH_D = "#7d3a37"; FAT = "#d9c19a"; BLOOD = "#3b0f0c"; TUBE = "#c0392b"
INK = "#e8e2d6"; NOTE = "#9fd3ff"

def gear(cx, cy, r, teeth, fill=METAL, rot=0, hub=True):
    pts = []
    d = r * 0.12
    for i in range(teeth * 4):
        a = rot + i * math.pi * 2 / (teeth * 4)
        rr = r + d if i % 4 in (1, 2) else r - d
        pts.append(f"{cx + rr*math.cos(a):.1f},{cy + rr*math.sin(a):.1f}")
    s = f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="#1b1916" stroke-width="1.2"/>'
    if hub:
        s += f'<circle cx="{cx}" cy="{cy}" r="{r*0.55:.1f}" fill="none" stroke="{METAL_D}" stroke-width="{r*0.08:.1f}"/>'
        s += f'<circle cx="{cx}" cy="{cy}" r="{max(3, r*0.12):.1f}" fill="#1b1916"/>'
        for k in range(5):
            a = rot + k * 2 * math.pi / 5
            s += f'<circle cx="{cx + r*0.33*math.cos(a):.1f}" cy="{cy + r*0.33*math.sin(a):.1f}" r="{r*0.09:.1f}" fill="{BOARD}"/>'
    s += f'<path d="M{cx-r*0.7:.1f},{cy+r*0.2:.1f} q{r*0.3:.1f},{r*0.4:.1f} {r*0.6:.1f},{r*0.5:.1f}" stroke="{RUST}" stroke-width="{r*0.1:.1f}" fill="none" opacity="0.7"/>'
    return s

def lung(cx, cy, s, flip=False):
    k = -1 if flip else 1
    p = (f"M{cx},{cy-60*s} C{cx+k*55*s},{cy-70*s} {cx+k*75*s},{cy+10*s} {cx+k*65*s},{cy+60*s} "
         f"C{cx+k*55*s},{cy+90*s} {cx+k*10*s},{cy+85*s} {cx},{cy+70*s} "
         f"C{cx-k*5*s},{cy+30*s} {cx-k*8*s},{cy-20*s} {cx},{cy-60*s} Z")
    out = f'<path d="{p}" fill="{FLESH}" stroke="{FLESH_D}" stroke-width="2"/>'
    out += f'<path d="M{cx+k*5*s},{cy+10*s} C{cx+k*30*s},{cy} {cx+k*45*s},{cy+30*s} {cx+k*55*s},{cy+50*s}" stroke="{FLESH_D}" stroke-width="1.5" fill="none"/>'
    out += f'<path d="M{cx+k*8*s},{cy-30*s} C{cx+k*25*s},{cy-35*s} {cx+k*40*s},{cy-20*s} {cx+k*50*s},{cy-5*s}" stroke="{FLESH_D}" stroke-width="1" fill="none"/>'
    out += f'<path d="M{cx},{cy-60*s} l{-k*4*s},{-25*s}" stroke="{FAT}" stroke-width="{7*s:.1f}" stroke-linecap="round"/>'
    return out

def heart(cx, cy, s):
    p = (f"M{cx},{cy+70*s} C{cx-60*s},{cy+30*s} {cx-70*s},{cy-30*s} {cx-35*s},{cy-50*s} "
         f"C{cx-15*s},{cy-62*s} {cx},{cy-45*s} {cx+5*s},{cy-35*s} "
         f"C{cx+20*s},{cy-60*s} {cx+60*s},{cy-55*s} {cx+60*s},{cy-15*s} "
         f"C{cx+60*s},{cy+25*s} {cx+30*s},{cy+50*s} {cx},{cy+70*s} Z")
    out = f'<path d="{p}" fill="{FLESH_D}" stroke="{BLOOD}" stroke-width="2"/>'
    out += f'<path d="M{cx-30*s},{cy-45*s} C{cx-25*s},{cy-10*s} {cx-5*s},{cy+20*s} {cx+5*s},{cy+60*s}" stroke="{FAT}" stroke-width="{4*s:.1f}" fill="none" opacity="0.8"/>'
    for (dx, h) in ((-20, 30), (0, 38), (18, 30)):
        out += f'<rect x="{cx+dx*s-5*s:.1f}" y="{cy-50*s-h*s:.1f}" width="{10*s:.1f}" height="{h*s:.1f}" fill="{FLESH_D}" stroke="{BLOOD}" rx="{4*s:.1f}"/>'
    # surgical marker plan lines
    out += f'<path d="M{cx-40*s},{cy-5*s} L{cx+45*s},{cy+5*s}" stroke="{NOTE}" stroke-width="1.2" stroke-dasharray="4 3"/>'
    out += f'<rect x="{cx+10*s:.1f}" y="{cy+10*s:.1f}" width="{30*s:.1f}" height="{22*s:.1f}" fill="none" stroke="{NOTE}" stroke-width="1" stroke-dasharray="3 3"/>'
    # bracket: bolted at 2 corners
    bx, by, bw, bh = cx - 55*s, cy - 30*s, 60*s, 45*s
    out += f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{METAL}" opacity="0.92" stroke="{RUST}" stroke-width="2"/>'
    for (x, y, bolted) in ((bx+5*s, by+5*s, True), (bx+bw-5*s, by+5*s, True), (bx+5*s, by+bh-5*s, False), (bx+bw-5*s, by+bh-5*s, False)):
        if bolted:
            out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4*s:.1f}" fill="#222" stroke="{RUST}"/><circle cx="{x:.1f}" cy="{y+5*s:.1f}" r="{2*s:.1f}" fill="{BLOOD}"/>'
        else:
            out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3*s:.1f}" fill="none" stroke="#111" stroke-width="1.5"/>'
    out += f'<text x="{bx+bw/2:.1f}" y="{by+bh/2+4*s:.1f}" font-family="Comic Sans MS, cursive" font-size="{11*s:.1f}" fill="#111" text-anchor="middle">V1</text>'
    # second bracket hanging by one bolt
    out += f'<g transform="rotate(28 {cx+40*s:.1f} {cy-40*s:.1f})"><rect x="{cx+35*s:.1f}" y="{cy-45*s:.1f}" width="{14*s:.1f}" height="{45*s:.1f}" fill="{METAL}" stroke="{RUST}" stroke-width="1.5"/><circle cx="{cx+42*s:.1f}" cy="{cy-40*s:.1f}" r="{3*s:.1f}" fill="#222"/></g>'
    return out

def eye(cx, cy, r, kind="new"):
    out = f'<circle cx="{cx}" cy="{cy}" r="{r*1.25:.1f}" fill="{FLESH_D}"/>'
    sclera = "#e9e4d8" if kind != "old" else "#cfc8b4"
    out += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{sclera}" stroke="#222"/>'
    for a in (0.3, 2.2, 4.0):
        out += f'<path d="M{cx + r*math.cos(a):.1f},{cy + r*math.sin(a):.1f} q{-r*0.3*math.cos(a):.1f},{r*0.1:.1f} {-r*0.5*math.cos(a):.1f},{-r*0.3*math.sin(a):.1f}" stroke="#a33" stroke-width="0.7" fill="none"/>'
    out += f'<circle cx="{cx+r*0.1:.1f}" cy="{cy}" r="{r*0.45:.1f}" fill="#4a6a5a"/><circle cx="{cx+r*0.1:.1f}" cy="{cy}" r="{r*0.2:.1f}" fill="#000"/>'
    if kind == "old":
        out += f'<circle cx="{cx+r*0.1:.1f}" cy="{cy}" r="{r*0.45:.1f}" fill="#fff" opacity="0.35"/>'
    if kind == "new":
        out += f'<path d="M{cx-r*1.2:.1f},{cy-r*0.35:.1f} Q{cx},{cy-r*1.35:.1f} {cx+r*1.2:.1f},{cy-r*0.35:.1f}" stroke="{FLESH}" stroke-width="{r*0.35:.1f}" fill="none"/>'
    if kind == "crossed":
        for (x1, y1, x2, y2) in ((-1, -1, 1, 1), (-1, 1, 1, -1)):
            out += f'<line x1="{cx+x1*r*0.85:.1f}" y1="{cy+y1*r*0.85:.1f}" x2="{cx+x2*r*0.85:.1f}" y2="{cy+y2*r*0.85:.1f}" stroke="{BLOOD}" stroke-width="2.5"/>'
            for t in (-0.6, -0.3, 0.3, 0.6):
                px, py = cx + t*r*x2, cy + t*r*y2*(-1 if x1 == -1 and y1 == 1 else 1)
                px, py = cx + t*r*(x2 - x1)/2*1.0, cy + t*r*(y2 - y1)/2*1.0
                nx, ny = -(y2 - y1), (x2 - x1)
                n = math.hypot(nx, ny); nx, ny = nx/n*r*0.18, ny/n*r*0.18
                out += f'<line x1="{px-nx:.1f}" y1="{py-ny:.1f}" x2="{px+nx:.1f}" y2="{py+ny:.1f}" stroke="#777" stroke-width="1.6"/><circle cx="{px+nx:.1f}" cy="{py+ny:.1f}" r="1.2" fill="{RUST}"/>'
    return out

def throat(x, y, s):
    out = f'<path d="M{x-14*s},{y} C{x-18*s},{y+50*s} {x-10*s},{y+100*s} {x-14*s},{y+140*s} L{x+14*s},{y+140*s} C{x+10*s},{y+100*s} {x+18*s},{y+50*s} {x+14*s},{y} Z" fill="{FLESH}" stroke="{FLESH_D}" stroke-width="1.5"/>'
    for i in range(9):
        yy = y + 12*s + i*14*s
        out += f'<path d="M{x-13*s:.1f},{yy:.1f} q{13*s:.1f},{5*s:.1f} {26*s:.1f},0" stroke="{FAT}" stroke-width="2" fill="none"/>'
    out += f'<ellipse cx="{x}" cy="{y}" rx="{24*s:.1f}" ry="{12*s:.1f}" fill="{FLESH_D}" stroke="{BLOOD}"/>'
    out += f'<rect x="{x-26*s:.1f}" y="{y-5*s:.1f}" width="{52*s:.1f}" height="{10*s:.1f}" fill="{METAL}" stroke="{RUST}"/>'
    for i in range(4):
        out += f'<circle cx="{x-18*s+i*12*s:.1f}" cy="{y}" r="{1.8*s:.1f}" fill="#222"/>'
    return out

def bellows(x, y, w, h):
    out = ""
    folds = 6
    for i in range(folds):
        yy = y + i*h/folds
        inset = 6 if i % 2 else 0
        out += f'<polygon points="{x+inset},{yy} {x+w-inset},{yy} {x+w-(6-inset)},{yy+h/folds} {x+(6-inset)},{yy+h/folds}" fill="#3a2a22" stroke="#1b1916"/>'
    out += f'<rect x="{x-4}" y="{y-6}" width="{w+8}" height="6" fill="{METAL}"/><rect x="{x-4}" y="{y+h}" width="{w+8}" height="6" fill="{METAL}"/>'
    return out

def crank(gx, gy, r, tx, ty):
    px, py = gx + r*0.6, gy
    return (f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{tx}" y2="{ty}" stroke="{METAL}" stroke-width="5" stroke-linecap="round"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{METAL_D}" stroke="#111"/><circle cx="{tx}" cy="{ty}" r="4" fill="{METAL_D}"/>')

def ratchet(cx, cy, r):
    pts = []
    for i in range(16):
        a = i*2*math.pi/16
        pts += [f"{cx+r*math.cos(a):.1f},{cy+r*math.sin(a):.1f}", f"{cx+r*0.78*math.cos(a+0.05):.1f},{cy+r*0.78*math.sin(a+0.05):.1f}",
                f"{cx+r*0.78*math.cos(a+0.39):.1f},{cy+r*0.78*math.sin(a+0.39):.1f}"]
    return (f'<polygon points="{" ".join(pts)}" fill="{METAL}" stroke="#111"/><circle cx="{cx}" cy="{cy}" r="{r*0.2:.1f}" fill="#111"/>'
            f'<line x1="{cx-r*1.4:.1f}" y1="{cy-r*1.2:.1f}" x2="{cx-r*0.6:.1f}" y2="{cy-r*0.75:.1f}" stroke="{METAL_D}" stroke-width="4" stroke-linecap="round"/>')

def tube(d, w=4, pulse=True):
    s = f'<path d="{d}" stroke="#552222" stroke-width="{w+2}" fill="none" opacity="0.7"/><path d="{d}" stroke="{TUBE}" stroke-width="{w}" fill="none" opacity="0.55"/>'
    if pulse:
        s += f'<path d="{d}" stroke="#ff6655" stroke-width="{w-1}" fill="none" stroke-dasharray="6 40"/>'
    return s

def plaque(x, y, w=150):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="26" fill="#bdbab2" stroke="#666" rx="2"/>'
            f'<text x="{x+w/2}" y="{y+18}" font-family="Times New Roman, serif" font-size="14" letter-spacing="3" fill="#222" text-anchor="middle">STOP TALKING</text>'
            + "".join(f'<circle cx="{xx}" cy="{y+13}" r="2" fill="#555"/>' for xx in (x+6, x+w-6)))

def note(x, y, txt, size=9):
    return f'<text x="{x}" y="{y}" font-family="Comic Sans MS, cursive" font-size="{size}" fill="#111" opacity="0.85">{txt}</text>'

def callout(n, x, y, lx, ly):
    return (f'<line x1="{x}" y1="{y}" x2="{lx}" y2="{ly}" stroke="{INK}" stroke-width="0.8" opacity="0.7"/>'
            f'<circle cx="{lx}" cy="{ly}" r="9" fill="{BG}" stroke="{INK}"/><text x="{lx}" y="{ly+3.5}" font-family="Helvetica, Arial" font-size="10" fill="{INK}" text-anchor="middle">{n}</text>')

LEGEND = ["Lungs (primary) + visible crank/bellows", "Heart, early claim: V1 bracket, 2 bolts", "Ratchet ticked by heartbeat",
          "Newest eye (lids)", "Older eye, cloudy, laggy (REV 4)", "Crossed-out eye, stapled X", "Trapped eye in gears",
          "Hidden eye (peeks out when alone)", "Silent throat, plated shut", "Light-pulse tubes from heart", "Plaque"]

def legend(x, y, title, sub):
    s = f'<text x="{x}" y="{y}" font-family="Helvetica, Arial" font-size="20" fill="{INK}" font-weight="bold">{title}</text>'
    s += f'<text x="{x}" y="{y+20}" font-family="Helvetica, Arial" font-size="11" fill="{INK}" opacity="0.75">{sub}</text>'
    for i, t in enumerate(LEGEND):
        yy = y + 50 + i*22
        s += f'<circle cx="{x+9}" cy="{yy-4}" r="9" fill="{BG}" stroke="{INK}"/><text x="{x+9}" y="{yy-0.5}" font-family="Helvetica, Arial" font-size="10" fill="{INK}" text-anchor="middle">{i+1}</text>'
        s += f'<text x="{x+26}" y="{yy}" font-family="Helvetica, Arial" font-size="11.5" fill="{INK}">{t}</text>'
    s += f'<text x="{x}" y="{y+50+len(LEGEND)*22+16}" font-family="Helvetica, Arial" font-size="10" fill="{INK}" opacity="0.6">ROUGH LAYOUT SKETCH - not a design, not to scale-accurate.</text>'
    return s

def organism(ox, oy, sc=1.0, cavities=False):
    """The shared set of elements, placed asymmetrically. ox,oy = top-left of 594x841 field."""
    T = lambda x, y: (ox + x*sc, oy + y*sc)
    out = []
    if cavities:
        for (x, y, rx, ry) in ((170, 520, 150, 120), (430, 250, 110, 140), (120, 180, 80, 70), (470, 700, 90, 70)):
            cx, cy = T(x, y)
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*sc}" ry="{ry*sc}" fill="url(#cav)"/>')
    # tubes first (behind)
    hx, hy = T(430, 240); rx_, ry_ = T(330, 330)
    out.append(tube(f"M{hx},{hy+40*sc} C{hx-40*sc},{hy+90*sc} {rx_+40*sc},{ry_-40*sc} {rx_},{ry_}"))
    a, b = T(470, 280); c, d = T(520, 600)
    out.append(tube(f"M{a},{b} C{a+60*sc},{b+120*sc} {c+40*sc},{d-180*sc} {c},{d}"))
    a, b = T(400, 210); c, d = T(140, 120)
    out.append(tube(f"M{a},{b} C{a-80*sc},{b-90*sc} {c+120*sc},{d+60*sc} {c},{d}", 3))
    a, b = T(380, 300); c, d = T(60, 700)
    out.append(tube(f"M{a},{b} C{a-150*sc},{b+60*sc} {c+80*sc},{d-250*sc} {c},{d}", 3))
    # gear train from ratchet towards lungs
    out.append(ratchet(*T(330, 330), 26*sc))
    out.append(gear(*T(270, 400), 48*sc, 18, rot=0.1))
    out.append(gear(*T(190, 430), 30*sc, 12, fill="#6f6a61", rot=0.3))
    out.append(gear(*T(110, 470), 62*sc, 24, rot=0.2))
    out.append(gear(*T(500, 520), 40*sc, 15, fill="#6f6a61"))
    out.append(gear(*T(520, 610), 26*sc, 10))
    out.append(gear(*T(90, 220), 55*sc, 20, fill="#5e5952"))
    # bellows + lungs (lower-left, dominant)
    bx, by = T(215, 470)
    out.append(bellows(bx, by, 50*sc, 80*sc))
    out.append(crank(*T(110, 470), 62*sc, bx + 25*sc, by - 6))
    out.append(lung(*T(150, 640), 1.45*sc, flip=True))
    out.append(lung(*T(300, 660), 1.25*sc))
    a, b = T(240, 556)
    out.append(f'<path d="M{a},{b} C{a-30*sc},{b+20*sc} {a-80*sc},{b+15*sc} {a-90*sc},{b+30*sc}" stroke="{FAT}" stroke-width="{8*sc}" fill="none"/>')
    out.append(f'<path d="M{a},{b} C{a+20*sc},{b+20*sc} {a+55*sc},{b+5*sc} {a+60*sc},{b+25*sc}" stroke="{FAT}" stroke-width="{8*sc}" fill="none"/>')
    # heart upper right, off-centre
    out.append(heart(*T(430, 240), 1.2*sc))
    # eyes scattered, no two level and adjacent
    out.append(eye(*T(250, 150), 26*sc, "new"))
    out.append(eye(*T(540, 410), 18*sc, "old")); out.append(note(*T(515, 445), "REV 4"))
    out.append(eye(*T(60, 360), 20*sc, "crossed"))
    tx, ty = T(500, 520)
    out.append(eye(tx + 8*sc, ty - 4*sc, 14*sc, "plain"))
    out.append(gear(tx - 30*sc, ty + 18*sc, 28*sc, 11, fill="#5e5952"))
    hx2, hy2 = T(90, 220)
    out.append(f'<circle cx="{hx2+35*sc}" cy="{hy2-35*sc}" r="{12*sc}" fill="none" stroke="{NOTE}" stroke-width="1" stroke-dasharray="2 2"/>')
    # throat, plated
    out.append(throat(*T(560, 120), 1.0*sc))
    # handwritten notes
    out.append(note(*T(470, 330), "drill 4mm  x2  -&gt;"))
    out.append(note(*T(300, 470), "|||| |||| ||"))
    # plaque bottom
    out.append(plaque(*T(400, 790)))
    # callouts
    marks = [(225, 650, 40, 790), (430, 240, 560, 300), (330, 330, 380, 380), (250, 150, 300, 90), (540, 410, 575, 470),
             (60, 360, 25, 300), (508, 516, 570, 560), (125, 185, 170, 70), (560, 160, 585, 230), (230, 300, 200, 270), (475, 800, 380, 760)]
    for i, (x, y, lx, ly) in enumerate(marks):
        out.append(callout(i+1, *T(x, y), *T(lx, ly)))
    return "\n".join(out)

DEFS = (f'<defs><radialGradient id="cav"><stop offset="0" stop-color="#000" stop-opacity="0.95"/><stop offset="0.7" stop-color="#000" stop-opacity="0.6"/>'
        f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
        f'<pattern id="wood" width="40" height="841" patternUnits="userSpaceOnUse"><rect width="40" height="841" fill="{BOARD}"/>'
        f'<path d="M5,0 C10,200 0,400 8,841 M22,0 C18,300 28,500 20,841" stroke="#231e19" stroke-width="2" fill="none"/></pattern>'
        f'<pattern id="wall" width="20" height="20" patternUnits="userSpaceOnUse"><rect width="20" height="20" fill="#2c2b29"/><circle cx="4" cy="7" r="0.8" fill="#333"/></pattern></defs>')

def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{BG}"/>{DEFS}{body}</svg>'

W, H = 1000, 960
# A: flat board
body = f'<rect x="40" y="60" width="594" height="841" fill="url(#wood)" stroke="#000" stroke-width="3"/>'
body += f'<text x="40" y="40" font-family="Helvetica, Arial" font-size="12" fill="{INK}" opacity="0.7">A1 board, 594 x 841 mm (front view)</text>'
body += organism(40, 60)
body += legend(670, 80, "A. FLAT BOARD", "Everything mounted on one surface.")
body += f'<text x="670" y="440" font-family="Helvetica, Arial" font-size="11.5" fill="{INK}" opacity="0.85"><tspan x="670" dy="0">+ simplest to build and hang</tspan><tspan x="670" dy="18">+ shallowest (~60-90 mm proud of board)</tspan><tspan x="670" dy="18">- no real darkness; mechanisms all visible</tspan><tspan x="670" dy="18">- reads as "things attached to a board"</tspan></text>'
open("A_flat_board.svg", "w").write(svg(W, H, body))

# B: shallow cabinet + side section
body = f'<rect x="20" y="40" width="634" height="881" fill="#3b3229" stroke="#000" stroke-width="3"/>'
body += f'<rect x="40" y="60" width="594" height="841" fill="#0e0c0a"/>'
body += f'<rect x="40" y="60" width="594" height="841" fill="url(#wood)" opacity="0.35"/>'
body += f'<text x="20" y="28" font-family="Helvetica, Arial" font-size="12" fill="{INK}" opacity="0.7">Shallow case ~640 x 880 mm outer, 120-150 mm deep (front view)</text>'
body += organism(40, 60, cavities=True)
body += legend(680, 80, "B. SHALLOW CABINET", "Dark recesses; layers at different depths.")
sx, sy = 700, 520
body += f'<text x="{sx}" y="{sy}" font-family="Helvetica, Arial" font-size="12" fill="{INK}">Side section (depth layers)</text>'
body += f'<rect x="{sx}" y="{sy+15}" width="140" height="300" fill="none" stroke="{INK}" stroke-width="1.2"/>'
layers = [("back: electronics, motors, PSU", 10, "#335"), ("mid: gear train, bellows, eye servos", 50, "#554"),
          ("front: organs, flesh, eyes, brackets", 95, "#744")]
for i, (t, dx, c) in enumerate(layers):
    body += f'<rect x="{sx+dx}" y="{sy+25}" width="30" height="280" fill="{c}" opacity="0.8"/>'
    body += f'<text x="{sx+150}" y="{sy+60+i*40}" font-family="Helvetica, Arial" font-size="10.5" fill="{INK}">{t}</text>'
body += f'<text x="{sx}" y="{sy+335}" font-family="Helvetica, Arial" font-size="10" fill="{INK}" opacity="0.7">wall | &lt;- 120-150 mm -&gt; | room</text>'
body += f'<text x="{sx}" y="{sy+365}" font-family="Helvetica, Arial" font-size="11.5" fill="{INK}" opacity="0.85"><tspan x="{sx}" dy="0">+ real shadow and hidden movement</tspan><tspan x="{sx}" dy="18">+ hides wiring; protects pinch points</tspan><tspan x="{sx}" dy="18">- heavier; more wood/joinery</tspan></text>'
open("B_shallow_cabinet.svg", "w").write(svg(1110, H, body))

# C: grows from the wall
random.seed(4)
body = f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#wall)"/>'
blob = "M120,140 C260,60 420,90 560,120 C640,180 690,330 660,470 C700,620 640,800 520,860 C380,920 200,890 120,800 C50,680 70,520 60,400 C40,270 60,190 120,140 Z"
body += f'<path d="{blob}" fill="#1a1512" stroke="#000" stroke-width="2"/>'
for i in range(14):
    a = random.uniform(0, 2*math.pi); r0 = 330; r1 = r0 + random.uniform(60, 180)
    cx, cy = 360, 490
    x0, y0 = cx + r0*math.cos(a)*0.95, cy + r0*math.sin(a)*1.15
    x1, y1 = cx + r1*math.cos(a), cy + r1*math.sin(a)*1.2
    body += f'<path d="M{x0:.0f},{y0:.0f} Q{(x0+x1)/2+random.uniform(-30,30):.0f},{(y0+y1)/2+random.uniform(-30,30):.0f} {x1:.0f},{y1:.0f}" stroke="{FLESH_D}" stroke-width="{random.uniform(2,6):.1f}" fill="none" stroke-linecap="round" opacity="0.85"/>'
body += f'<text x="20" y="28" font-family="Helvetica, Arial" font-size="12" fill="{INK}" opacity="0.7">No border: irregular mass ~650 x 800 mm on a hidden backing panel; tendrils/veins onto wall (removable)</text>'
body += organism(65, 60, sc=1.0, cavities=True)
body += legend(700, 80, "C. GROWS FROM WALL", "Board hidden; edge dissolves into the wall.")
body += f'<text x="700" y="440" font-family="Helvetica, Arial" font-size="11.5" fill="{INK}" opacity="0.85"><tspan x="700" dy="0">+ most unsettling; not "a picture"</tspan><tspan x="700" dy="18">+ irregular edge suits the story</tspan><tspan x="700" dy="18">- edge treatment is lots of sculpting</tspan><tspan x="700" dy="18">- harder to transport / exhibit</tspan><tspan x="700" dy="18">- wall tendrils must not damage paint</tspan></text>'
open("C_grows_from_wall.svg", "w").write(svg(W, H, body))
print("ok")
