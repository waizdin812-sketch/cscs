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
            for side in (['b'] if item.get('solo') else ['a','b']):
                path=root/item['paths'][side+'_'+mode]
                with Image.open(path) as im:
                    assert im.size==(1920,1080),path
                    src=im.convert('RGB')
                    # A close view of a flat, uniformly grey wall can have a
                    # much narrower histogram than a lit street.
                    if max(hi-lo for lo,hi in src.getextrema())<4:
                        assert item.get('obscured'),path
                        print('Retained occluded close-up',key,side,mode)
                total+=export(src,images/(key+'_'+side+'_'+mode))
                pair.append(src)
                if side=='b' and mode=='lit':
                    total+=export(src.resize((384,216),Image.Resampling.LANCZOS),images/(key+'_s'),True)
                data.append(hashlib.sha256(path.read_bytes()).hexdigest())
            if len(pair)==2:
                avg=ImageStat.Stat(ImageChops.difference(*pair)).mean
                if max(avg)<.1:print('visually near-identical',key,mode,avg)
        return key,total,data
    views={k:{v:d for v,d in r.items() if v!='paths'} for k,r in records.items()}
    with ThreadPoolExecutor(6) as pool:
        result=list(pool.map(encode,records.items()))
    print('images',sum(len(h)+1 for k,v,h in result),'bytes',sum(v for k,v,h in result))
    with (out/'机位.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(['相机','地点','场景','内容','对照基准','X米','Y米','Z米','偏航角','俯仰角','湿度','游戏时刻','遮挡',
                    '水平视场','测光','曝光补偿 EV','改前材质源图 SHA256','改后材质源图 SHA256','改前灰模源图 SHA256','改后灰模源图 SHA256'])
        for key,_,h in result:
            item=records[key]
            name='全图重构前' if item['series']=='island' else '聚落扩建后、室内重建前'
            if item['series'] in ('detail','rural'):name='8132 扩展版，同一时刻与镜头'
            if item.get('solo'):
                name='追加视角，仅改后'
                h=['',h[0],'',h[1]]
            optics=(90,'自动',0.) if item.get('meter') else (78,'手动',-.14)
            w.writerow([key,item['title'],item['group'],item['message'],name,*item['place'],int(item.get('wet',0)),item.get('hour',14),int(item.get('obscured',False)),*optics,*h])
    start='W11' if 'W11' in views else next(iter(views))
    html=Path(__file__).with_name('viewer.html').read_text()
    html=html.replace('__VIEWS__',json.dumps(views,ensure_ascii=False).replace('</','<\\/')).replace('__START__',json.dumps(start))
    (out/'index.html').write_text(html.replace('.webp','.'+suffix))
    def sunlight(name,ids):
        # Three complete frames per row. No grading, no auto-contrast.
        rows=[key for key in ids if key in records and set(map(int,views[key].get('lighting',{})))=={8,14,16}]
        if not rows:return
        sheet=Image.new('RGB',(3*784+64,108+len(rows)*484),'#111b21')
        brush=ImageDraw.Draw(sheet)
        title=ImageFont.truetype(str(font),32)
        letter=ImageFont.truetype(str(font),22)
        brush.text((16,8),name+'　/　水平视场 78°，手动曝光补偿 −0.14 EV，晴天',font=title,fill='#f7ebdd')
        for col,h in enumerate([8,14,16]):
            x=16+784*col
            brush.text((x,55),f'{h:02d}:00',font=title,fill='#ffce90')
            for j,key in enumerate(rows):
                code=views[key]['lighting'][str(h)]
                with Image.open(root/records[code]['paths']['b_lit']) as im:
                    sheet.paste(im.convert('RGB').resize((768,432),Image.Resampling.LANCZOS),(x,105+j*484))
                brush.text((x,542+j*484),code+'　'+views[key]['title'],font=letter,fill='#d8e4e6')
        sheet.save(out/(name+'.jpg'),quality=94,subsampling=0)
    sunlight('墓地三时段',['R55','R56','R57','R58'])
    sunlight('山门与碑石三时段',['E00','E01','E02','E03','E08'])
    sunlight('办公室三时段',['W11','A08','R00','R47'])
    sunlight('松岭公路三时段',['F58','A10','A11','A14'])
    def board(name,ids,mode):
        # Select representative views without grading, cropping or retouching.
        pad=25
        w,h=864,486
        page=Image.new('RGB',(w*2+pad*3,136+len(ids)*(h+58)),'#0e191f')
        draw=ImageDraw.Draw(page)
        def caption(x,y,txt,pt=22,c='#f1f2e7'):
            draw.text((x,y),txt,fill=c,font=ImageFont.truetype(str(font),pt))
        caption(pad,7,'澜湾群岛　/　'+name,34)
        time=' / '.join(str(h) for h in sorted({records[key].get('hour',14) for key in ids}))
        caption(1111,15,f'UE 5.6.1　{time} 时　视场 78°　曝光补偿 −0.14 EV',22,'#a0b9bc')
        detail=any(records[k].get('solo',False) for k in ids)
        baseline='8132 扩展版' if ids[0][0] in 'ED' else '全图重构前' if ids[0].startswith('A') else '聚落扩展后 · 室内重构前'
        caption(pad,67,'改后灰模' if detail else baseline,25,'#ffcd85')
        caption(w+2*pad,67,'改后材质' if detail else '改造后',25,'#ffcd85')
        for j,key in enumerate(ids):
            info=records[key]
            y=115+j*(h+58)
            for col,side in enumerate(('a','b')):
                imgkey=('b_clay' if col==0 else 'b_lit') if detail else side+'_'+mode
                with Image.open(root/info['paths'][imgkey]) as im:
                    page.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(pad+col*(w+pad),y))
            caption(pad,y+h+7,key+'　'+info['title'],23)
            caption(w+2*pad,y+h+9,info['message'].split('。')[0][:39],20,'#a6baba')
        page.save(out/(name+'.jpg'),quality=94,subsampling=0)
    for name,mode,items in [
        ('办公区灰模','clay','W11 W03 W14 W04 W00'),('办公区材质','lit','W11 W03 W14 W04 W00'),
        ('柱边复查','lit','W16 W19 W52 W11'),
        ('工位近看','lit','D03 D00 D01 D04 D05'),
        ('支架与键鼠','lit','D69 D70 D71 D72 D73'),
        ('走廊与隔间','lit','D58 D59 D60 D61 D65'),
        ('商店与医疗','lit','D74 D75 D76 D78 D79'),
        ('大厦逐层','lit','W20 W21 W22 W23 W24 W25 W26'),
        ('街区灰模','clay','A00 A04 A07 A35 A28'),('街区材质','lit','A01 A03 A37 A11 A14'),
        ('村镇对照','lit','A23 A25 A19 A32 A33'),('大厦内部','lit','R00 R04 R08 R15'),
        ('公寓三层','lit','R17 R18 R20 R24 R27'),('村屋与商住','lit','R40 R41 R44 R49 R52'),
        ('室内灰模','clay','R00 R08 R17 R24 R40'),('遗址对照','lit','R55 R57 R60 R61'),
        ('墓地灰模','clay','R55 R56 R57 R58'),('墓地材质','lit','R55 R56 R57 R58'),
        ('墓地近景','lit','E00 E02 E03 E05 E08'),('山门灰模','clay','E00 E02 E03 E05 E08'),
        ('分局与警务所','lit','E44 E45 E50 E64 E73'),('警局入口灰模','clay','E44 E45 E50 E64 E73'),
        ('沿街生活','lit','E86 E88 E92 E94 E98'),('窗口与工位','lit','F00 F05 F09 F12')]:
        keys=items.split()
        if set(keys)<=set(records):board(name,keys,mode)
    print('completed',len(views),suffix)

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
