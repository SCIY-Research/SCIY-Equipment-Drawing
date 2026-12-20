"""从 STEP 回读的实体算消隐线，不用截图描边。仅 SVG 预览对曲线离散采样。"""
from cad_core import *
from OCP.HLRBRep import HLRBRep_Algo,HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.BRepLib import BRepLib
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.gp import gp_Ax2
import xml.etree.ElementTree as ET
from html import escape
VIEW={"iso":((.65,-1,.69),(1,.65,0)),"front":((0,-1,0),(1,0,0)),"top":((0,0,1),(1,0,0))}
def draw(shapes,path,title,view='iso'):
    a=HLRBRep_Algo()
    for s in shapes.values(): a.Add(s)
    eye,right=VIEW[view]
    proj=gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*eye),gp_Dir(*right))
    a.Projector(HLRAlgo_Projector(proj))
    a.Update()
    a.Hide()
    h=HLRBRep_HLRToShape(a)
    lines=[]
    span=max(overall(shapes))
    for family in [h.VCompound(),h.OutLineVCompound(),h.Rg1LineVCompound()]:
        if family.IsNull(): continue
        BRepLib.BuildCurves3d_s(family)
        for edge in elements(family,TopAbs_EDGE):
            c=BRepAdaptor_Curve(TopoDS.Edge_s(edge))
            sample=GCPnts_QuasiUniformDeflection(c,max(.001,span*.00012))
            check(sample.IsDone(),"可见边离散失败")
            pts=[]
            for i in range(1,sample.NbPoints()+1):
                p=sample.Value(i)
                pt=(round(p.X(),5),round(-p.Y(),5))
                if not pts or pts[-1]!=pt: pts.append(pt)
            if len(pts)>1:lines.append(pts)
    check(lines,"投影为空")
    xy=np.array([p for ln in lines for p in ln])
    lo=xy.min(0)
    w,y=xy.max(0)-lo
    unit=max(w,y)
    pad=unit*.055
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{round(1280*(w+pad*2)/unit)}" height="{round(1280*(y+pad*2)/unit)}" viewBox="{lo[0]-pad:.5f} {lo[1]-pad:.5f} {w+2*pad:.5f} {y+2*pad:.5f}">',
        f'<title>{escape(title)} · {view} · 示意</title>',
        f'<g id="LINEART" fill="none" stroke="#173d53" stroke-linecap="round" stroke-linejoin="round" stroke-width="{unit*(.003 if len(shapes)==1 else .0019):.6f}">']
    for i,ln in enumerate(lines):
        data='M'+'L'.join(f'{x:g},{y:g}' for x,y in ln)
        svg.append(f'<path id="e{i}" d="{data}"/>')
    svg.extend(['</g>','</svg>'])
    Path(path).write_text('\n'.join(svg),encoding='utf-8')
    root=ET.parse(path).getroot()
    check(not any(t.tag.endswith('image') for t in root.iter()) and
          len(root.findall('.//{*}path'))==len(lines),"矢量检查失败")
    return len(lines)
