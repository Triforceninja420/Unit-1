from OCP.STEPControl import STEPControl_Reader
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
import os
def load(f):
    rd=STEPControl_Reader(); rd.ReadFile(f); rd.TransferRoots(); return rd.OneShape()
def bbox(s):
    b=Bnd_Box(); BRepBndLib.Add_s(s,b,True); return [round(x,2) for x in b.Get()]
def vol(s):
    g=GProp_GProps(); BRepGProp.VolumeProperties_s(s,g); return g.Mass()
def cyls(s):
    out=[]; e=TopExp_Explorer(s,TopAbs_FACE)
    while e.More():
        a=BRepAdaptor_Surface(TopoDS.Face_s(e.Current()))
        if a.GetType()==GeomAbs_Cylinder:
            c=a.Cylinder(); l=c.Location(); d=c.Axis().Direction()
            out.append((round(c.Radius(),3),(round(l.X(),2),round(l.Y(),2),round(l.Z(),2)),(round(d.X(),2),round(d.Y(),2),round(d.Z(),2))))
        e.Next()
    return out
def nsolids(s):
    n=0; e=TopExp_Explorer(s,TopAbs_SOLID)
    while e.More(): n+=1; e.Next()
    return n
