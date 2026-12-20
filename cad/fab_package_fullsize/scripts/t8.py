import sys; sys.path.insert(0,'.')
from gen_female_parts import *
from genlib import run_generator
import cadquery as cq, math
G = run_generator(1.0); base = {p['pn']: p for p in G['PARTS']}
def holes(shape, axis='z'):
    """cylinder axes parallel to axis: list of (u,v,radius)"""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    out=set()
    for f in shape.Faces():
        if f.geomType()!='CYLINDER': continue
        c=BRepAdaptor_Surface(f.wrapped).Cylinder(); ax=c.Axis().Direction(); loc=c.Axis().Location()
        d={'x':ax.X(),'y':ax.Y(),'z':ax.Z()}[axis]
        if abs(d)<0.999: continue
        if axis=='z': out.add((round(loc.X(),2), round(loc.Y(),2), round(c.Radius(),2)))
    return out
for label, fh, fs, fl, fw in [('male',1,1,1,1), ('FS-L-female', 369.42/345.98, 458.41/469.15, 211.67/218.88, 183.27/193.55)]:
    F = base if label=='male' else build_female(1.0, fh, fs, fl, fw)
    hd = holes(F['U1L-DK-HIP-01']['shape']); sd = holes(F['U1L-DK-SHO-01']['shape'])
    print(label)
    hy = sorted(set(y for (x,y,r) in hd if abs(r-35.025)<0.01 or abs(r-2.25)<0.01 and abs(x)<60 and abs(y)>140))
    print('  hip deck: spigot/hip holes y', sorted(set(round(y,2) for (x,y,r) in hd if abs(r-35.025)<0.01)), ' hole count', len(hd))
    # min distance between hole centres of different features
    pts = list(hd)
    md = min(math.hypot(a[0]-b[0], a[1]-b[1]) - a[2]-b[2] for i,a in enumerate(pts) for b in pts[i+1:] if math.hypot(a[0]-b[0],a[1]-b[1])>0.01)
    print('  hip deck min gap between cylindrical features %.2f mm' % md)
    bb = F['U1L-DK-HIP-01']['shape'].BoundingBox()
    print('  hip deck edge margin to outermost hole %.2f' % min(min(bb.ymax-abs(y)-r, bb.xmax-abs(x)-r) for (x,y,r) in hd))
    pts = list(sd)
    md = min(math.hypot(a[0]-b[0], a[1]-b[1]) - a[2]-b[2] for i,a in enumerate(pts) for b in pts[i+1:] if math.hypot(a[0]-b[0],a[1]-b[1])>0.01)
    bb = F['U1L-DK-SHO-01']['shape'].BoundingBox()
    print('  shoulder deck min gap %.2f, edge margin %.2f, holes %d' % (md, min(min(bb.ymax-abs(y)-r, bb.xmax-abs(x)-r, abs(bb.xmin)-0) for (x,y,r) in sd), len(sd)))
    fp = F['U1L-FP-PLT-01']['shape']; pts=list(holes(fp)); bb=fp.BoundingBox()
    md = min(math.hypot(a[0]-b[0], a[1]-b[1]) - a[2]-b[2] for i,a in enumerate(pts) for b in pts[i+1:] if math.hypot(a[0]-b[0],a[1]-b[1])>0.01)
    print('  foot plate min gap %.2f, edge margin %.2f, holes %d, x %.1f..%.1f y %.1f..%.1f' % (md, min(min(bb.xmax-x-r, x-bb.xmin-r, bb.ymax-y-r, y-bb.ymin-r) for (x,y,r) in pts), len(pts), bb.xmin, bb.xmax, bb.ymin, bb.ymax))
    # heel post / lug holes positions unchanged? print lug hole y
    print('  foot vertical hole ys', sorted(set(round(y,1) for (x,y,r) in pts)))
