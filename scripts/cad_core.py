"""本地示意实验的 OCCT 输出、回读、测量。Python 3.13 + cadquery-ocp-novtk。"""
from pathlib import Path
import os
import sys
import math
import json
from itertools import combinations
import numpy as np

ROOT = Path(__file__).resolve().parent
from OCP.gp import gp_Ax1, gp_Ax2, gp_Pnt, gp_Dir, gp_Trsf, gp_Vec
from OCP.TopoDS import TopoDS
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.BRep import BRep_Tool
from OCP.BRepPrimAPI import (BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeTorus,
                              BRepPrimAPI_MakeRevol, BRepPrimAPI_MakeCone)
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace,
                                 BRepBuilderAPI_Transform)
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as ES
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool as ST, XCAFDoc_ColorGen
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.Interface import Interface_Static

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))

def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")

def check(ok, message):
    if not ok:
        raise ValueError(message)

def axis(at, direction):
    return gp_Ax2(gp_Pnt(*at), gp_Dir(*direction))

def cylinder(at, direction, radius, length):
    return BRepPrimAPI_MakeCylinder(axis(at, direction), radius, length).Shape()

def revolution(profile, along_x=False):
    """剖面点按 (轴向坐标，半径) 排列，只需描一侧的母线。"""
    poly = BRepBuilderAPI_MakePolygon()
    for z, r in profile:
        poly.Add(gp_Pnt(z,0,r) if along_x else gp_Pnt(r,0,z))
    poly.Close()
    face = BRepBuilderAPI_MakeFace(poly.Wire()).Face()
    a = gp_Ax1(gp_Pnt(0,0,0),gp_Dir(1,0,0) if along_x else gp_Dir(0,0,1))
    return BRepPrimAPI_MakeRevol(face, a, 2*math.pi, True).Shape()

def elements(shape, kind):
    it = TopExp_Explorer(shape,kind)
    while it.More():
        yield it.Current()
        it.Next()

def boolean(op, a, b):
    c = op(a,b)
    check(c.IsDone(), "布尔运算失败")
    return c.Shape()

def join(*parts):
    model=parts[0]
    for s in parts[1:]:
        model=boolean(BRepAlgoAPI_Fuse, model, s)
    return one(model)

def one(shape):
    solids=list(elements(shape, TopAbs_SOLID))
    check(len(solids)==1 and BRepCheck_Analyzer(shape).IsValid(), f"预期一个有效实体，实际 {len(solids)}")
    return TopoDS.Solid_s(solids[0])

def volume(s):
    g=GProp_GProps()
    BRepGProp.VolumeProperties_s(s,g,True)
    return g.Mass()

def bounds(s):
    b=Bnd_Box()
    BRepBndLib.AddOptimal_s(s,b,False,False)
    return np.array(b.Get()).reshape(2,3)

def overall(parts):
    b=np.array([bounds(v) for v in parts.values()])
    return (b[:,1,:].max(0) - b[:,0,:].min(0)).round(6).tolist()

def transform(R,t):
    m=gp_Trsf()
    m.SetValues(*np.column_stack((R,t)).flatten())
    return TopLoc_Location(m)

def scaled(shape, scale):
    if scale==1:
        return one(shape)
    m=gp_Trsf()
    m.SetScale(gp_Pnt(0,0,0),scale)
    return one(BRepBuilderAPI_Transform(shape,m,True).Shape())

def doc_tools():
    doc=TDocStd_Document(ES("XmlXCAF"))
    return doc,XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()),XCAFDoc_DocumentTool.ColorTool_s(doc.Main())

def label_name(l):
    att=TDataStd_Name()
    return att.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),att) else ""

def write_step(path, title, defs, placements, colors):
    """同图号共用一份形状，通过装配变换放置。单件不额外套一个装配层。"""
    doc,st,ct=doc_tools()
    root=st.NewShape() if placements else None
    if root is not None:
        TDataStd_Name.Set_s(root,ES(title))
    labels={}
    for name,part in defs.items():
        label=st.AddShape(part,False)
        TDataStd_Name.Set_s(label,ES(name))
        ct.SetColor(label, Quantity_Color(*colors[name],Quantity_TOC_RGB), XCAFDoc_ColorGen)
        labels[name]=label
    for id_,(kind,R,t) in placements.items():
        loc=transform(R,t)
        child=st.AddComponent(root,labels[kind],loc)
        TDataStd_Name.Set_s(child, ES(id_))
    st.UpdateAssemblies()
    w=STEPCAFControl_Writer()
    w.SetNameMode(True)
    w.SetColorMode(True)
    Interface_Static.SetCVal_s("write.step.schema","AP214IS")
    Interface_Static.SetCVal_s("write.step.unit","MM")
    check(w.Transfer(doc, STEPControl_AsIs),"STEP 转换失败")
    check(w.Write(str(path))==IFSelect_RetDone,"STEP 写入失败")

def read_step(path):
    doc,st,ct=doc_tools()
    r=STEPCAFControl_Reader()
    r.SetNameMode(True)
    check(r.ReadFile(str(path))==IFSelect_RetDone and r.Transfer(doc),"STEP 回读失败")
    roots=TDF_LabelSequence()
    st.GetFreeShapes(roots)
    check(roots.Length()==1,"根装配数量错误")
    root=roots.Value(1)
    children=TDF_LabelSequence()
    ST.GetComponents_s(root, children)
    parts={}
    definitions={}
    if children.Length()==0:
        name=label_name(root)
        return {name:one(ST.GetShape_s(root))},{name:name}
    for idx in range(1,children.Length()+1):
        c=children.Value(idx)
        ref=TDF_Label()
        ST.GetReferredShape_s(c,ref)
        token=label_name(c)
        check(token not in parts, "回读实例重名 "+token)
        parts[token]=one(ST.GetShape_s(c))
        definitions[token]=label_name(ref)
    return parts, definitions

def check_roundtrip(original, reread):
    check(set(original)==set(reread),f"实例名有变更 {list(reread)}")
    err=0.0
    dv=0.0
    for i,s in original.items():
        err=max(err,float(np.abs(bounds(s)-bounds(reread[i])).max()))
        v=volume(s)
        check(v>0,"实体体积非正")
        dv=max(dv,abs(volume(reread[i])/v-1))
    check(err<1e-5 and dv<1e-5,"回读后包围盒或体积发生变化")
    return {"max_bbox_delta_mm":err,"max_relative_volume_delta":dv,"spans_xyz_mm":overall(reread)}

def interference(parts):
    rows=[]
    for a,b in combinations(parts,2):
        s=boolean(BRepAlgoAPI_Common, parts[a], parts[b])
        v=sum(abs(volume(body)) for body in elements(s,TopAbs_SOLID))
        rows.append({"pair":[a,b],"common_volume_mm3":v})
    return rows

def mesh(shape):
    """仅供可视化。STEP 中的曲面和实体不经过三角化。"""
    job=BRepMesh_IncrementalMesh(shape,0.065,False,0.17,False)
    job.Perform()
    check(job.IsDone(),"预览网格失败")
    xyz=[]
    ind=[]
    for f in elements(shape,TopAbs_FACE):
        face=TopoDS.Face_s(f)
        loc=TopLoc_Location()
        tri=BRep_Tool.Triangulation_s(face,loc)
        check(tri is not None,"未剖分的面")
        m=loc.Transformation()
        i0=len(xyz)-1
        for j in range(1,tri.NbNodes()+1):
            xyz.append(tri.Node(j).Transformed(m).Coord())
        for j in range(1,tri.NbTriangles()+1):
            a,b,c=tri.Triangle(j).Get()
            if face.Orientation()==TopAbs_REVERSED:
                b,c=c,b
            ind.append([a+i0,b+i0,c+i0])
    return np.array(xyz),np.array(ind)
