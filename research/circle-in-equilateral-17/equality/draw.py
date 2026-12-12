"""Reproduce the diagram. Approximate real arithmetic is used for display only."""
import math
from pathlib import Path
import sys
import tiling as t
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import local_audit
q=math.sqrt(3)
a=(3+q)/2
h=q/2
b=h+.5
r=b-1
text=['<svg xmlns="http://www.w3.org/2000/svg" width="1260" height="875" viewBox="0 0 1260 875">',
      '<title>All optimal families of seventeen disks</title>',
      '<desc>Three packings at the same side length. Below, the subdivision excluding any second pocket, and the precise range of motion in family A.</desc>',
      '<rect width="1260" height="875" fill="#fcfcfa"/>']
add=text.append
ink='#163446'
gray='#536f7e'
green='#087064'
blue='#376a88'
orange='#964512'
def label(x,y,msg,size=17,color=ink,bold=400):
    add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" fill="{color}" font-weight="{bold}" text-anchor="middle">{msg}</text>')
def path(d,fill='none',edge=ink,width=1.6,extra=''):
    add(f'<path d="{d}" fill="{fill}" stroke="{edge}" stroke-width="{width}" {extra}/>')
def pt(x,y):return f'{x:.3f} {y:.3f}'
def poly(v,fill='none',edge=ink,width=1.6):
    path('M'+' L'.join(pt(*u) for u in v)+' Z',fill,edge,width)
def disk(x,y,R,fill,edge='none',width=1.4):
    add(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{R:.3f}" fill="{fill}" stroke="{edge}" stroke-width="{width}"/>')
def coord(p):return tuple((m+n*q)/2 for m,n in p)
def region(cx,cy,s,show=True):
    left=pt(cx-r*s,cy)
    top=pt(cx,cy-r*s)
    right=pt(cx+r*s,cy)
    if show:
        path('M'+left+' L'+top+' L'+right,'none','#a0b7bc',1.8,'stroke-dasharray="6 5"')
    arc=f' A{s:.3f} {s:.3f} 0 0 0 '
    path('M'+left+arc+top+arc+right+' Z','#c3efe5',green,2.4)
    if show:
        for x,y in [(-r,0),(0,r),(r,0)]:disk(cx+s*x,cy-s*y,4,ink)
figures=[t.POINTS,*local_audit.cartesian_figures()[1:]]
for n,(cx,points) in enumerate(zip((218,630,1042),figures)):
    scale=366/(2*a+q)
    top=385-366*q/2
    label(cx,41,['A    One movable disk','B    Isolated','C    Isolated'][n],23,ink,700)
    poly([(cx-183,385),(cx+183,385),(cx,top)],'none',ink,2.2)
    for p in sorted(points):
        u,v=coord(p)
        disk(cx+u*scale,385-(v+.5)*scale,scale/2,'#e1eef4',blue)
    if n==0:
        disk(cx,385-.65*scale,scale/2,'#c3efe5',green,2.1)
        disk(cx,385-.65*scale,3,green)
    label(cx,418,['3 orientations of the frame','6 orientations','3 orientations'][n],17,gray)
path('M28 445 L1232 445 M630 472 L630 846','none','#d5dfe2',1.4)
label(316,488,'Why no other pocket fits',22,ink,700)
label(935,488,'Where the last center can move',22,ink,700)
s=65
x0,y0=316,795
def pos(p):
    u,v=coord(p)
    return x0+s*u,y0-s*v
for face in t.FACES:
    poly([pos(p)for p in face],'#e1eef4' if len(face)==3 else '#f7dfca',gray,1.3)
poly([pos(p)for p in t.TRAPEZOID],'#e8f7ef',green,1.5)
region(x0,y0,s,False)
for name in 'DEFGHIJKOdefgijk':
    p=getattr(t,name)
    x,y=pos(p)
    disk(x,y,3.8,ink)
    dx,dy=dict(D=(0,22),E=(3,22),F=(15,5),G=(-9,-9),H=(0,22),I=(16,5),J=(-12,-11),K=(16,4),O=(0,-10))[name.upper()]
    label(x+(dx if name.isupper()else -dx),y+dy,name,15,ink,600)
label(316,852,'11 triangles, 3 squares and the central trapezoid',16,gray)
x0,y0,s=935,795,590
region(x0,y0,s)
label(x0,550,'(0, r)',18,ink,600)
label(x0-s*r,822,'(−r, 0)',18,ink,600)
label(x0+s*r,822,'(r, 0)',18,ink,600)
label(787,633,'Contact with g',16,green,600)
label(1083,633,'Contact with G',16,green,600)
label(935,748,'Feasible positions',18,green,600)
label(935,852,'r = (√3 − 1) / 2   ·   Unit separation',16,gray)
add('</svg>')
Path(__file__).with_name('families.svg').write_bytes(('\n'.join(text)+'\n').encode())
