"""SCIY 通用设备部件。所有默认数值均为示意，按局部坐标系构造，长度单位 mm。"""
from cad_core import (check,cylinder,revolution,join,one,boolean,axis,BRepAlgoAPI_Cut,
                      BRepPrimAPI_MakeTorus,gp_Pnt)
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
import math

Z=(0.,0.,1.)
X=(1.,0.,0.)
Y=(0.,1.,0.)
# 编号、名称、检索词、几何类型、可修改的净尺寸
ITEMS=[
 ('P01','透明观察管','管道 直管 玻璃筒','tube',dict(od=54,id=44,h=120)),
 ('P02','平面密封环','垫片 平垫 环形密封','ring',dict(od=54,id=44,h=2)),
 ('P03','六孔法兰','法兰盘 压环 孔阵列','flange',dict(od=90,id=44,h=10,pcd=72,n=6,hole=7)),
 ('P04','锥形过渡接头','变径管 接口 管嘴','cone',dict(od=54,id=44,tip=30,bore=20,h=36,land=7)),
 ('P05','连接拉杆','杆件 导向杆','rod',dict(od=6,h=156)),
 ('P06','拉杆定位套','环套 定位环','ring',dict(od=12,id=6,h=6)),
 ('P07','法兰盲板','端盖 六孔封板','flange',dict(od=90,id=0,h=10,pcd=72,n=6,hole=7)),
 ('P08','带肩轴套','滑套 衬套','shoulder',dict(od=32,id=16,tip=24,h=26,land=6)),
 ('P09','圆形观察窗','视窗 镜片 光学片','disk',dict(od=54,h=5)),
 ('P10','双凸缘管嘴','接头 宝塔管嘴','nipple',dict(od=20,id=12,h=46,lip=25)),
 ('P11','四孔安装底板','支架 基板 矩形板','plate',dict(x=140,y=86,h=9,px=112,py=58,hole=8)),
 ('P12','圆底支撑立柱','支座 支架 立杆','stand',dict(od=70,tip=20,h=125,land=9,pcd=48,n=4,hole=6)),
 ('P13','开口圆筒','容器 杯体 储液筒','cup',dict(od=80,id=72,h=104,floor=7,lip=88)),
 ('P14','等径三通','分流管 T形管','tee',dict(od=28,id=22,h=90,arm=45)),
 ('P15','四辐手轮','旋钮 调节轮 阀门','wheel',dict(od=84,rim=4,hub=21,id=9,h=16,spoke=3)),
 ('P16','直角弯管','弯头 90度弯管','elbow',dict(od=28,id=22,radius=48)),
]
BY_ID={code:dict(code=code,name=name,aliases=alias,kind=kind,dims=dim) for code,name,alias,kind,dim in ITEMS}

def sub(a,b):
    return boolean(BRepAlgoAPI_Cut,a,b)

def holes(s,d,h):
    n=d["n"]
    p,b=d["pcd"],d["hole"]
    check(isinstance(n,int) and 3<=n<=48 and d.get("id",d.get('tip',0))<p-b and
          p+b<d["od"] and p*math.sin(math.pi/n)>b,"孔列越界或重叠")
    for i in range(n):
        theta=2*math.pi*i/n
        s=sub(s,cylinder((p/2*math.cos(theta),p/2*math.sin(theta),-1),Z,b/2,h+2))
    return s

def make(kind,d):
    schema=next((dim for _,_,_,k,dim in ITEMS if k==kind),None)
    check(schema is not None and set(d)==set(schema),"几何参数不完整或未知")
    check(all(type(v) in (int,float) and math.isfinite(v) and
        (0<v<=10000 or (k=='id' and kind=='flange' and v==0)) for k,v in d.items()),"尺寸非法")
    R=d.get("od",2)/2
    r=d.get("id",0)/2
    h=d.get('h',0)
    check(R>r,"外径须大于内径")
    if kind in ('tube','ring','flange','disk','rod'):
        s=cylinder((0,0,0),Z,R,h)
        if r:s=sub(s,cylinder((0,0,-1),Z,r,h+2))
        if kind=='flange':s=holes(s,d,h)
    elif kind=='cone':
        t,b,a=d["tip"]/2,d["bore"]/2,d["land"]
        check(r>b and R>t>b and h>2*a,"变径接头尺寸不成立")
        s=revolution([(0,r),(0,R),(a,R),(h-a,t),(h,t),(h,b),(h-a,b),(a,r)])
    elif kind=='shoulder':
        t,a=d['tip']/2,d['land']
        check(R>t>r and h>a,"轴肩尺寸错误")
        s=revolution([(0,r),(0,R),(a,R),(a,t),(h,t),(h,r)])
    elif kind=='nipple':
        t=d['lip']/2
        check(t>R,"凸缘太小")
        s=revolution([(0,r),(0,R),(.3*h,R),(.3*h,t),(.44*h,R),(.63*h,R),(.63*h,t),(.77*h,R),(h,R),(h,r)])
    elif kind=='plate':
        x,y,u,v,b=(d[n] for n in ('x','y','px','py','hole'))
        check(x>u+b and y>v+b and min(u,v)>b,"孔距越界")
        s=BRepPrimAPI_MakeBox(gp_Pnt(-x/2,-y/2,0),x,y,h).Shape()
        for i in (-1,1):
            for j in (-1,1):
                s=sub(s,cylinder((i*u/2,j*v/2,-1),Z,b/2,h+2))
    elif kind=='stand':
        a=d['land']
        t=d['tip']/2
        check(a<h and t<R,"立柱尺寸错误")
        s=holes(revolution([(0,0),(0,R),(a,R),(a,t),(h,t),(h,0)]),d,a)
    elif kind=='cup':
        a,t=d['floor'],d['lip']/2
        check(a<h*.8 and t>R,"筒口或筒底不符")
        s=revolution([(0,0),(0,R),(.94*h,R),(.94*h,t),(h,t),(h,r),(a,r),(a,0)])
    elif kind=='tee':
        a=d['arm']
        check(a>R and h>2*R,"支管过短")
        s=join(cylinder((0,0,0),Z,R,h),cylinder((0,0,h/2),X,R,a))
        s=sub(s,cylinder((0,0,-1),Z,r,h+2))
        s=sub(s,cylinder((0,0,h/2),X,r,a+1))
    elif kind=='wheel':
        a,b,c=d["rim"],d["hub"]/2,d["spoke"]
        check(r<b<R-2*a and c<a and h>2*c,"手轮尺寸错误")
        s=join(cylinder((0,0,0),Z,b,h),cylinder((-R+a,0,h/2),X,c,2*(R-a)),
            cylinder((0,-R+a,h/2),Y,c,2*(R-a)),BRepPrimAPI_MakeTorus(axis((0,0,h/2),Z),R-a,a).Shape())
        s=sub(s,cylinder((0,0,-1),Z,r,h+2))
    elif kind=='elbow':
        a=d["radius"]
        check(a>R,"弯曲半径过小")
        def bend(rad):
            return BRepPrimAPI_MakeTorus(axis((0,0,0),Z),a,rad,math.pi/2).Shape()
        s=sub(bend(R),bend(r))
    else: raise ValueError("尚无模板")
    return one(s)

def ports(kind,d):
    def end(p,n,bore,outer):
        return {"point":p,"outward":n,"bore":bore,"outer":outer}
    if kind=='elbow':
        a=d['radius']
        return {"a":end([a,0,0],[0,-1,0],d["id"],d["od"]),"b":end([0,a,0],[-1,0,0],d["id"],d["od"])}
    if kind=='plate':
        return {"mount":{"point":[0,0,0],"outward":[0,0,-1],"grid":[d['px'],d['py']],"hole":d['hole']}}
    if kind=='wheel':return {"shaft":end([0,0,0],[0,0,-1],d['id'],d['hub'])}
    if kind=='cup':return {"mouth":end([0,0,d['h']],[0,0,1],d['id'],d['lip'])}
    ret={'a':end([0,0,0],[0,0,-1],d.get('id',0),d['od']),
         'b':end([0,0,d['h']],[0,0,1],d.get('bore',d.get('id',0)),d.get('tip',d['od']))}
    if kind=='tee':ret["branch"]=end([d["arm"],0,d["h"]/2],[1,0,0],d["id"],d["od"])
    if 'pcd' in d:
        for side in (['a','b'] if kind=='flange' else ['a']):
            ret[side]['pattern']={k:d[k] for k in ('n','pcd','hole')}
            ret[side]['phase_deg']=0
    return ret
