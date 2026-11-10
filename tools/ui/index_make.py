# Run from the repo root. Draws the Index button (assets/ui/source/IndexButton.svg); render it with
# rsvg-convert -w 1024 -h 1024 assets/ui/source/IndexButton.svg -o assets/ui/source/IndexButton_1024.png
import math
OUT = "#0d1b5c"     # navy outline, like the bag's
def P(pts): return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
def add(a, b, k=1): return (a[0] + b[0] * k, a[1] + b[1] * k)
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def chamfer(pts, c):
    out = []
    n = len(pts)
    for i in range(n):
        p, a, b = pts[i], pts[i - 1], pts[(i + 1) % n]
        da = math.dist(p, a); db = math.dist(p, b)
        out.append(lerp(p, a, c / da)); out.append(lerp(p, b, c / db))
    return out

# front cover (slight perspective), depth goes back-right-up
A, B, C, D = (236, 336), (664, 288), (700, 742), (268, 792)
V = (86, -60)          # depth of the whole book
T = 18                 # cover thickness along V share
svg = []
w = svg.append
w('<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">')
w('''<defs>
<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe680"/><stop offset="1" stop-color="#ffc23a"/></linearGradient>
<linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0bd"/><stop offset="1" stop-color="#ffd877"/></linearGradient>
<clipPath id="pc"><rect x="118" y="118" width="788" height="788" rx="96"/></clipPath>
<linearGradient id="pg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fffdf5"/><stop offset="1" stop-color="#ead9b6"/></linearGradient>
<linearGradient id="wing" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#c8e8ff"/></linearGradient>
</defs>''')
# --- box, matching the Orbag/feather boxes (outline, light rim, thin inner line, striped panel)
w('<rect x="24" y="24" width="976" height="976" rx="190" fill="#9a4800"/>')
w('<rect x="48" y="48" width="928" height="928" rx="168" fill="url(#rim)"/>')
w('<rect x="104" y="104" width="816" height="816" rx="108" fill="#e88a12"/>')
w('<rect x="118" y="118" width="788" height="788" rx="96" fill="url(#panel)"/>')
w('<g clip-path="url(#pc)" fill="#fff8de" opacity="0.7">'
  '<polygon points="60,600 600,60 700,60 60,700"/>'
  '<polygon points="60,860 860,60 960,60 60,960"/>'
  '<polygon points="330,1000 1000,330 1000,430 430,1000"/></g>')
# soft contact shadow inside the box
w('<ellipse cx="520" cy="846" rx="270" ry="42" fill="#c77a10" opacity="0.30"/>')
w('<g transform="translate(512 528) scale(1.08) translate(-512 -528) translate(-34 26)">')

# --- back cover (depth)
back = [add(p, V) for p in (A, B, C, D)]
w(f'<polygon points="{P(chamfer(back, 26))}" fill="#123a9e" stroke="{OUT}" stroke-width="28" stroke-linejoin="round"/>')
# --- page block: top face and right face, inset from the covers
pi = 14
Ai, Bi, Ci = add(A, (pi, pi * 0.6)), add(B, (-pi, pi)), add(C, (-pi, -pi))
top = [Ai, Bi, add(Bi, V, 0.86), add(Ai, V, 0.86)]
right = [Bi, Ci, add(Ci, V, 0.86), add(Bi, V, 0.86)]
w(f'<polygon points="{P(top)}" fill="#fff8e8" stroke="{OUT}" stroke-width="14" stroke-linejoin="round"/>')
w(f'<polygon points="{P(right)}" fill="url(#pg)" stroke="{OUT}" stroke-width="14" stroke-linejoin="round"/>')
for k in (0.25, 0.5, 0.75):   # stacked page lines
    a, b = add(Bi, V, 0.86 * k), add(Ci, V, 0.86 * k)
    w(f'<line x1="{a[0]:.1f}" y1="{a[1]+10:.1f}" x2="{b[0]:.1f}" y2="{b[1]-10:.1f}" stroke="#d5bf93" stroke-width="7" stroke-linecap="round"/>')
    a, b = add(Ai, V, 0.86 * k), add(Bi, V, 0.86 * k)
    w(f'<line x1="{a[0]+14:.1f}" y1="{a[1]:.1f}" x2="{b[0]-14:.1f}" y2="{b[1]:.1f}" stroke="#e3d0aa" stroke-width="6" stroke-linecap="round"/>')

# --- ribbon bookmark out of the bottom
r0 = lerp(D, C, 0.62)
rib = [add(r0, (-6, -30)), add(r0, (52, -36)), add(r0, (58, 74)), add(r0, (26, 52)), add(r0, (-2, 82))]
w(f'<polygon points="{P(rib)}" fill="#ff4f62" stroke="{OUT}" stroke-width="16" stroke-linejoin="round"/>')
w(f'<polygon points="{P([add(r0,(8,-20)),add(r0,(22,-22)),add(r0,(24,52)),add(r0,(12,60))])}" fill="#ff9aa6"/>')

# --- front cover, faceted
front = chamfer([A, B, C, D], 28)
w(f'<polygon points="{P(front)}" fill="#2a7fe8"/>')
# facets: light top-left, mid, deep bottom-right
M1, M2 = lerp(A, C, 0.42), lerp(A, C, 0.70)
facets = [
    ([A, lerp(A, B, 0.62), M1, lerp(A, D, 0.48)], "#5fb6ff"),
    ([lerp(A, B, 0.62), B, lerp(B, C, 0.40), M1], "#3d97f4"),
    ([lerp(A, D, 0.48), M1, M2, lerp(D, C, 0.30), D], "#2a7fe8"),
    ([M1, lerp(B, C, 0.40), C, M2], "#1f68d6"),
    ([M2, C, lerp(D, C, 0.30)], "#1652c0"),
]
w('<clipPath id="fc"><polygon points="%s"/></clipPath>' % P(front))
w('<g clip-path="url(#fc)">')
for pts, col in facets:
    w(f'<polygon points="{P(pts)}" fill="{col}"/>')
# spine wrap on the left, with two raised bands
sp = [A, lerp(A, B, 0.15), lerp(D, C, 0.15), D]
w(f'<polygon points="{P(sp)}" fill="#1550c4"/>')
w(f'<polygon points="{P([A, lerp(A,B,0.05), lerp(D,C,0.05), D])}" fill="#3f8ff0"/>')
for t in (0.17, 0.80):
    a, b = lerp(A, D, t), lerp(lerp(A, B, 0.15), lerp(D, C, 0.15), t)
    w(f'<polygon points="{P([add(a,(0,-13)), add(b,(0,-13)), add(b,(0,13)), add(a,(0,13))])}" fill="#ffc83d" stroke="{OUT}" stroke-width="8"/>')
    w(f'<polygon points="{P([add(a,(0,-9)), add(b,(0,-9)), add(b,(0,-2)), add(a,(0,-2))])}" fill="#fff0a8"/>')
w('</g>')
# hinge groove
h0, h1 = lerp(A, B, 0.15), lerp(D, C, 0.15)
w(f'<line x1="{h0[0]:.1f}" y1="{h0[1]+6:.1f}" x2="{h1[0]:.1f}" y2="{h1[1]-6:.1f}" stroke="{OUT}" stroke-width="12" stroke-linecap="round"/>')
# outline + inner rim light along the top and left edges
w(f'<polygon points="{P(front)}" fill="none" stroke="{OUT}" stroke-width="30" stroke-linejoin="round"/>')
ra, rb = add(lerp(A, B, 0.2), (0, 20)), add(lerp(A, B, 0.9), (-4, 18))
w(f'<line x1="{ra[0]:.1f}" y1="{ra[1]:.1f}" x2="{rb[0]:.1f}" y2="{rb[1]:.1f}" stroke="#a6dcff" stroke-width="9" stroke-linecap="round"/>')
# glints (hard-edged, like on the orbs)
g = add(lerp(A, B, 0.30), (6, 40))
w(f'<polygon points="{P([g, add(g,(70,-8)), add(g,(32,46)), add(g,(-30,52))])}" fill="#ffffff" opacity="0.9"/>')
g2 = add(g, (-38, 70))
w(f'<polygon points="{P([g2, add(g2,(22,-3)), add(g2,(14,20)), add(g2,(-8,22))])}" fill="#ffffff" opacity="0.85"/>')

# gold corner caps (faceted) on the open side
def cap(p, q, r):
    w(f'<polygon points="{P([p, q, r])}" fill="#ffc23a" stroke="{OUT}" stroke-width="14" stroke-linejoin="round"/>')
    w(f'<polygon points="{P([lerp(p,q,0.2), lerp(p,q,0.75), lerp(p,r,0.45)])}" fill="#ffe486"/>')
cap(add(B, (-10, 12)), add(B, (-92, 22)), add(B, (-2, 98)))
cap(add(C, (-10, -14)), add(C, (-4, -98)), add(C, (-92, -4)))

# --- emblem: raised medallion with the orb mark (the bag's ring with a notch) and wings
cx, cy = lerp(lerp(A, C, 0.5), lerp(B, D, 0.5), 0.5)
cx += 26
def wingpath(s):
    return (f"M0 0 C {40*s} -42, {104*s} -66, {158*s} -62 C {132*s} -42, {120*s} -30, {108*s} -14 "
            f"C {140*s} -14, {160*s} -6, {174*s} 6 C {140*s} 18, {116*s} 22, {96*s} 26 "
            f"C {118*s} 36, {130*s} 50, {138*s} 66 C {98*s} 70, {44*s} 54, 0 28 Z")
for s, dx in ((1, 52), (-1, -52)):
    w(f'<g transform="translate({cx+dx:.1f} {cy-22:.1f}) rotate({-26*s}) scale(0.8)">'
      f'<path d="{wingpath(s)}" fill="url(#wing)" stroke="{OUT}" stroke-width="18" stroke-linejoin="round"/>'
      f'<path d="M{24*s} 4 C {56*s} -2, {86*s} -1, {114*s} 2" fill="none" stroke="#93bfe8" stroke-width="9" stroke-linecap="round"/></g>')
# medallion: octagon (faceted), bevel light top-left / dark bottom-right
def ngon(cx, cy, r, n=8, rot=22.5):
    return [(cx + r * math.cos(math.radians(rot + 360 * i / n)), cy + r * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)]
oct_ = ngon(cx, cy, 98)
w(f'<polygon points="{P(oct_)}" fill="#0f43b8" stroke="{OUT}" stroke-width="18" stroke-linejoin="round"/>')
inner = ngon(cx, cy, 80)
for i in range(8):
    a, b = oct_[i], oct_[(i + 1) % 8]
    c, d = inner[(i + 1) % 8], inner[i]
    mid = math.degrees(math.atan2((a[1] + b[1]) / 2 - cy, (a[0] + b[0]) / 2 - cx))
    light = math.cos(math.radians(mid - 225))  # light from top-left
    col = "#5fb6ff" if light > 0.4 else ("#2a7fe8" if light > -0.4 else "#0b3696")
    w(f'<polygon points="{P([a, b, c, d])}" fill="{col}"/>')
w(f'<polygon points="{P(inner)}" fill="#1f68d6"/>')
# the orb mark: ring with a notch, light core
w(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="56" fill="none" stroke="#86dcff" stroke-width="20"/>')
w(f'<rect x="{cx+30:.1f}" y="{cy-6:.1f}" width="40" height="14" fill="#1f68d6"/>')
w(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="30" fill="#86dcff"/>')
w(f'<polygon points="{P([(cx-18,cy-18),(cx-4,cy-22),(cx-10,cy-8)])}" fill="#ffffff"/>')
w(f'<polygon points="{P(oct_)}" fill="none" stroke="{OUT}" stroke-width="16" stroke-linejoin="round"/>')
w('</g>')
w('</svg>')
open("assets/ui/source/IndexButton.svg", "w").write("\n".join(svg))
