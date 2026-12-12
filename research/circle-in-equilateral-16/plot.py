"""Plot the two constructions and the common feasible region as an SVG.
Only decimal approximations for display are used here, never in the proof.
"""
from pathlib import Path
from math import sqrt
import construction as c

lo,hi=c.bracket()
w=c.basis(c.I.lift((lo+hi)/2))
def num(x):
    z=c.form(x).interval(w)
    return (z.lo+z.hi)/(2*c.DEN)
def toxy(p):
    u,v=map(num,p)
    return (u/2+v,sqrt(3)*u/2)
def pt(p):
    return ' '.join(f'{x:.3f}' for x in p)
navy='#163446'; grey='#536f7e'; teal='#0c716d'; orange='#994313'
ans=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="554" viewBox="0 0 1200 554">',
     '<title>Two optimal frames for sixteen disks, and the same region for the last center</title>',
     '<desc>The eleven blue sites remain in place. Four orange sites move between A and B. The last center can move anywhere in the shaded region at right.</desc>',
     '<rect width="1200" height="554" fill="#fcfcfa"/>']
add=ans.append
def text(x,y,s,size=17,fill=navy,weight=500,anchor='middle'):
    add(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}">{s}</text>')
def disk(x,y,r,fill,edge,extra=''):
    add(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{fill}" stroke="{edge}" stroke-width="1.6" {extra}/>')
def line(x,y,x1,y1,color,extra=''):
    add(f'<path d="M{x:.3f} {y:.3f} L{x1:.3f} {y1:.3f}" stroke="{color}" stroke-width="1.4" {extra}/>')
L=num(c.L)
scale=380/(L+sqrt(3))
radius=scale/2
for i,f in enumerate(c.FRAMES):
    cx=211+i*402
    text(cx,48,'Frame '+('A' if not i else 'B'),25,navy,700)
    text(cx,75,'15 fixed sites and one movable disk',16,grey)
    top=448-190*sqrt(3)
    add(f'<path d="M{cx-190} 448 L{cx} {top:.4f} L{cx+190} 448 Z" fill="none" stroke="{navy}" stroke-width="2.4"/>')
    for j,q in enumerate(f+[c.FREE]):
        x,y=toxy(q)
        x=cx+scale*(x-L/2)
        y=448-radius-scale*y
        if j<15:
            fc,ec=('#ddeef5','#3e718c') if j<11 else ('#ffe2c9','#bf602c')
            disk(x,y,radius,fc,ec)
            text(x,y+5.5,str(j),16,navy if j<11 else orange,700)
        else:
            disk(x,y,radius,'#def4ec',teal,'stroke-dasharray="5 3"')
            disk(x,y,3,'#064d4b',teal)
line(825,25,825,461,'#d7e2e4')
text(1010,48,'Movable center',25,navy,700)
text(1010,75,'Enlarged region for either frame',16,grey)
P=c.FRAMES[0]
U=((c.a+c.b)/3,)*2
V=(c.W[0],c.W[1]-1)
H=tuple(x+y-z for x,y,z in zip(P[10],P[5],P[6]))
zoom=1710
def detail(q):
    x,y=toxy(q)
    return 924+(x-1.727)*zoom,418-(y-.9847)*zoom
u,v,h=map(detail,(U,V,H))
add(f'<path d="M{pt(u)} A{zoom} {zoom} 0 0 0 {pt(v)} A{zoom} {zoom} 0 0 0 {pt(h)} A{zoom} {zoom} 0 0 0 {pt(u)} Z" fill="#bef0dd" stroke="{teal}" stroke-width="2.6"/>')
for q,name,dx,dy in [(u,'U',-16,15),(v,'V',5,-14),(h,'H',16,11)]:
    disk(*q,3,navy,navy)
    text(q[0]+dx,q[1]+dy,name,18,navy,700)
disk(*detail(c.FREE),4,teal,teal)
text(955,251,'Site 4',16,grey)
text(1130,284,'Site 10',16,grey)
text(1008,442,'Site 5',16,grey)
line(28,478,1172,478,'#d7e2e4')
for x,name,color,fill in [(50,'11 shared sites','#3e718c','#ddeef5'),(268,'4 repositioned sites','#bf602c','#ffe2c9'),(531,'A feasible movable center',teal,'#def4ec')]:
    disk(x,514,8,fill,color)
    text(x+19,520,name,17,navy,500,'start')
text(1010,520,'The three arcs mark contact.',16,grey)
add('</svg>')
Path(__file__).with_name('frames.svg').write_text(chr(10).join(ans)+chr(10),encoding='utf-8')
