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
    from placards import CASE,OLD_CASE,CLUSTERS,paint_case,impress,broadside,SHEET,HEIGHT
    rows=list(rows)
    wide=any(int(row[-1])==CASE for row in rows)
    sheet=Image.new('RGB',(SHEET,HEIGHT if wide else SHEET),(38,43,45))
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
        ink.text((2*x-(box[0]+box[2])/2,2*y-(box[1]+box[3])/2),title,font=pen,
                 stroke_width=1 if h>=28 else 0,stroke_fill=fg,fill=fg,anchor='mm')
    registered={}
    for line in rows:
        i,title,sub,fg,bg,motif=line
        j=int(i);variant=int(motif)%8
        assert j not in registered or registered[j]==line,(line,registered.get(j))
        registered[j]=line
        assert 0<=j<512
        fg='#'+fg;bg='#'+bg
        x=(j%8)*512;y=(j//8)*64
        if int(motif) in (CASE,OLD_CASE,CLUSTERS):
            if int(motif)!=CLUSTERS:paint_case(ink,word,x,y,title,fg,bg,int(motif)==OLD_CASE)
            else:impress(ink,word,x,y,title,sub)
            tile=sheet.crop((x,y,x+512,y+64))
            sheet.paste(tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(x,y))
            continue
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
            word(title,x+187 if variant==4 else x+176,y+31,258 if variant==4 else 286,44,fg)
            word(sub.strip(),x+414,y+31,147,25,fg)
        else:word(title,x+256,y+31,431,46,fg)
        # The public side of a Shape.sign is local -Y. Viewed from the
        # street, screen-right points toward local -X in Unreal. Turn the
        # painted face within its own cell, leaving all archived UVs intact.
        tile=sheet.crop((x,y,x+512,y+64))
        sheet.paste(tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(x,y))
    if wide:broadside(sheet,font,rows)
    sheet.save(dest/'Signs.png')
    return wide
    print('addresses painted',len(registered))

def append_planting(path,beds):
    # Retain every existing tree in its original order. A half-finished
    # placement pass must never install an empty or truncated canopy.
    import zlib,struct
    data=path.read_bytes()
    tag,n,crc=struct.unpack_from('<iiI',data)
    raw=bytearray(zlib.decompress(data[12:]))
    ver,count=struct.unpack_from('<ii',raw)
    assert tag==18305 and n==len(raw)==8+28*count and zlib.crc32(raw)==crc and ver==1
    old=count
    for kind,*values in lines(beds):
        sample=int(kind)
        x,y,z,yaw,w,h=map(float,values)
        assert 0<=sample<24 and -5120.<x<7168. and -5120.<y<7168.
        assert .145<w<2.05 and .145<h<2.05 and np.isfinite([x,y,z,yaw,w,h]).all()
        raw.extend(struct.pack('<i6f',sample,x,y,z,yaw,w,h))
        count+=1
    assert old<count<65536,(old,count)
    struct.pack_into('<i',raw,4,count)
    store(path,raw)
    print('roadside planting',old,'+',count-old,'=',count)

def consolidate(dest):
    beds=sorted(dest.glob('Plants_*.tsv'))
    if beds:append_planting(dest/'Gardens.bin',beds)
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
    if signs and textimage(lines(signs),dest):
        from placards import fit_sheet
        from coastpack import entries
        fit_sheet(dest,entries(dest))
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
        forest=dest/'Forest.bin'
        if forest.is_file():
            # Forest cells are four metres wide. Their trunks and grass
            # samples jitter inside the cell. Clear the full footprint
            # from authored bridge edges, yards and walks, plus one
            # neighbour for projecting tree crowns. Never edit the bake.
            data=forest.read_bytes()
            tag,n,crc=struct.unpack_from('<iiI',data)
            raw=zlib.decompress(data[12:])
            assert tag==18305 and len(raw)==n==3072*3072*2 and zlib.crc32(raw)==crc
            stand=np.frombuffer(raw,'<u2').copy().reshape(3072,3072)
            covered=cv2.dilate((overrides!=255).astype('u1'),np.ones((2,2),'u1'),anchor=(0,0))[:-1,:-1]
            verge=cv2.dilate(covered,cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))>0
            print('landscape clearings',np.sum(((stand&31)!=0)&verge),np.sum(((stand>>8)!=0)&(covered>0)))
            stand[verge]&=0xff00
            stand[covered>0]=0
            store(forest,stand.tobytes())
        store(dest/'Lots.bin',overrides.tobytes())
        store(dest/'LotsFine.bin',legacy.tobytes())
        store(dest/'Clearance.bin',np.packbits(clearing,bitorder='little').tobytes())
        print('exclusions',total,np.sum(overrides!=255))
    # Intermediate ledgers remain next to the producing tool's QA output.
    # The install manifest includes only the consolidated, loadable data.
    for path in files+signs+plots+beds:
        path.unlink()  # Only generated copies inside the newly-created staging folder.
