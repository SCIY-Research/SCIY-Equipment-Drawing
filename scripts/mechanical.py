"""Independent illustrative profiles. Local Z, dimensions in mm."""
from cad_core import *
from parts import sub,Z,X,Y,BRepPrimAPI_MakeBox
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from math import sin,cos,pi
labels="""六角头螺栓 bolt 螺丝
内六角圆柱头螺钉 socket 紧固
六角螺母 nut 螺帽
开槽圆螺母 locknut 锁紧
带孔销轴 pin 铰接
双头台阶轴 shaft 传动轴
键槽轴 keyed 平键
开口夹紧环 clamp 轴环
轴承外圈 race 滚道
四孔菱形轴承座 housing 支座
直齿轮 gear 齿轮
双槽带轮 pulley 皮带轮
法兰半联轴器 coupling 传动
槽轮 sheave 绳轮
偏心凸轮 cam 从动
直齿齿条 rack 齿轮
沉孔导轨 rail 直线
燕尾滑块 slide 导向
双孔导向座 guide 光轴
叉形接头 clevis 铰链
长圆孔连杆 link 槽杆
加筋角座 bracket L型支撑
槽形型材 channel 槽钢
工字型材 beam 工字钢
方形空心型材 square 方管
多孔工作台 table 安装板
方形视窗压框 frame 方形法兰
带颈漏斗 funnel 实验容器
六叶平桨 impeller 搅拌叶轮
环形密封圈 oring O形圈
迷宫密封套 labyrinth 防尘
散热器底座 sink 散热片""".splitlines()
heights=[40,35,12,12,50,100,80,18,20,22,16,32,35,24,14,12,14,24,38,48,10,50,88,88,90,10,9,76,32,6,32,32]
BY_ID={}
for i,(line,h) in enumerate(zip(labels,heights),17):
    name,k,t=line.split()
    c=f'P{i:02d}'
    BY_ID[c]=dict(code=c,name=name,aliases=t+' '+k,kind='mech_'+k,dims=dict(h=h))
def cyl(r,h,z=0,x=0,y=0):return cylinder((x,y,z),Z,r,h)
def box(x,y,z,a,b,h):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),a,b,h).Shape()
def poly(points,h,z=0):
    p=BRepBuilderAPI_MakePolygon()
    for x,y in points:p.Add(gp_Pnt(x,y,z))
    p.Close()
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Vec(0,0,h)).Shape()
def polar(a,r):return r*cos(a),r*sin(a)
def hexagon(r,h,z=0):return poly([polar(i*pi/3,r) for i in range(6)],h,z)
def array(s,n,r,b,h):
    for i in range(n):s=sub(s,cyl(b,h+2,-1,*polar(2*pi*i/n,r)))
    return s
def rotate(s,a):
    m=gp_Trsf()
    m.SetRotation(gp_Ax1(gp_Pnt(),gp_Dir(*Z)),a)
    return BRepBuilderAPI_Transform(s,m,True).Shape()
def raw(i,h):
    if i==17:return join(hexagon(12,8,32),cyl(6,32))
    if i==18:return sub(join(cyl(5,25),cyl(9,10,25)),hexagon(4.7,6,30))
    if i==19:return sub(hexagon(13,h),cyl(6,14,-1))
    if i==20:
        s=sub(cyl(24,h),cyl(14,14,-1))
        for j in range(6):s=sub(s,rotate(box(20,-3,-1,6,6,14),j*pi/3))
        return s
    if i==21:return sub(join(cyl(8,44),cyl(13,6,44)),cylinder((-10,0,6),X,2,20))
    if i==22:return revolution([(0,0),(0,9),(18,9),(18,13),(40,13),(40,20),(60,20),(60,13),(82,13),(82,9),(100,9),(100,0)])
    if i==23:return sub(cyl(14,h),box(10,-4,24,6,8,58))
    if i==24:
        s=sub(sub(cyl(25,h),cyl(14,20,-1)),box(12,-1.5,-1,16,3,20))
        return sub(s,cylinder((19,-30,9),Y,2.5,60))
    if i==25:return sub(sub(cyl(32,h),cyl(24,22,-1)),BRepPrimAPI_MakeTorus(axis((0,0,10),Z),22,5).Shape())
    if i==26:
        p=[(48,0),(0,48),(-48,0),(0,-48)]
        s=join(poly(p,9),cyl(27,22))
        return array(sub(s,cyl(16,24,-1)),4,36,4,9)
    if i==27:
        a=2*pi/24
        pts=[polar(a*(j+t),r) for j in range(24) for t,r in [(-.34,43),(-.16,51),(.16,51),(.34,43)]]
        s=array(sub(poly(pts,h),cyl(11,18,-1)),6,29,8,16)
        return sub(s,box(9,-3,-1,5,6,18))
    if i==28:return revolution([(0,9),(0,30),(3,30),(6,22),(10,22),(13,30),(19,30),(22,22),(26,22),(29,30),(32,30),(32,9)])
    if i==29:return array(revolution([(0,10),(0,38),(10,38),(10,21),(15,17),(35,17),(35,10)]),6,30,3.5,10)
    if i==30:return array(sub(sub(cyl(40,h),cyl(8,26,-1)),BRepPrimAPI_MakeTorus(axis((0,0,12),Z),41,8).Shape()),6,22,6,24)
    if i==31:return sub(cyl(32,h),cyl(8,16,-1,16))
    if i==32:return poly([(-60,-10),(60,-10),(60,3)]+[(55-j*10+x,y) for j in range(12) for x,y in [(3,3),(1.6,10),(-1.6,10),(-3,3)]]+[(-60,3)],h)
    if i==33:
        s=box(-65,-10,0,130,20,h)
        for x in [-50,0,50]:s=sub(sub(s,cyl(3,16,-1,x)),cyl(5,7,8,x))
        return s
    if i==34:return poly([(-32,-21),(32,-21),(32,21),(10,21),(17,5),(-17,5),(-10,21),(-32,21)],h)
    if i==35:
        s=box(-40,-16,0,80,32,h)
        for x in [-23,23]:s=sub(s,cyl(10,40,-1,x))
        return s
    if i==36:return sub(sub(box(-18,-13,0,36,26,h),box(-10,-14,14,20,28,36)),cylinder((-20,0,35),X,6,40))
    if i==37:
        s=join(box(-38,-13,0,76,26,h),cyl(13,h,0,-38),cyl(13,h,0,38))
        return sub(sub(s,cyl(6,12,-1,-38)),join(box(4,-5,-1,34,10,12),cyl(5,12,-1,4),cyl(5,12,-1,38)))
    if i==38:
        p=BRepBuilderAPI_MakePolygon()
        for v in [(-3,-22,6),(-3,24,6),(-3,-22,48)]:p.Add(gp_Pnt(*v))
        p.Close()
        s=join(box(-36,-30,0,72,60,7),box(-36,-30,7,72,9,43),BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Vec(6,0,0)).Shape())
        for x in [-23,23]:s=sub(sub(s,cyl(5,10,-1,x,12)),cylinder((x,-32,32),Y,5,14))
        return s
    if i==39:return sub(box(-25,-15,0,50,30,h),box(-20,-10,-1,40,28,h+2))
    if i==40:return poly([(-20,-25),(20,-25),(20,-20),(3,-20),(3,20),(20,20),(20,25),(-20,25),(-20,20),(-3,20),(-3,-20),(-20,-20)],h)
    if i==41:return sub(box(-20,-20,0,40,40,h),box(-16,-16,-1,32,32,h+2))
    if i==42:
        s=box(-60,-40,0,120,80,h)
        for x in range(-48,49,24):
            for y in [-26,0,26]:s=sub(s,cyl(4,12,-1,x,y))
        return s
    if i==43:
        s=sub(box(-45,-45,0,90,90,h),box(-30,-30,-1,60,60,11))
        for x in [-37,0,37]:
            for y in [-37,0,37]:
                if x or y:s=sub(s,cyl(3.5,11,-1,x,y))
        return s
    if i==44:return revolution([(0,6),(0,9),(31,9),(70,45),(76,45),(76,42),(71,42),(32,6)])
    if i==45:return sub(join(cyl(14,h),*[rotate(box(10,-2,5,42,4,22),j*pi/3) for j in range(6)]),cyl(7,34,-1))
    if i==46:return BRepPrimAPI_MakeTorus(axis((0,0,3),Z),24,3).Shape()
    if i==47:return revolution([(0,13)]+[(j*8+a,b) for j in range(4) for a,b in [(0,26),(3,26),(3,19),(7,19),(7,26)]]+[(32,26),(32,13)])
    if i==48:return join(box(-42,-30,0,84,60,6),*[box(x,-30,6,3,60,26) for x in range(-38,39,9)])
def params(k,d):
    row=next(r for r in BY_ID.values() if r['kind']==k)
    h=row['dims']['h']
    check(set(d)=={'h'} and .1<=d['h']/h<=10,'仅支持按 Z 向总高等比例缩放 0.1 至 10 倍')
    return int(row['code'][1:]),h,d['h']/h
def make(k,d):
    i,h,t=params(k,d)
    s=scaled(one(raw(i,h)),t)
    check(abs(bounds(s)[1,2]-d['h'])<1e-5,'高度不符')
    return s
def ports(k,d):
    params(k,d)
    return {n:dict(point=[0,0,z],outward=[0,0,a],role='datum') for n,z,a in [('base',0,-1),('top',d['h'],1)]}
