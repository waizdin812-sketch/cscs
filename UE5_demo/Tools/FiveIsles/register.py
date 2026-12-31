"""One address directory, painted notice sheet and navigation exclusions.
Consolidated before installation so a removed business cannot retain a stale
search record or keep a road permanently closed.
"""
from pathlib import Path
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
from atlas import PROJECT,store

def lines(files):
    for p in files:
        for row in p.read_text(encoding='utf-8').splitlines():
            if row:yield row.split('\t')
def textimage(rows,dest):
    sheet=Image.new('RGB',(4096,4096),(38,43,45))
    ink=ImageDraw.Draw(sheet)
    font=PROJECT.parent/'assets/ui/NotoSansSC.ttf'
    styles={}
    def word(title,x,y,w,h,fg):
        key=round(h)
        if key not in styles:styles[key]=ImageFont.truetype(str(font),key)
        pen=styles[key]
        length=ink.textlength(title,font=pen)
        if length>w and key>6:return word(title,x,y,w,max(6,h-2),fg)
        assert length<=w,(title,length,w)
        box=ink.textbbox((x,y),title,font=pen,anchor='mm')
        ink.text((2*x-(box[0]+box[2])/2,2*y-(box[1]+box[3])/2),title,font=pen,fill=fg,anchor='mm')
    registered={}
    for line in rows:
        i,title,sub,fg,bg,motif=line
        j=int(i);variant=int(motif)%8
        assert j not in registered or registered[j]==line,(line,registered.get(j))
        registered[j]=line
        assert 0<=j<512
        fg='#'+fg;bg='#'+bg
        x=(j%8)*512;y=(j//8)*64
        ink.rectangle((x,y,x+511,y+63),bg)
        if variant in (0,3,5):
            ink.rounded_rectangle((x+4,y+3,x+507,y+60),radius=10 if variant==3 else 2,outline=fg,width=1)
        if variant in (1,6):
            ink.rectangle((x+6,y+5,x+14,y+59),fg)
            ink.rectangle((x+496,y+5,x+504,y+59),fg)
        if variant==2:
            for col in (16,484):ink.polygon([(x+col,y+31),(x+col+9,y+20),(x+col+18,y+31),(x+col+9,y+43)],fg)
        if variant==4:
            for n in range(5):ink.line((x+12+n*9,y+44,x+19+n*9,y+18),fg,4)
        if sub.strip():
            ink.line((x+332,y+13,x+332,y+51),fg,width=1)
            word(title,x+177,y+31,280,37,fg)
            word(sub.strip(),x+414,y+31,147,19,fg)
        else:word(title,x+256,y+31,431,43,fg)
    sheet.save(dest/'Signs.png')
    print('addresses painted',len(registered))

def consolidate(dest):
    files=sorted(dest.glob('Blocks_*.tsv'))
    if files:
        names=set()
        with (dest/'Directory.tsv').open('w',encoding='utf8',newline='\n') as out:
            for row in lines(files):
                if row[0]=='site':
                    assert int(row[1]) not in names,row
                    names.add(int(row[1]))
                print(*row,file=out,sep='\t')
        print('numbered places',len(names))
    signs=sorted(dest.glob('Signs_*.tsv'))
    if signs:textimage(lines(signs),dest)
    plots=sorted(dest.glob('Plots_*.tsv'))
    if plots:
        import zlib,struct
        overrides=np.full((3073,3073),255,'u1')
        legacy=np.full((4096,4096),255,'u1')
        data=(dest/'Clearance.bin').read_bytes()
        tag,n,crc=struct.unpack_from('<iiI',data)
        raw=zlib.decompress(data[12:])
        assert tag==18305 and len(raw)==n and zlib.crc32(raw)==crc
        clearing=np.unpackbits(np.frombuffer(raw,'u1'),bitorder='little').reshape(4096,4096)
        total=0
        for row in sorted(lines(plots),key=lambda r:{'255':0,'4':1,'2':2,'1':3,'0':4}[r[0]]):
            points=np.array(row[1:],float).reshape(-1,2)
            assert points.min()>=-5120. and points.max()<=7168.
            pix=np.rint((points+5120.)*.25).astype('i')
            cv2.fillPoly(overrides,[pix],int(row[0]))
            if points.min()>=-1024 and points.max()<3072:
                inner=np.rint(points+1024.).astype('i')
                cv2.fillPoly(clearing,[inner],1)
                if int(row[0])!=255:cv2.fillPoly(legacy,[inner],int(row[0]))
            total+=1
        store(dest/'Lots.bin',overrides.tobytes())
        store(dest/'LotsFine.bin',legacy.tobytes())
        store(dest/'Clearance.bin',np.packbits(clearing,bitorder='little').tobytes())
        print('exclusions',total,np.sum(overrides!=255))
    # Intermediate ledgers remain next to the producing tool's QA output.
    # The install manifest includes only the consolidated, loadable data.
    for path in files+signs+plots:
        path.unlink()  # Only generated copies inside the newly-created staging folder.
