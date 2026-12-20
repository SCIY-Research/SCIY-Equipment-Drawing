"""以只读方式核验零件，临时目录执行复用、拦截及分流测试。"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from collections import Counter
import sciy
from sciy import ROOT,LIB,read,put,sha,fetch,require
from cad_core import volume,read_step,overall
from assemble import pose
from parts import ports as oldports
from mechanical import ports as newports
from lab import ports as labports
def ports(k,d):return (labports if k.startswith("lab_") else newports if k.startswith("mech_") else oldports)(k,d)

def failtest(proc):
    try:proc()
    except ValueError as e:return str(e)
    raise AssertionError("应拒绝的输入被放行")

def main():
    rows=read(ROOT/'catalog.json')
    require(len(rows)==len(list(LIB.glob("P*/part.json"))),"目录与实物数量不一致")
    ids=set()
    checks={"library":len(rows),"vectors":0,"units":"mm","modes":{},"rejected":{}}
    for row in rows:
        code=row['code']
        require(code not in ids and fetch(code)==row,"重复登记或目录已过期")
        ids.add(code)
        require(ports(row['kind'],row['dims'])==row['ports'],"接点元数据不匹配")
        base=LIB/code
        sh,_=read_step(base/'part.step')
        require(list(sh)==[code] and abs(volume(sh[code])-row['audit']['volume_mm3'])<.001,"单件体积变化")
        for v in ('iso','top','front'):
            svg=ET.parse(base/(v+'.svg')).getroot()
            require(len(svg.findall('.//{*}path'))==row['audit']['paths'][v]>0 and
                    all(el.tag.split('}')[-1] in ('svg','title','path','g') for el in svg.iter()),"SVG检查失败")
            checks['vectors']+=1
    for sub,w in [('observation',216),('long',256)]:
        folder=ROOT/'examples'/sub
        spec=read(folder/'assembly.json');qc=read(folder/'checks.json')
        t,r,j=pose(spec)
        sh,names=read_step(folder/'assembly.step')
        require(names==qc['instances']=={k:v[0] for k,v in t.items()} and len(names)==25 and len(r)==6 and
                len(j)==len(qc['contact_checks'])==30 and qc['pairs']==300 and qc['max_common_volume_mm3']<1e-5 and
                max(v[-1] for v in qc["contact_checks"])<1e-5 and overall(sh)==[w,90.,90.],"装配记录不一致")
        require(all(sha(LIB/k/'part.step')==h for k,h in qc['source_hashes'].items()),"来源版本不匹配")
        for v,n in qc['views'].items():
            require(len(ET.parse(folder/(v+'.svg')).getroot().findall('.//{*}path'))==n,"装配图不一致")
        checks[sub]={"instances":len(sh),"definitions":len(r),"contacts":len(j),"pairs":qc["pairs"],"spans":overall(sh)}
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for mode,expected in [('2d',{'front.svg','front.png'}),('3d',{'part.step'}),('both',{'part.step','front.svg','front.png'})]:
            sciy.export('P03',mode,tmp/mode,'front',True)
            fs={x.name for x in (tmp/mode).iterdir()}-{'record.json'}
            require(fs==expected,"交付路线错误")
            checks['modes'][mode]=sorted(fs)
        rec,hit=sciy.ensure('P01',{'h':160})
        require(hit and rec['code']==spec['parts'][0]['code'],"同规格未命中")
        checks['cache']=rec['code']
        bad=deepcopy(spec)
        bad['parts'][1]['code']='P07'
        checks['rejected']['bore']=failtest(lambda:pose(bad))
        bad=deepcopy(spec)
        next(it for it in bad['parts'] if it['id']=='stopL1')['offset'][1]+=.5
        checks['rejected']['bolt_circle']=failtest(lambda:pose(bad))
        checks['rejected']['unknown']=failtest(lambda:fetch('P98'))
        rec=deepcopy(fetch('P03'));rec['origin']['external_geometry']=True
        checks['rejected']['outside']=failtest(lambda:sciy.approved(rec))
        rec=deepcopy(fetch('P03'));rec['origin']['use']='unknown'
        checks['rejected']['unknown_rights']=failtest(lambda:sciy.approved(rec))
        rec=deepcopy(fetch('P03'));rec['status']='pending'
        checks['rejected']['pending']=failtest(lambda:sciy.approved(rec))
        import shutil
        shutil.copytree(LIB/'P03',tmp/'P03')
        try:
            sciy.LIB=tmp
            with (tmp/'P03'/'part.step').open('ab') as f:f.write(b' changed')
            checks['rejected']['edited_file']=failtest(lambda:sciy.fetch('P03'))
        finally:sciy.LIB=LIB
    (ROOT/'audit').mkdir(exist_ok=True)
    put(ROOT/'audit/tests.json',checks)
    print(checks)
if __name__=='__main__':main()
