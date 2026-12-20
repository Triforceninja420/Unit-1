"""Helpers: run the rev B parametric generator (copy) with scaled primitives, and check round features."""
import os, runpy, math
import cadquery as cq
from cadquery import Solid, Vector as V, Wire

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, 'gen_parts_revB_copy.py')

_orig = dict(makeBox=Solid.makeBox, makeCylinder=Solid.makeCylinder, makeLoft=Solid.makeLoft, makePolygon=Wire.makePolygon)

def run_generator(k=1.0):
    """Execute the rev B generator with every primitive scaled uniformly by k about the origin. Returns PARTS list."""
    if abs(k - 1.0) > 1e-12:
        def makeBox(lx, ly, lz, pnt=None, dir=None):
            pnt = pnt if pnt is not None else V(0, 0, 0)
            return _orig['makeBox'](lx * k, ly * k, lz * k, V(pnt.x * k, pnt.y * k, pnt.z * k), dir) if dir is not None else _orig['makeBox'](lx * k, ly * k, lz * k, V(pnt.x * k, pnt.y * k, pnt.z * k))
        def makeCylinder(radius, height, pnt=None, dir=None, angleDegrees=360):
            pnt = pnt if pnt is not None else V(0, 0, 0)
            p2 = V(pnt.x * k, pnt.y * k, pnt.z * k)
            if dir is None:
                return _orig['makeCylinder'](radius * k, height * k, p2, None, angleDegrees)
            return _orig['makeCylinder'](radius * k, height * k, p2, dir, angleDegrees)
        def makePolygon(listOfVertices, close=False, forConstruction=False):
            return _orig['makePolygon']([V(v.x * k, v.y * k, v.z * k) for v in listOfVertices], close, forConstruction)
        Solid.makeBox = staticmethod(makeBox); Solid.makeCylinder = staticmethod(makeCylinder); Wire.makePolygon = staticmethod(makePolygon)
    try:
        g = runpy.run_path(GEN, run_name='gen')
    finally:
        Solid.makeBox = staticmethod(_orig['makeBox']); Solid.makeCylinder = staticmethod(_orig['makeCylinder']); Wire.makePolygon = staticmethod(_orig['makePolygon'])
    return g

def cyl_radius(f):
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    return BRepAdaptor_Surface(f.wrapped).Cylinder().Radius()

def round_features(shape):
    """Radii of circular edges and cylindrical faces (sorted), and counts of surface types."""
    from collections import Counter
    radii = []
    kinds = Counter()
    for f in shape.Faces():
        kinds[f.geomType()] += 1
        if f.geomType() == 'CYLINDER':
            radii.append(round(cyl_radius(f), 3))
    circ = sorted(round(e.radius(), 3) for e in shape.Edges() if e.geomType() == 'CIRCLE')
    return dict(surface_types=dict(kinds), cylinder_radii=sorted(radii), circle_edge_radii=circ)
