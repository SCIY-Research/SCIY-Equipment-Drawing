"""ZY科研 · 实验设备外形示意，独立建模，单位 mm。"""
from mechanical import box,cyl,join,sub,cylinder,X,Y,Z,hexagon,rotate,pi,one,scaled,revolution,array,check
names="""高速摄像机 camera 高速相机光学镜头
工业相机 cmos 机器视觉
环形补光灯 light LED光源
数据采集器 daq 采集卡多通道
数字示波器 scope 波形显示屏
台式直流电源 supply 电源模块
指针压力表 gauge 压力计
数显压力变送器 transmitter 压力传感器
插入式温度探头 probe 热电偶
法兰流量计 flowmeter 电磁流量仪表
手柄球阀 ballvalve 阀门
手轮截止阀 globe 阀门
卧式离心泵 pump 水泵
蠕动泵 peristaltic 软管泵
双缸隔膜泵 diaphragm 真空泵
散热筋电机 motor 驱动马达
电动搅拌器 stirrer 顶置搅拌机
直线气缸 actuator 气动缸
磁力搅拌台 hotplate 加热板
电子天平 balance 称量
微量离心机 centrifuge 离心分离
超声清洗槽 bath 清洗机
干燥箱 oven 烘箱恒温箱
涡旋混合器 vortex 振荡器
锥形瓶 flask 三角瓶
带座量筒 graduate 量具
螺口试剂瓶 bottle 储液瓶
双口储液罐 tank 罐体
双层试管架 rack 试管支架
光学升降台 stage 光学平台位移台""".splitlines()
BY_ID={}
for i,line in enumerate(names,49):
    name,k,t=line.split()
    c=f'P{i}'
    BY_ID[c]=dict(code=c,name=name,aliases='实验设备 '+t+' '+k,kind='lab_'+k,dims=dict(scale=1))
def front(x,y,z,r,l):return cylinder((x,y,z),Y,r,l)
def side(x,y,z,r,l):return cylinder((x,y,z),X,r,l)
def block(w,d,h,z=0):return box(-w/2,-d/2,z,w,d,h)
def screen(x,y,z,w,h):
    return join(box(x-w/2,y-4,z,w,5,h),box(x-w/2+4,y-6,z+4,w-8,2,h-8))
def knob(x,y,z,r=6):return join(front(x,y-6,z,r,7),front(x,y-10,z,r*.75,4))
def dial(x,y,z,r):
    s=join(front(x,y,z,r,20),front(x,y-4,z,r+2,5),front(x,y-6,z,r-3,2),front(x,y-9,z,3,3),box(x-1,y-8,z,2,2,r*.72))
    from math import sin,cos
    return join(s,*[front(x+r*.78*sin(j*pi/6),y-8,z+r*.78*cos(j*pi/6),1.3,2) for j in range(-4,5)])
def panel(w,d,h):
    return join(block(w,d,h-6,6),*[box(x-7,y-6,0,14,12,6) for x in [-w/2+15,w/2-15] for y in [-d/2+13,d/2-13]])
def pipe(r,l,z):
    return join(side(-l/2,0,z,r,l),*[side(x,0,z,2*r,7) for x in [-l/2,l/2-7]])
def drive(x,z,l):
    return join(side(x,0,z,25,l),side(x-5,0,z,30,6),side(x+l,0,z,27,12),*[side(x+5+j*8,0,z,29,3) for j in range(7)],box(x+20,-14,z+20,30,28,18))
def build(i):
    if i in (49,50):
        if i==50:return join(block(50,50,50),front(0,-34,25,20,10),front(0,-62,25,16,28),front(0,-67,25,19,5),front(0,-69,25,14,2),cyl(6,10,50,0,12))
        s=join(panel(108,110,90),front(0,-65,48,35,11),front(0,-85,48,28,20),front(0,-107,48,33,22),front(0,-122,48,30,15),front(0,-134,48,36,12),front(0,-136,48,29,2),box(-32,-12,90,64,22,5),box(-28,-10,95,56,18,4))
        for z in range(26,75,8):s=sub(s,box(50,-29,z,8,58,4))
        return join(s,*[front(x,-58,z,3,3) for x in [-45,45] for z in [16,80]])
    if i==51:return sub(join(cyl(50,12),cyl(46,3,12),box(45,-8,0,23,16,12)),cyl(28,17,-1))
    if i==52:
        s=join(panel(164,86,51),box(-77,-46,10,154,3,37))
        for x in range(-63,64,18):
            for z in [20,37]:s=join(s,sub(front(x,-56,z,6,11),front(x,-57,z,3,8)))
        return s
    if i==53:return join(panel(220,90,125),screen(-32,-45,17,137,98),*[knob(x,-45,z,8) for x in [56,86] for z in [54,79,104]],*[knob(x,-45,25) for x in [51,72,93]],box(-65,-9,125,10,18,17),box(55,-9,125,10,18,17),box(-65,-9,142,130,18,9))
    if i==54:return join(panel(118,150,105),screen(-16,-75,47,72,48),*[knob(40,-75,z,10) for z in [58,84]],*[knob(x,-75,23,7) for x in [-38,-10,18,42]])
    if i==55:return join(cyl(8,27),hexagon(13,11,12),dial(0,-10,63,39))
    if i==56:return join(cyl(7,35),hexagon(14,14,17),cyl(25,51,34),screen(0,-24,44,34,30),side(18,0,56,9,22),side(38,0,56,6,12))
    if i==57:return join(cyl(3,105),hexagon(13,13,105),cyl(11,28,118),cyl(8,12,146),cyl(6,5,158))
    if i==58:return join(pipe(17,152,34),side(-39,0,34,27,78),cyl(10,34,54),front(0,-19,111,29,38),screen(0,-19,99,39,25))
    if i==59:return join(pipe(12,120,24),side(-24,0,24,22,48),cyl(9,24,38),hexagon(13,9,51),box(-9,-7,60,90,14,6),box(33,-9,59,52,18,8))
    if i==60:
        from parts import make
        from cad_core import gp_Trsf,gp_Vec,BRepBuilderAPI_Transform
        tr=gp_Trsf();tr.SetTranslation(gp_Vec(0,0,93))
        wheel=make('wheel',dict(od=84,rim=4,hub=21,id=9,h=16,spoke=3))
        return join(pipe(16,140,32),cyl(29,42,11),cyl(31,8,53),cyl(16,15,61),cyl(5,36,76),BRepBuilderAPI_Transform(wheel,tr,True).Shape())
    if i==61:return join(block(187,94,10),box(-78,-21,10,35,42,13),side(-85,0,53,41,46),side(-114,0,53,16,29),side(-119,0,53,23,6),cyl(12,45,81,-63),cyl(20,6,126,-63),side(-40,0,53,14,28),drive(-16,53,83),box(0,-21,10,52,42,22))
    if i==62:return join(panel(120,92,92),front(-18,-63,49,35,18),front(-18,-76,49,30,13),front(-18,-81,49,7,5),*[front(x,-83,z,6,7) for x,z in [(-18,68),(-34,39),(-2,39)]],screen(38,-46,57,32,23),knob(37,-46,30,10))
    if i==63:return join(panel(152,86,38),*[cyl(26,47,38,x) for x in [-39,39]],*[cyl(30,9,85,x) for x in [-39,39]],*[cyl(8,15,94,x) for x in [-39,39]],side(-39,0,103,5,78),knob(0,-43,22,9))
    if i==64:return join(drive(-40,38,78),side(-77,0,38,9,34),box(-31,-24,6,58,48,17),block(80,77,6))
    if i==65:return join(block(126,94,7),cyl(6,220,7,0,34),box(-12,-10,164,24,52,16),box(-24,-47,140,48,46,65),screen(0,-47,168,37,25),knob(0,-47,153),cyl(10,13,127,0,-23),cyl(3,100,27,0,-23),box(-32,-26,23,64,6,13))
    if i==66:return join(block(54,54,14),cyl(24,94,14),block(54,54,14,108),cyl(13,7,122),cyl(8,48,129),*[cyl(3,94,14,x,y) for x in [-22,22] for y in [-22,22]],*[side(27,0,z,5,10) for z in [7,115]])
    if i==67:return join(panel(140,142,48),cyl(60,9,48),cyl(55,5,57),knob(-43,-71,26,11),knob(43,-71,26,11),screen(0,-71,15,48,22))
    if i==68:return join(panel(140,158,36),cyl(39,11,36,0,12),cyl(60,5,47,0,12),screen(-16,-79,10,79,21),knob(39,-79,21))
    if i==69:return join(panel(150,154,74),cyl(71,14,74),cyl(66,6,88),box(-19,-78,72,38,16,14),screen(-23,-77,20,75,32),knob(40,-77,35,12))
    if i==70:return join(sub(join(panel(170,114,93),block(180,124,7,93)),box(-75,-47,32,150,94,80)),screen(0,-57,32,71,34),knob(58,-57,48,11),knob(-58,-57,48,11))
    if i==71:return join(panel(180,135,185),box(-85,-76,13,122,150/10,165),screen(-26,-76,52,90,100),box(22,-84,56,9,9,72),screen(63,-67,123,40,42),knob(63,-67,98,10),*[box(46,-70,z,34,4,3) for z in range(25,70,8)])
    if i==72:return join(cyl(49,12),cyl(43,50,12),cyl(27,15,62),revolution([(77,0),(77,21),(93,30),(98,30),(98,23),(86,15),(86,0)]),knob(0,-42,37,12))
    if i==73:return revolution([(0,0),(0,43),(7,46),(90,17),(125,17),(125,20),(130,20),(130,14),(90,14),(6,43),(4,40),(4,0)])
    if i==74:return join(hexagon(35,7),revolution([(7,0),(7,19),(162,19),(162,21),(166,21),(166,16),(10,16),(10,0)]),*[box(-8,-20,z,16 if z%20==0 else 10,4,1) for z in range(20,151,10)])
    if i==75:return join(revolution([(0,0),(0,35),(6,39),(84,39),(103,19),(112,19),(112,0)]),cyl(24,20,112),*[rotate(box(22,-2,114,4,4,16),j*pi/10) for j in range(20)])
    if i==76:return join(cyl(58,126),cyl(63,8,126),cyl(61,6,134),*[cyl(11,18,140,x) for x in [-27,27]],*[cyl(16,5,158,x) for x in [-27,27]],front(0,-78,16,8,26))
    if i==77:
        s=join(block(150,65,6),*[box(x,-32.5,6,6,65,59) for x in [-75,69]],block(150,65,6,65))
        for x in range(-52,53,26):
            for y in [-15,15]:s=sub(s,cyl(10,10,63,x,y))
        return s
    if i==78:
        s=join(block(130,100,10),block(86,68,16,10),block(106,86,10,26),side(40,0,18,6,38),side(68,0,18,12,25))
        for x in [-40,0,40]:
            for y in [-30,0,30]:s=sub(s,cyl(4,10,28,x,y))
        return s
def params(k,d):
    check(set(d)=={'scale'} and .1<=d['scale']<=10,'仅支持等比例外形缩放')
    return int(next(c for c,r in BY_ID.items() if r['kind']==k)[1:])
def make(k,d):return scaled(one(build(params(k,d))),d['scale'])
def ports(k,d):
    params(k,d)
    return {'base':dict(point=[0,0,0],outward=[0,0,-1],role='datum')}
