"""Readable shop fronts, fitted street-level rooms and an approach road for each precinct."""
import io,struct,sys
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import numpy as np
from scipy.ndimage import map_coordinates

sys.path.insert(0,str(Path(__file__).parent/'IslandFabric'))
from mesh import Mesh
from village import bench, counter, window, truss, iron, zinc, stone, white, cedar

# Colour, local name, staff role and short sign legend.
shops={
    '警察局':('123c74','分局',4,'POLICE'),
    '警务所':('204567','警务所',4,'POLICE'),
    '住宅':('715540','里',0,'RESIDENCES'),
    '商店':('235847','便利店',5,'MARKET'),
    '饭店':('973921','家常菜',2,'KITCHEN'),
    '电影院':('622549','电影院',1,'CINEMA'),
    '游戏厅':('54318c','游戏厅',1,'ARCADE'),
    '网吧':('105655','网吧',1,'INTERNET'),
    '酒吧':('422d51','酒吧',2,'BAR'),
    '工厂':('325161','机修厂',1,'WORKS')}

def frontage(g,kind,urban,number,slot):
    police=kind.startswith('警')
    w,d=(4.85 if urban else 4.15),3.6
    c=(.035,.115,.31) if police else tuple(int(shops[kind][0][i:i+2],16)/320 for i in (0,2,4))
    wall=white if police else [stone,(.86,.71,.55),(.66,.72,.72),(.89,.82,.68)][(number+slot)%4]
    g.box(0,stone,(0,0,-.64),(w*2+.35,d*2+.55,1.28))
    g.box(1 if kind=='工厂' else 3,wall,(0,d,1.7),(w*2,.3,3.4))
    for side in [-1,1]:
        g.box(3,wall,(w*side,0,1.7),(.29,d*2,3.4))
        for x in [1.,w-.16]:
            g.box(3,wall,(side*x,-d,1.7),(.34,.38,3.4))
        window(g,g,side*(w+1)/2,-d,.64,w-1.32,2.04,3,wall,0,3.4)
        g.box(20,c,(side*.87,-d,1.26),(.095,.45,2.52))
        g.box(9,zinc,(side*(w-.18),-d-.24,1.65),(.1,.13,3.3))
    g.box(3,wall,(0,-d,2.94),(1.84,.37,.92))
    g.box(0,white,(0,0,3.43),(2*w+.58,2*d+.6,.18))
    if urban and kind!='工厂':
        # Apartments above the ground-floor business, recessed glazing and balcony railings.
        for storey in range(1+(kind=='住宅' or police)):
            h=3.5+storey*2.94
            g.box(3,wall,(0,d,h+1.47),(2*w,.28,2.94))
            for s in [-1,1]:
                g.box(3,wall,(s*w,0,h+1.47),(.3,2*d,2.94))
            for k in [-1,0,1]:
                x=k*2*w/3
                window(g,g,x,-d+.14,h+.62,2*w/3-.42,1.8,3,wall,h,h+2.94)
                for s in [-1,1]:g.box(1,wall,(x+s*(w/3-.105),-d+.14,h+1.47),(.21,.36,2.94))
            g.box(0,white,(0,0,h+2.94),(w*2+.61,d*2+.6,.21))
            g.box(0,stone,(0,-4.04,h),(w*2,.95,.15))
            for x in np.linspace(-w,w,16):g.box(20,iron,(x,-4.43,h+.55),(.05,.05,1.1))
            for b in (.5,1.08):g.box(20,iron,(0,-4.43,h+b),(w*2,.07,.07))
        g.box(9,zinc,(w*.52,.65,h+3.45),(2.35,1.66,.92))
        for dz in range(6):g.box(20,iron,(w*.52,-.2,h+3.18+dz*.11),(2.1,.08,.052))
    else:
        truss(g,g,w,d,3.56,1.85,3,wall)
        if kind=='工厂':
            g.box(1,stone,(w-1.1,d-.7,4.2),(1.,1.,8.4))
            for b in (6.1,7.,8.):g.box(1,(.72,.2,.1),(w-1.1,d-.7,b),(1.05,1.05,.38))
    # Front fascia uses a separate Chinese sign atlas. Keep the entrance a full 1.6 m wide.
    g.box(20,c,(0,-4.02,2.98),(w*2+.05,.56,.77))
    u,v=(slot%8)/8,(slot//8)/16
    g.face(31,(1,1,1),[(-2.95,-4.312,2.62),(2.95,-4.312,2.62),(2.95,-4.312,3.34),(-2.95,-4.312,3.34)],
           [(u+.1248,v+.062),(u+.0002,v+.062),(u+.0002,v+.0005),(u+.1248,v+.0005)])
    g.box(20,c,(0,-4.37,2.57),(2*w+.18,1.39,.09))
    for x in (-2,2):g.box(9,white,(x,-4.4,2.5),(1.5,.23,.06))
    if police:
        for s in [-1,1]:
            g.box(20,c,(s*(w-.48),-3.94,1.28),(.8,.42,2.56))
            g.box(9,white,(s*(w-.48),-4.17,1.22),(.81,.08,.19))
        g.box(20,iron,(w+.63,-4.,3.7),(.08,.08,7.4))
        for h in (5.65,6.12,6.59):g.box(9,zinc,(w+.63,-4,h),(.06,1.22,.06))
    else:bench(g,-w+.94,-4.52,0,1.79)
    # The rear strip remains open for the attendant's walking cycle.
    counter(g,0,.95,3.8)
    if police or kind in ('网吧','工厂'):
        for x in [-1,1]:
            g.box(9,iron,(x,.96,1.28),(.096,.2,.48))
            g.box(20,iron,(x,.96,1.57),(.79,.095,.47))
            g.box(9,(.15,.41,.56),(x,.905,1.57),(.731,.02,.387))
        for j in range(3):
            g.box(20,zinc,(-w+.56,2.5,.37+j*.66),(.7,.88,.6))
            g.box(9,iron,(-w+.56,2.04,.41+j*.66),(.33,.05,.04))
    for side in (-1,1):
        x=side*(w-1.18)
        if kind in ('游戏厅','网吧'):
            for j in range(3):
                y=-2.62+j*1.23
                g.box(20,c,(x,y,.59),(1.,.93,1.18))
                g.box(20,iron,(x+side*.24,y,1.51),(.42,.94,.74))
                g.box(9,(.12,.42,.65),(x+side*.01,y,1.51),(.045,.79,.59))
                for k in range(4):g.box(9,(.81,.21,.07),(x-side*.29,y-.24+k*.15,1.21),(.09,.09,.06))
                if kind=='网吧':g.box(6,cedar,(x-side*.86,y,.25),(.58,.68,.5))
        elif kind=='电影院':
            for j in range(3):
                y=-2.75+j*.96
                for k in [-.43,.43]:
                    g.box(6,(.43,.057,.055),(x+k,y,.27),(.78,.61,.54))
                    g.box(6,(.54,.084,.066),(x+k,y-.29,.77),(.78,.14,.94))
        elif kind in ('饭店','酒吧','住宅'):
            bench(g,x,-.6,0,1.7)
            g.box(6,cedar,(x,-1.47,.75),(1.6,.8,.08))
            g.box(20,iron,(x,-1.47,.35),(.19,.2,.7))
            for k in (-.42,.42):g.box(22,white,(x+k,-1.47,.889),(.13,.13,.2))
        elif kind=='工厂':
            g.box(20,zinc,(x,-1,.63),(1.42,2,1.26))
            g.box(20,c,(x,-.5,1.71),(1.2,.53,1.45))
            g.box(9,iron,(x,-1.1,2.33),(1.36,1.8,.42))
            g.box(9,zinc,(x,-1.7,1.92),(.27,.27,.58))
        else:
            for j in range(4):
                g.box(6,cedar,(x,2.74,.21+j*.46),(1.64,.47,.08))
                for k in range(5):
                    shade=[cedar,iron,c,stone,white][(k+j)%5]
                    g.box(6,shade,(x-.62+k*.31,2.74,.425+j*.46),(.26,.38,.33))
    if kind=='电影院':
        g.box(20,iron,(0,3.32,1.8),(5,.14,2.74))
        g.box(0,white,(0,3.23,1.8),(4.8,.08,2.52))
    if kind=='酒吧':
        for j in range(16):
            g.box(9,(.16,.34,.22),(-1.65+j*.22,.87,1.28),(.11,.11,.46))

def street(g,p,yaw,h):
    # Apply a shared height sample at the boundary between consecutive shop lots.
    dx,dy=np.round([np.cos(np.deg2rad(yaw)),np.sin(np.deg2rad(yaw))])
    def level(x,d):
        return map_coordinates(h,[[(p[1]+x*dx+dy*d+1024)/2],[(p[0]-x*dy+dx*d+1024)/2]],
                               order=1,mode='nearest')[0]-p[2]
    for x in range(-6,6):
        for a,b,mat,offset,tone in [(3.7,5,7,.13,stone),(5,6,7,.13,stone),(6,6.35,0,.1,white),
                (6.35,8,8,.078,zinc),(8,10,8,.078,zinc),(10,12,8,.078,zinc),(12,13.5,8,.078,zinc)]:
            def point(k,d):
                z=level(k,d)+offset
                if d<5.1:z=max((-.02 if d<4 else -.18),z)
                return (k,-d,z)
            row=[point(x,b),point(x+1,b),point(x+1,a),point(x,a)]
            for i in (1,2):g.face(mat,tone,[row[0],row[i],row[i+1]])
        if x%4 in (0,1):
            g.face(0,white,[(k,-d,level(k,10)+.095) for k,d in
                [(x,10.05),(x+1,10.05),(x+1,9.95),(x,9.95)]])
    z=level(-5.55,5.65)+.1
    g.box(20,iron,(-5.55,-5.65,2.32+z),(.12,.12,4.64))
    g.box(9,zinc,(-5.55,-6.19,4.62+z),(.1,1.18,.13))
    g.box(22,white,(-5.55,-6.79,4.52+z),(.52,.78,.13))

def build(f,rows,centres,h,font):
    panels=Image.new('RGB',(4096,1024))
    draw=ImageDraw.Draw(panels)
    han=ImageFont.truetype(str(font),43)
    latin=ImageFont.truetype(str(font),28)
    slot=0
    f.write(struct.pack('<i',sum(map(len,rows))))
    for number,row in enumerate(rows):
        district=centres[number][0]
        for kind,p,yaw in row:
            bg,title,role,legend=shops[kind]
            name=district+title
            x,y=slot%8*512,slot//8*64
            draw.rectangle((x,y,x+511,y+63),'#'+bg)
            draw.text((x+156,y+29),name,font=han,anchor='mm',fill='#fff6df')
            draw.text((x+403,y+32),legend,font=latin,anchor='mm',fill='#fff6df')
            g=Mesh()
            frontage(g,kind,len(row)>=5,number,slot)
            street(g,p,yaw,h)
            meshes=list(g.arrays())
            f.write(struct.pack('<iii3fi',number,role,yaw,*(p*100),-len(name)-1))
            f.write((name+'\0').encode('utf-16le'))
            f.write(struct.pack('<i',len(meshes)))
            for m,v,t in meshes:
                assert len(v)<100000 and len(t)<100000 and m<32
                f.write(struct.pack('<iii',m,len(v),t.size))
                f.write(v[:,[0,2,1,3,5,4,6,7,8,9,10]].tobytes())
                f.write(t.astype('<i4').tobytes())
            slot+=1
    png=io.BytesIO()
    panels.save(png,format='PNG')
    data=png.getvalue()
    f.write(struct.pack('<i',len(data))+data)
    print('fitted buildings',slot,'signs',len(data),'bytes',f.tell())
