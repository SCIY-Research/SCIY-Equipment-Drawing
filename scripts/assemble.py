"""按基准装配。assembly.json 支持任意登记零件。sample() 中的穿孔拉杆是本项目示意布局。"""
from sciy import ROOT,LIB,fetch,require,read,put,sha,ensure
from cad_core import *
from views import draw
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from pathlib import Path
import json, math, argparse, re
import numpy as np

def sample(length=120):
    """生成单个观察管示例。变型时只补做未命中的管、杆规格。"""
    bore,hit1=ensure("P01",{'h':length})
    gas=fetch('P02')['dims']
    flange=fetch("P03")['dims']
    nozzle=fetch('P04')['dims']
    collar=fetch("P06")['dims']
    rod,hit2=ensure("P05",{'h':length+2*(flange['h']+gas['h']+collar['h'])})
    require(rod['dims']['od']<flange['hole']<collar['od'] and
        collar['id']==rod['dims']['od'] and flange['pcd']+collar['od']<=flange['od'] and
        flange['pcd']-collar["od"]>max(bore["dims"]["od"],gas['od'],nozzle['od']),"杆、孔或止套规格冲突")
    parts=[dict(id='tube',code=bore['code'],axis='+X',xyz=[-length/2,0,0])]
    extra=[]
    for side,ax,port in [('L','-X','a'),('R','+X','b')]:
        for name,code,to in [('seal','P02','tube.'+port),('flange','P03','seal'+side+'.b'),('adapter','P04','flange'+side+'.b')]:
            parts.append(dict(id=name+side,code=code,axis=ax,mate=[to,'a']))
        for i in range(flange['n']):
            a=2*math.pi*i/flange['n']
            r=flange['pcd']/2
            parts.append(dict(id=f'stop{side}{i+1}',code='P06',axis=ax,mate=['flange'+side+'.b','a'],
                              offset=[0,r*math.cos(a),r*math.sin(a)],mode='hole-seat'))
    for i in range(1,flange["n"]+1):
        parts.append(dict(id=f'rod{i}',code=rod['code'],axis='+X',mate=[f'stopL{i}.b','a'],mode="shaft"))
        extra.append(dict(a=f'stopR{i}.b',b=f'rod{i}.b',mode='shaft'))
    return {"name":"双法兰观察管段","note":"示意装配，拉杆与套环为简化外形，未建紧固螺纹，不作加工或使用依据。","parts":parts,"close":extra}

def rotation(axis,roll):
    z=np.array({'+X':[1,0,0],'-X':[-1,0,0],'+Y':[0,1,0],'-Y':[0,-1,0],'+Z':[0,0,1],'-Z':[0,0,-1]}[axis],float)
    x=np.array([0.,1.,0.]) if abs(z[0])>.9 else np.array([1.,0.,0.])
    y=np.cross(z,x)
    a=math.radians(roll)
    return np.column_stack((x*math.cos(a)+y*math.sin(a),y*math.cos(a)-x*math.sin(a),z))

def pose(spec):
    rows={}; refs={}; mates=[]; defs={}; ids=set()
    def checkpair(a,b,mode,off):
        u,v=refs[a],refs[b]
        p,n,l=u[:3];q,m,r=v[:3]
        require(mode in ['face','shaft','hole-seat','surface'],'接合类型错误')
        require(np.linalg.norm(p+off-q)<1e-6,"接点错开 "+a+' '+b)
        if mode=="shaft":
            require(abs(abs(float(n@m))-1)<1e-8 and 0<r['outer']<=l['bore'],"轴套不匹配")
        else:
            require(np.linalg.norm(n+m)<1e-7,'端面方向错误')
        if mode=="face":
            require(abs(l['bore']-r['bore'])<1e-6 and min(l['outer'],r['outer'])>l['bore'],"通径不匹配")
            if 'pattern' in l and 'pattern' in r:
                require(l['pattern']==r['pattern'],"孔阵列不匹配")
                ang=math.acos(np.clip(float(u[3]@v[3]),-1,1))*l['pattern']['n']
                require(abs(math.cos(ang)-1)<1e-8,"孔系相位不匹配")
        if mode=='hole-seat':
            pat=l['pattern']
            require(abs(n@off)<1e-6 and abs(2*np.linalg.norm(off)-pat['pcd'])<1e-6 and
                  abs(math.cos(math.acos(float(np.clip((u[3]@off)/np.linalg.norm(off),-1,1)))*pat['n'])-1)<1e-6
                  and r['outer']>pat['hole'],'未对准孔系')
        mates.append((a,b,mode))
    for j,item in enumerate(spec['parts']):
        i=item['id'];code=item['code']
        require(re.fullmatch(r'[a-zA-Z][a-zA-Z0-9_-]*',i) and i not in ids,"实例编号无效或重复")
        ids.add(i)
        if code not in defs:defs[code]=fetch(code)
        ports=defs[code]["ports"]
        R=rotation(item.get("axis","+Z"),item.get("roll",0))
        if j==0:t=np.array(item["xyz"],float)
        else:
            dest,sock=item['mate']
            off=np.array(item.get('offset',[0,0,0]),float)
            t=refs[dest][0]+off-R@ports[sock]['point']
        require(t.shape==(3,) and np.isfinite(t).all(),"位置无效")
        rows[i]=(code,R,t)
        for k,point in ports.items():
            refs[i+'.'+k]=(R@point['point']+t,R@point["outward"],point,R[:,0])
        if j:checkpair(dest,i+'.'+sock,item.get('mode','face'),off)
    for e in spec.get('close',[]):checkpair(e['a'],e['b'],e['mode'],np.zeros(3))
    return rows,defs,mates

def build(spec,out,mode):
    rows,defs,mates=pose(spec)
    require(not out.exists(),"输出目录已存在，请另存")
    local={}
    for k,row in defs.items():
        p,_=read_step(LIB/k/'part.step')
        require(list(p)==[k] and abs(volume(p[k])-row['audit']['volume_mm3'])<.001,'实体与档案不符')
        local[k]=p[k]
    original={i:local[k].Moved(transform(r,t)) for i,(k,r,t) in rows.items()}
    out.parent.mkdir(parents=True,exist_ok=True)
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(dir=out.parent,prefix="check_") as staging:
        dst=Path(staging)
        colors={k:{'P01':(.25,.56,.69),'P02':(.09,.28,.32),'P03':(.27,.44,.59),
                   'P04':(.46,.60,.66),'P05':(.31,.38,.46),'P06':(.75,.49,.18)}.get(k[:3],(.43,.62,.68)) for k in defs}
        file=dst/'assembly.step'
        write_step(file,'SCIY-ASSEMBLY',local,rows,colors)
        sh,names=read_step(file)
        require(names=={i:v[0] for i,v in rows.items()},"实例与装配清单不一致")
        qc=check_roundtrip(original,sh)
        pairs=0; exact=0; maxvol=0.
        boxes={i:bounds(s) for i,s in sh.items()}
        for i,j in combinations(sh,2):
            pairs+=1
            a,b=boxes[i],boxes[j]
            if np.any(np.minimum(a[1],b[1])-np.maximum(a[0],b[0])<=1e-7):continue
            exact+=1
            overlap=boolean(BRepAlgoAPI_Common,sh[i],sh[j])
            v=sum(abs(volume(s)) for s in elements(overlap,TopAbs_SOLID))
            require(v<1e-5,"体积干涉 "+i+" "+j)
            maxvol=max(v,maxvol)
        contacts=[]
        for a,b,kind in mates:
            u,v=[sh[k.split('.')[0]] for k in (a,b)]
            d=BRepExtrema_DistShapeShape(u,v)
            require(d.IsDone() and d.Value()<1e-5,'实际接触验证失败 '+a+' '+b)
            contacts.append([a,b,kind,d.Value()])
        qc.update({"instances":names,"definitions":len(defs),"contact_checks":contacts,
                   "pairs":pairs,"bbox_skipped":pairs-exact,"boolean_pairs":exact,"max_common_volume_mm3":maxvol,
                   "source_hashes":{k:r["hashes"]["step"] for k,r in defs.items()},"mode":mode,
                   "usage":"通用示意，未经实物标定。回读由 Open CASCADE 完成。"})
        if mode!='3d':qc['views']={v:draw(sh,dst/(v+'.svg'),spec['name'],v) for v in ('iso','front','top')}
        if mode=='2d':file.unlink()
        put(dst/'assembly.json',spec);put(dst/'checks.json',qc)
        dst.rename(out)
    print("PASS",len(sh),"parts",len(defs),"definitions",len(contacts),"contacts",pairs,"pairs",exact,"boolean",qc["spans_xyz_mm"],qc.get('views'))
    return qc

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    route=arg.add_mutually_exclusive_group()
    route.add_argument('--input',type=Path);route.add_argument('--length',type=float,default=120)
    arg.add_argument('--mode',choices=['2d','3d','both'],default='both')
    arg.add_argument('--out',type=Path,required=True)
    a=arg.parse_args()
    build(read(a.input) if a.input else sample(a.length),a.out,a.mode)
