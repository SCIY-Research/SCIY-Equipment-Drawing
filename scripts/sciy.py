"""ZY科研 项目本地零件库。二维命中只用标准库。独立建模的模板才能写入此库。"""
from pathlib import Path
from groups import GROUPS,group
import argparse, hashlib, json, math, re, shutil, tempfile, sys, os
from xml.etree import ElementTree as ET
from html import escape
ROOT=Path(__file__).resolve().parent
LIB=ROOT/'library'
REV='1.0.0'
ASSETS={"step":"part.step","front":"front.svg","top":"top.svg","iso":"iso.svg"}
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))
def put(path,x):
    Path(path).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def key(kind,d):
    data=json.dumps([REV,kind,{k:float(v) for k,v in d.items()}],sort_keys=True,allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()[:12]
def approved(row):
    src=row['origin']
    recipe='lab.py' if row['kind'].startswith('lab_') else 'mechanical.py' if row['kind'].startswith('mech_') else 'parts.py'
    require(src['type']=='project-parametric' and src['source']==recipe and
            src['use']=='illustration' and row['status']=='geometry-checked'
            and src['external_geometry'] is False and src['recipe_sha256']==sha(ROOT/recipe),
            "来源、用途或模板版本不符，隔离复核")
    require(row['revision']==REV and row['unit']=='mm' and re.fullmatch(r'P[0-9]{2}(-[0-9a-f]{12})?',row['code'])
            and row['key']==key(row['kind'],row['dims']),"登记信息失配")
def fetch(code,which=None):
    require(bool(re.fullmatch(r'P[0-9]{2}(-[0-9a-f]{12})?',code)),"编号格式错误")
    place=LIB/code
    require(place.resolve().parent==LIB.resolve() and place.is_dir(),"无该零件，需核实或建模")
    row=read(place/'part.json')
    approved(row)
    require(row["code"]==code,"目录与编号不符")
    for item in (which if which is not None else ASSETS):
        f=place/ASSETS[item]
        require(f.resolve().parent==place.resolve() and f.is_file() and sha(f)==row['hashes'][item],f"{code} 的 {item} 已变化，禁止直接复用")
    return row
def make_entry(spec):
    recipe='parts.py'
    if spec['kind'].startswith('lab_'):
        from lab import make,ports
        recipe='lab.py'
    elif spec['kind'].startswith('mech_'):
        from mechanical import make,ports
        recipe='mechanical.py'
    else:
        from parts import make,ports
    from cad_core import read_step,write_step,volume,check_roundtrip
    from views import draw
    code=spec['code']
    dest=LIB/code
    if dest.exists():
        x=fetch(code)
        require(x['dims']==spec['dims'] and x['kind']==spec['kind'],"编号冲突，改用独立变型")
        return x,True
    with tempfile.TemporaryDirectory(prefix="build_",dir=LIB) as tmp:
        tmp=Path(tmp)
        s=make(spec["kind"],spec["dims"])
        shade=(.29,.57,.62) if spec["kind"] in ("tube","disk","cup") else (.45,.58,.66)
        write_step(tmp/'part.step',code,{code:s},{},{code:shade})
        bodies,_=read_step(tmp/'part.step')
        qc=check_roundtrip({code:s},bodies)
        qc['volume_mm3']=round(volume(bodies[code]),7)
        qc['paths']={v:draw(bodies,tmp/ASSETS[v],spec['name'],v) for v in ('front','top','iso')}
        row=dict(spec,unit="mm",status="geometry-checked",revision=REV,key=key(spec["kind"],spec["dims"]),
                 ports=ports(spec["kind"],spec["dims"]),audit=qc,
                 origin={"type":"project-parametric","source":recipe,"use":"illustration",
                         "recipe_sha256":sha(ROOT/recipe),"external_geometry":False,
                         "design_basis":"本地独立几何构造与自定示意尺寸，未经厂商或实物校准。"},
                 hashes={k:sha(tmp/name) for k,name in ASSETS.items()})
        approved(row)
        put(tmp/'part.json',row)
        require(not dest.exists(),"请勿覆盖已有登记")
        tmp.rename(dest)
    return fetch(code),False

def ensure(code,updates):
    base=fetch(code)
    require(all(k in base['dims'] and type(v) in (int,float) and math.isfinite(v) for k,v in updates.items()),"参数名或值无效")
    d={**base['dims'],**updates}
    if d==base['dims']:return base,True
    kind=base['kind']
    k=key(kind,d)
    for f in sorted(LIB.glob('P*/part.json')):
        ri=read(f)
        if ri.get('key')==k and ri['kind']==kind and ri['dims']==d:
            return fetch(f.parent.name),True
    spec={n:base[n] for n in ('name','aliases','kind')}
    prefix=code[:3]
    spec.update(code=prefix+'-'+k,dims=d,parent=code)
    if kind=='flange':
        spec['name']=str(d["n"])+"孔"+('盲板' if d['id']==0 else '法兰')
    created=make_entry(spec)
    index()
    return created

def index():
    rows=[fetch(x.parent.name) for x in sorted(LIB.glob("P*/part.json"))]
    put(ROOT/'catalog.json',rows)
    content=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ZY科研 设备零件库</title>',
        '<style>*{box-sizing:border-box}body{margin:0 auto;max-width:1290px;font:16px/1.6 "Microsoft YaHei",sans-serif;background:#f4f7f9;color:#123447;padding:28px}h1{font-size:30px;margin:8px 0}small{color:#396576;letter-spacing:1px}header{display:flex;flex-wrap:wrap;gap:18px;align-items:center;justify-content:space-between;margin:12px 0 28px}input,select{font:inherit;padding:9px;border:1px solid #bdd1d8;border-radius:8px;background:white}input{max-width:100%}main{display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(min(265px,100%),1fr))}article{background:white;padding:17px;border:1px solid #d9e5ea;border-radius:10px}article img{display:block;width:100%;height:165px;object-fit:contain}h3{margin:10px 0 4px;font-size:19px}p{margin:4px 0 10px;font-size:14px;color:#486170;min-height:2.8em}a{display:inline-block;color:#006b69;text-decoration:none;padding-right:12px;font-weight:bold}a:hover{text-decoration:underline}summary{font-size:13px;color:#43556c;cursor:pointer}details{margin-top:9px}details p{font-size:13px;min-height:0}</style>',
        '<small>ZY科研　/　实验设备</small><h1>设备零件库</h1><div>本地参数化示意件 · 尺寸单位 mm · 用于绘图与布局验证</div>',
        '<header><input aria-label="筛选" placeholder="查名称、编号或参数" id="q"><select aria-label="切换视角" id="v"><option value="iso">轴测图</option><option value="front">正视图</option><option value="top">俯视图</option></select><span id="count"></span></header><main>']
    names={'od':'外径','id':'内径','h':'轴向长度','pcd':'孔距圆','n':'孔数','hole':'孔径','lip':'凸缘外径','floor':'底厚','tip':'小端外径','bore':'小端内径','land':'台阶长','x':'长','y':'宽','px':'横向孔距','py':'纵向孔距','arm':'支管长','rim':'轮缘半径','hub':'轮毂直径','spoke':'辐条半径','radius':'弯曲半径'}
    content.insert(-1,'<nav><a href="examples/observation/iso.svg">装配线稿</a><a href="examples/observation/assembly.step" download>装配 STEP</a></nav>')
    for row in rows:
        c=row['code']
        dims='　'.join(f'{names.get(key,key)} {v:g}' for key,v in row['dims'].items() if v>0)
        content.append(f'<article data-src="library/{c}/" data-tag="{escape(row["aliases"])}"><small>{c}</small><img src="library/{c}/iso.svg" alt="{escape(row["name"])}"><h3>{escape(row["name"])}</h3><p>{escape(dims)}</p><a href="library/{c}/part.step" download>STEP</a><a class="svg" href="library/{c}/iso.svg" download>SVG</a><a href="library/{c}/part.json">参数与来源</a><details><summary>几何核对</summary><p>单实体 · {row["audit"]["volume_mm3"]:.2f} mm³ · {len(row["ports"])} 个基准<br>自建示意 · 未核定加工尺寸</p></details></article>')
    content.append('''</main><script>const cards=[...document.querySelectorAll('article')],q=document.getElementById('q'),v=document.getElementById('v')
function update(){let n=0;for(const a of cards){const t=(a.textContent+' '+a.dataset.tag).toLowerCase();a.hidden=!q.value.toLowerCase().trim().split(/\\s+/).every(x=>t.includes(x));if(!a.hidden)n++;let path=a.dataset.src+v.value+'.svg';a.querySelector('img').src=path;a.querySelector('.svg').href=path}document.getElementById('count').textContent=n+' / '+cards.length+' 个规格'}q.oninput=v.onchange=update;update()</script></html>''')
    (ROOT/'零件目录.html').write_text('\n'.join(content),encoding="utf-8")
    return rows

def png(svg):
    import pymupdf
    with pymupdf.open(str(svg)) as doc:
        p=doc[0]
        factor=2300/max(p.rect.width,p.rect.height)
        p.get_pixmap(matrix=pymupdf.Matrix(factor,factor),alpha=False).save(str(Path(svg).with_suffix('.png')))

def export(code,mode,out,view='iso',make_png=False):
    chosen=([view] if mode!='3d' else [])+(['step'] if mode!='2d' else [])
    row=fetch(code,chosen)
    require(not out.exists(),"请指定未使用的输出目录")
    out.mkdir(parents=True)
    for k in chosen:
        dst=out/ASSETS[k]
        shutil.copyfile(LIB/code/ASSETS[k],dst)
        require(sha(dst)==row['hashes'][k],"复制校验失败")
    files={ASSETS[k]:row['hashes'][k] for k in chosen}
    if make_png and mode!='3d':
        png(out/ASSETS[view])
        files[view+'.png']=sha(out/(view+'.png'))
    put(out/'record.json',dict(code=code,mode=mode,origin=row['origin'],unit='mm',dims=row['dims'],files=files))
    return list(chosen)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    sp=ap.add_subparsers(dest='cmd',required=True)
    sp.add_parser('init')
    find=sp.add_parser('find');find.add_argument('query',nargs='?',default='')
    variant=sp.add_parser('variant');variant.add_argument('code');variant.add_argument('changes',nargs='+')
    out=sp.add_parser('export');out.add_argument('code');out.add_argument('--mode',choices=['2d','3d','both'],required=True)
    out.add_argument('--view',choices=['iso','front','top'],default='iso');out.add_argument('--out',type=Path,required=True)
    out.add_argument('--png',action='store_true',help='同时生成白底 PNG 预览')
    args=ap.parse_args()
    if args.cmd=='init':
        from parts import BY_ID
        LIB.mkdir(exist_ok=True)
        from mechanical import BY_ID as extra
        from lab import BY_ID as lab_items
        for s in [*BY_ID.values(),*extra.values(),*lab_items.values()]:
            r,hit=make_entry(s)
            print(r['code'],r['name'],r['audit']['paths'],'reuse' if hit else 'built',flush=True)
        print('library',len(index()))
    if args.cmd=='find':
        for f in sorted(LIB.glob('P*/part.json')):
            row=fetch(f.parent.name,[])
            if args.query.lower() in str([group(row['code'])]+[row[k] for k in ('code','name','aliases','kind','dims')]).lower():
                print(row['code'],row['name'],row['dims'])
    if args.cmd=='variant':
        config={k:json.loads(v) for k,v in (item.split('=',1) for item in args.changes)}
        row,hit=ensure(args.code,config)
        print(row['code'],row['dims'],'reused' if hit else 'added')
    if args.cmd=='export': print(export(args.code,args.mode,args.out,args.view,args.png))
