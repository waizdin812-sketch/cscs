"""Produce a portable review from the real, uncropped, paired UE frames.
Run with the prepared frame manifest, capture root, fresh output directory, and CJK font.
"""
import csv,sys,json,hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,features,ImageChops,ImageStat

def build(manifest,root,out,font):
    records=json.loads(manifest.read_text())
    images=out/'图'
    images.mkdir(exist_ok=False,parents=True)
    # Some installations only provide JPEG. Both codecs preserve the same
    # original image geometry, parameters and colour space.
    use_webp=features.check('webp')
    suffix='webp' if use_webp else 'jpg'
    def export(im,path,thumb=False):
        target=path.with_suffix('.'+suffix)
        if use_webp:im.save(target,quality=85 if thumb else 91,method=4)
        else:im.save(target,quality=87 if thumb else 94,subsampling=0)
        with Image.open(target) as verify:
            verify.load()
            assert im.size==verify.size
        return target.stat().st_size
    def encode(job):
        key,item=job
        data=[]
        total=0
        for mode in ['lit','clay']:
            pair=[]
            for side in ['a','b']:
                path=root/item['paths'][side+'_'+mode]
                with Image.open(path) as im:
                    assert im.size==(1920,1080),path
                    src=im.convert('RGB')
                    # A close view of a flat, uniformly grey wall can have a
                    # much narrower histogram than a lit street.
                    assert max(hi-lo for lo,hi in src.getextrema())>=4,path
                total+=export(src,images/(key+'_'+side+'_'+mode))
                pair.append(src)
                if side=='b' and mode=='lit':
                    total+=export(src.resize((384,216),Image.Resampling.LANCZOS),images/(key+'_s'),True)
                data.append(hashlib.sha256(path.read_bytes()).hexdigest())
            avg=ImageStat.Stat(ImageChops.difference(*pair)).mean
            if max(avg)<.1:print('visually near-identical',key,mode,avg)
        return key,total,data
    views={k:{v:d for v,d in r.items() if v!='paths'} for k,r in records.items()}
    with ThreadPoolExecutor(4) as pool:
        result=list(pool.map(encode,records.items()))
    print('images',len(result)*5,'bytes',sum(v for k,v,h in result))
    with (out/'机位.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(['相机','地点','场景','内容','对照基准','X米','Y米','Z米','偏航角','俯仰角','湿度',
                    '改前材质源图 SHA256','改后材质源图 SHA256','改前灰模源图 SHA256','改后灰模源图 SHA256'])
        for key,_,h in result:
            item=records[key]
            name='全图重构前' if item['series']=='island' else '聚落扩建后、室内重建前'
            w.writerow([key,item['title'],item['group'],item['message'],name,*item['place'],int(item.get('wet',0)),*h])
    start='R18' if 'R18' in views else next(iter(views))
    html=Path(__file__).with_name('viewer.html').read_text()
    html=html.replace('__VIEWS__',json.dumps(views,ensure_ascii=False).replace('</','<\\/')).replace('__START__',json.dumps(start))
    (out/'index.html').write_text(html.replace('.webp','.'+suffix))
    def board(name,ids,mode):
        # Select representative views without grading, cropping or retouching.
        pad=25
        w,h=864,486
        page=Image.new('RGB',(w*2+pad*3,136+len(ids)*(h+58)),'#0e191f')
        draw=ImageDraw.Draw(page)
        def caption(x,y,txt,pt=22,c='#f1f2e7'):
            draw.text((x,y),txt,fill=c,font=ImageFont.truetype(str(font),pt))
        caption(pad,7,'澜湾群岛　/　'+name,34)
        caption(1131,15,'UE 5.6.1　14 时　视场 78°　曝光补偿 −0.14 EV',22,'#a0b9bc')
        caption(pad,67,'聚落扩展后 · 室内重构前' if ids[0].startswith('R') else '全图重构前',25,'#ffcd85')
        caption(w+2*pad,67,'改造后',25,'#ffcd85')
        for j,key in enumerate(ids):
            info=records[key]
            y=115+j*(h+58)
            for col,side in enumerate(('a','b')):
                with Image.open(root/info['paths'][side+'_'+mode]) as im:
                    page.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(pad+col*(w+pad),y))
            caption(pad,y+h+7,key+'　'+info['title'],23)
            caption(w+2*pad,y+h+9,info['message'],20,'#a6baba')
        page.save(out/(name+'.jpg'),quality=94,subsampling=0)
    for name,mode,items in [
        ('街区灰模','clay','A00 A04 A07 A35 A28'),('街区材质','lit','A01 A38 A36 A11 A14'),
        ('村镇对照','lit','A23 A25 A19 A32 A33'),('大厦内部','lit','R00 R03 R08 R11'),
        ('公寓三层','lit','R17 R18 R20 R24 R27'),('村屋与商住','lit','R40 R42 R44 R49 R52'),
        ('室内灰模','clay','R00 R08 R17 R24 R40'),('遗址对照','lit','R55 R57 R60 R61')]:
        keys=items.split()
        if set(keys)<=set(records):board(name,keys,mode)
    print('completed',len(views),suffix)

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
