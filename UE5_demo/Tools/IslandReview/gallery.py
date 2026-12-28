"""Publish plain full-size files as well as an offline thumbnail-free viewer."""
from pathlib import Path
import sys,json,shutil,hashlib,html,datetime,os
from PIL import Image
from zoneinfo import ZoneInfo

def now():return datetime.datetime.now(ZoneInfo('Asia/Shanghai'))
def publish(root,stage,description,items):
    destination=root/'00_最新成果'
    target=root/(now().strftime('%Y-%m-%d_%H-%M-%S_')+description)
    target.mkdir()
    stage.mkdir()
    log={}
    rows=[]
    for i,(title,src) in enumerate(items,1):
        src=root/src
        title=title.replace('/','·').replace('\\','·').replace(' ','')
        cell=f'{i:02d}_'+title+src.suffix
        out=stage/cell
        shutil.copyfile(src,out)
        with Image.open(out) as im:
            size=im.size
            im.verify()
        assert min(size)>128
        log[cell]=[str(src.relative_to(root)),hashlib.sha256(out.read_bytes()).hexdigest()]
        rows.append(f'<figure><figcaption>{i:02d}　{html.escape(title)}　<small>{size[0]} × {size[1]}</small></figcaption><img loading="lazy" src="{html.escape(cell)}" alt="{html.escape(title)}"></figure>')
    page="""<!DOCTYPE html><html lang="zh"><meta charset="utf-8"><title>澜湾 · 现场图片</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{margin:auto;max-width:1700px;padding:14px 2%;background:#11161b;color:#f4f5f1;font:16px/1.6 system-ui,sans-serif}small{color:#a0b2bd}h1{margin:12px 0 4px}figure{margin:28px 0 55px}img{display:block;width:100%;height:auto;background:#20282c;cursor:zoom-in}img:active{cursor:zoom-out}figcaption{padding-bottom:8px}button{font:inherit;border:0;padding:6px 14px;background:#b8ddcc;cursor:pointer}button:hover{background:#ddfff0}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,580px),1fr));gap:0 18px}main.full{display:block}dialog{background:#101318;border:0;max-width:97vw;max-height:97vh;padding:0}dialog::backdrop{background:#000d}dialog img{width:auto;max-width:97vw;max-height:95vh;cursor:zoom-out}</style>
<h1>澜湾群岛 · 现场图片</h1>""" + f'<p>{html.escape(description)}　{now():%Y-%m-%d %H:%M} 北京时间</p>' + """
<button onclick="document.querySelector('main').classList.toggle('full')">切换单列与双列</button>　单击放大，方向键切换，Esc 退出。
<main>""" + ''.join(rows) +"""</main><dialog><img alt="查看原图"></dialog>
<script>const pics=Array.from(document.querySelectorAll("main img")),box=document.querySelector("dialog"),big=box.querySelector("img");let j=0;function show(i){j=(i+pics.length)%pics.length;big.src=pics[j].src;if(!box.open)box.showModal()}pics.forEach((el,i)=>el.onclick=()=>show(i));box.onclick=()=>box.close();document.onkeydown=e=>{if(!box.open)return;if(e.key==="ArrowLeft")show(j-1);if(e.key==="ArrowRight")show(j+1)}</script></html>"""
    (stage/'00_直接看图.html').write_text(page,encoding='utf-8')
    (stage/'图片来源.json').write_text(json.dumps(log,ensure_ascii=False,indent=1))
    for f in stage.iterdir():
        path=target/f.name
        shutil.copyfile(f,path)
        assert path.read_bytes()==f.read_bytes()
    previous=destination/'图片来源.json'
    if previous.exists():
        old=json.loads(previous.read_text())
        archive=root/(now().strftime('%Y-%m-%d_%H-%M-%S_')+'上一批展示原图归档')
        archive.mkdir()
        for cell,(_,digest) in old.items():
            path=destination/cell
            if path.parent!=destination or not path.exists():continue
            if hashlib.sha256(path.read_bytes()).hexdigest()==digest:os.replace(path,archive/cell)
        for cell in ('图片来源.json','00_直接看图.html'):
            if (destination/cell).is_file():os.replace(destination/cell,archive/cell)
    for f in target.iterdir():
        out=destination/f.name
        if out.exists():raise FileExistsError(out)
        shutil.copyfile(f,out)
        assert out.read_bytes()==f.read_bytes() and not out.is_symlink()
    print('display',destination,'direct files',len(items),'archive',target.name)

if __name__=='__main__':
    root,stage=map(Path,sys.argv[1:3])
    if len(sys.argv)>3:
        spec=json.loads(Path(sys.argv[3]).read_text())
        publish(root,stage,spec['caption'],spec['items'])
    else:
        items=[('云顶大厦二层_四人工位_第一批改后','harbourbook_W/11_lit.png'),
               ('云顶大厦二层_四人工位_同机位改前','workbefore/11_lit.png'),
               ('云顶大厦二层_灰模_第一批改后','harbourbook_W/11_clay.png'),
               ('云顶大厦二层_灰模_同机位改前','workbefore/11_clay.png'),
               ('电脑键鼠与支架_近景','harbourbook_D/00_lit.png'),
               ('电脑背部与椅背_侧面','harbourbook_W/03_lit.png')]
        for source,series,choose in [('detail_harbour','D',[1,5,8,12,15,20,25,29,33,38,43,50,56,65,70,76,84,91]),
                                     ('interior','R',[0,8,16,23,29,34,41,44,48,51,56,60])]:
            shots=json.loads((root/(source+'.json')).read_text())
            for i in choose:
                if i>=len(shots):continue
                rec=shots[i]
                items.append((rec['group']+'_'+rec['title'],f'harbourbook_{series}/{i:02}_lit.png'))
        for title,path in [('全岛街景总览','harbourarchive_A/lit.jpg'),('室内与村镇总览','harbourbook_R/lit.jpg'),
                           ('办公与住宅细节总览','harbourbook_D/lit.jpg'),('云顶大厦逐层对照_上一批','quayplans/云顶大厦逐层.jpg'),
                           ('公园公寓逐层对照_上一批','quayplans/公园公寓逐层.jpg'),('聚落总图','quayplans/聚落总图.jpg')]:
            items.append((title,path))
        publish(root,stage,'第一批室内与群岛实拍_未含新门岗与办公职员',items)
