"""Enamel directions for the straits, long approaches and country junctions.

The sign is always on the driver's right. Use actual road lengths up to
the district square, or the measured junction for a village turn. Separate
board, cut letters and mounting steel carry their own materials and LODs.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import atan2,degrees,cos,sin,pi
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
from scipy.spatial import cKDTree
import sys
from atlas import PROJECT
from parcels import Plans,Plot
from forms import Shape,srgb,tone,CREAM,BRONZE,DARK,BRASS,WHITE,ASH,NUT,MIST,LAMP
from roads import STEEL,ROADSTONE
from motorgraph import GATES,FORKS,BRANCH,check
from laybys import read_sites
from roadbook import Survey,footprints
from districts import DIST
from routes import FEEDERS

PAINT={k:tuple(map(srgb,v)) for k,v in {
    'N':('293d50','f5d277','557f89'),
    'W':('1d4b40','f7cc78','386c54'),
    'E':('145179','9be2ef','31819c'),
    'S':('166968','ffe095','274863'),
}.items()}
PALE=srgb('fff4d7')
YELLOW=srgb('f4b443')
BROWN=srgb('663b2d')
VILLAGE=srgb('844931')
INK=srgb('1d2d34')
PALE_BLUE=srgb('d8f4f3')
CHAR_HEIGHT=81

@lru_cache(None)
def cut(g,reflective):
    """Outline a character as strips with sub-pixel edges, in one em.

    This leaves all existing shop lettering and UVs untouched. Strokes
    with an identical slope are merged. Each glyph becomes an immutable
    mesh, independently instanced along the approaches.
    """
    from PIL import ImageFont
    font=ImageFont.truetype(str(PROJECT.parent/'assets/ui/NotoSansSC.ttf'),CHAR_HEIGHT)
    try:
        axes=font.get_variation_axes()
    except OSError:
        axes=[]
    if axes and axes[0]['minimum']<=630<=axes[0]['maximum']:
        font.set_variation_by_axes([630]+[axis['default'] for axis in axes[1:]])
    mask,offset=font.getmask2(g,'L',anchor='mm',stroke_width=0 if axes else 1)
    pixels=np.array(mask,dtype='u1').reshape(mask.size[::-1])
    assert pixels.size and pixels.max()>128,g
    a=Shape()
    strips=[]
    previous=[]
    for v,row in enumerate(pixels):
        pairs=np.flatnonzero(np.diff(np.r_[0,(row>=110).astype(int),0])).reshape(-1,2)
        current=[]
        for start,end in pairs:
            l=start+1.-row[start]/255.
            if start:l-=row[start-1]/255.
            r=end-1.+row[end-1]/255.
            if end<len(row):r+=row[end]/255.
            if r-l<.19:l,r=start+.243,end-.243
            span=[float(l),float(r),float(l),float(r),v,v+1]
            nearest=sorted((max(abs(l-m[2]),abs(r-m[3])),j) for j,m in enumerate(previous))
            if nearest and nearest[0][0]<1.55:
                old=previous.pop(nearest[0][1])
                a0=(old[2]+l)*.5
                b0=(old[3]+r)*.5
                old[2:4]=a0,b0
                span[:2]=a0,b0
                if max(abs(u-v0) for u,v0 in zip(old[:2],(l,r)))<.015:
                    old[5]=v+1
                    current.append(old)
                    continue
            current.append(span)
            strips.append(span)
        previous=current
    def uv(x,z):
        return (-(x+offset[0])/CHAR_HEIGHT,.0,-(z+offset[1])/CHAR_HEIGHT)
    for l,r,u,v,top,bottom in strips:
        a.face(-118 if reflective else -89,PALE,[uv(v,bottom),uv(u,bottom),uv(l,top),uv(r,top)])
    return a

def typeface(p,word,x,y,z,size,shade=(1.,1.,1.)):
    def advance(ch):
        if ch==' ':return .32
        if ch in '.':return .26
        return .649 if ord(ch)<128 else 1.047
    width=sum(map(advance,word))
    at=x+.5*width*size
    for g in word:
        step=size*advance(g)
        if g!=' ':
            reflective=shade!=INK
            p.model(('cut',g,reflective),lambda:cut(g,reflective),at-step*.5,y,z,.0,10,hard=False,dry=True,
                    size=(size,1.,size),tint=shade)
        at-=step
    return width*size


def arrow(a,x,y,z,way,size,shade):
    """Positive X faces left from the approaching driver's seat."""
    def point(t,u):
        if way:t,u=-u*way,t*way
        return (x+t*size,y,z+u*size)
    for part in (((-.086,-.477),(.086,-.477),(.086,.153),(-.086,.153)),
                 ((-.281,.114),(.281,.114),(.0,.499))):
        a.face(-118,shade,[point(*p) for p in part])

def plate(a,material,shade,x,y,z,w,d,h,r):
    """Folded corners on the margins of the face and its backing board."""
    contour=[]
    for dx,dz,phase in [(1.,1.,.0),(-1.,1.,.5),(-1.,-1.,1.),(1.,-1.,1.5)]:
        for t in np.linspace(phase*pi,(phase+.5)*pi,5):
            contour.append((x+(w*.5-r)*dx+r*cos(t),y-d*.5,z+(h*.5-r)*dz+r*sin(t)))
    for j,q in enumerate(contour):
        p=contour[j-1]
        a.face(material,shade,[p,q,(x,y-d*.5,z)])
        a.face(material,tone(shade,.723),[q,p,np.asarray(p)+(0,d,0),np.asarray(q)+(0,d,0)])
    for j,q in enumerate(contour):
        p=contour[j-1]
        a.face(material,tone(shade,.819),np.array([q,p,(x,y-d*.5,z)])+(0,d,0))

@dataclass
class Guide:
    key:str
    origin:float
    way:int
    text:str
    district:int
    exit:int
    metres:float
    style:str
    on_deck:bool=False
    station:float=0.
    @property
    def ahead(self):
        return self.metres-(self.station-self.origin)*self.way
    @property
    def word(self):
        n=self.ahead
        if n>=960:return str(round(n*.001,1))+' 公里'
        return str(int(round(n/10.))*10)+' 米'
    @property
    def tall(self):return self.style in ('span','gateway')

def panel(sign,p,link,arm,low):
    a=Shape()
    bg,hi,trim=PAINT[link.coast]
    if sign.exit:bg=VILLAGE;hi=YELLOW
    size=1.189 if sign.tall else .85
    basez=6.104 if sign.tall else 2.381
    width=max(3.52,(len(sign.text)*.671+1.633))*size
    height=1.63*size
    x=arm-link.half*.53 if sign.tall else -.167*width
    z=basez+height*.5
    plate(a,-91,STEEL,x,.0,z,width+.095,.108,height+.091,.172)
    plate(a,-91,bg,x,-.079,z,width+.033,.063,height+.023,.124)
    plate(a,-118,tone(CREAM,.34),x,-.128,z,width-.027,.041,height-.018,.097)
    plate(a,-89,bg,x,-.155,z,width-.094,.023,height-.095,.091)
    # The driver reads the main name first, then the smaller exit number
    # and distance. Tile dimensions are set from the measured glyph run.
    left=x+width*.5
    arrow(a,left-.596*size,-.201,z,sign.exit,1.117*size,hi if sign.exit else PALE_BLUE)
    text_x=x-.483*size
    span=typeface(p,sign.text,text_x,-.202,z+.282*size,.636*size)
    assert span<width-1.148*size
    distance=sign.word
    if sign.district>0 and not sign.exit:
        shield=text_x+size*.68
        plate(a,-118,hi,shield,-.183,z-.431*size,.664*size,.028,.466*size,.078)
        typeface(p,str(sign.district),shield,-.217,z-.411*size,.396*size,INK)
        text_x-=size*.324
    gap=typeface(p,distance,text_x,-.202,z-.427*size,.383*size,(1.,.913,.73))
    assert gap<width-1.327*size
    for s in (-1.,1.):
        for t in (-1.,1.):
            u=x+s*(width*.5-.137)
            v=z+t*(height*.5-.128)
            a.pole(-91,STEEL,(u,-.173,v),(u,-.201,v),.021,n=6)
        a.block(-91,STEEL,x,.104,z+s*height*.287,width-.19,.11,.081)
        u=x+s*width*.297
        for v in (z-.45*size,z+.45*size):a.block(-91,DARK,u,.139,v,.191,.163,.167)
        a.strut(-91,STEEL,(u,.2,z),(u,.162,z+height*.5+.134),.047,.075)
        a.strut(-91,STEEL,(u,.162,z+height*.5+.134),(u,-.397,z+height*.5+.138),.044,.051)
    a.block(-91,INK,x,-.418,z+height*.5+.108,width*.867,.211,.127)
    # Keep the hood visible. A road luminaire here would bloom against
    # the centre of the face and wash out the destination at dusk.
    a.block(-118,tone(LAMP,.37),x,-.427,z+height*.5+.041,width*.82,.162,.019)
    low.block(-91,bg,x,.0,z,width,.143,height)
    return a,z,width

def mounting(post,link,guide,ground):
    tall=guide.tall
    arm=link.edge+(1.017 if tall else 1.233) if not guide.on_deck else link.edge+.138
    base=post.shift(x=-arm)
    start=ground(base.p)
    bottom=-.636 if guide.on_deck else min(-.401,start-.627)
    top=.099 if guide.on_deck else max(.4,start+.346)
    low=Shape()
    a,z,w=panel(guide,base,link,arm,low)
    y=.437
    timber=link.coast=='W' and not guide.on_deck and not tall
    steel=INK if link.coast in ('S','E') else PAINT[link.coast][0]
    if guide.on_deck:
        a.block(91,STEEL,.387,y,-.394,1.297,.718,.561)
        a.strut(91,STEEL,(.0,y,-.614),(.705,y,.057),.632,.127)
        a.block(91,INK,.0,y,.037,.622,.707,.134)
    else:
        a.block(81,ROADSTONE,.0,y,(bottom+top)*.5,.669,.721,top-bottom)
        a.block(81,WHITE,.0,y,top-.048,.703,.773,.094)
    a.block(-91,steel,.0,y,top+.035,.569,.631,.082)
    for dx in (-.217,.217):
        for dy in (-.241,.241):
            a.drum(-91,MIST,dx,y+dy,top+.066,.039,.063,n=6)
    for shape in (a,low):
        if timber:
            shape.block(87,NUT,.0,y,(top+z+.613)*.5,.235,.226,z+.613-top)
        else:
            shape.drum(91,steel,.0,y,top,.169 if tall else .127,z+.62-top,n=12,top=.117 if tall else .099)
        if tall:
            end=arm-link.half*.53+w*.43
            for up in (-.506,.506):
                shape.strut(91,steel,(.0,y,z+up),(end,y,z+up),.183,.128)
            for j in range(9):
                shape.strut(91,steel,(j*end/9,y,z+(-1)**j*.51),((j+1)*end/9,y,z-(-1)**j*.51),.08,.08)
            shape.strut(91,steel,(.0,y,z-2.133),(1.91,y,z-.505),.133,.158)
    for dz in (-.485,.485):
        a.block(-91,MIST,.0,y,z+dz,.338,.329,.128)
        a.block(-91,INK,.0,y*.65,z+dz,.231,.353,.141)
    a.block(-91,steel,.0,y,z+.656,.234,.245,.084)
    for j in range(3):
        a.block(-91,PALE if j!=1 else YELLOW,.0,y-.132,top+.188+j*.112,.152,.024,.085)
    base.pair(a,low)
    if not guide.on_deck:base.parcel(.0,.18,4.498,2.927,1)
    else:base.parcel(.114,.0,.978,1.349,1)
    return arm,z


class Decisions:
    def __init__(self,info,picks,plans):
        from headlands import PLAN
        from coasthouses import PITCHES
        from walkspan import STREET,AT
        self.info=info
        self.links=info.links
        self.forbidden=defaultdict(list)
        self.frontage=cKDTree(footprints(plans))
        self.selected=[]
        self.support=[]
        for q in read_sites(picks):
            self.keep(q.link,q.side,q.chain,max(12.,q.size[0]*.5+3.817))
        for q in PLAN+PITCHES:self.keep(q.key,q.side,q.chain,q.width*.5+3.514)
        for way in [-1,1]:self.keep(STREET,way,AT-10.,41.)
        self.forks={}
        for k,rows in FORKS.items():
            r=self.links[k]
            for x,y,ident in rows:
                s=project(r,np.array((x,y)))
                self.forks[ident]=k,s
                for way in [-1,1]:self.keep(k,way,s,21.)
    def keep(self,key,way,s,d):
        self.forbidden[key,way].append((s-d,s+d))
    def offer(self,g,before,after):
        l=self.links[g.key]
        v=np.arange(-before,after+1.,1.)
        candidates=g.origin+g.way*v
        s=candidates[(candidates>22.)&(candidates<l.run-21.)]
        for a,b in self.forbidden[g.key,g.way]:s=s[(s<a)|(s>b)]
        if not len(s):return False
        p=l.at(s)
        n=l.cross(s)*g.way
        footing=p[:,:2]+n*(l.edge+(1.017 if g.tall else 1.233))
        land=self.info.ground(footing)-p[:,2]
        centres=self.info.ground(p[:,:2])-p[:,2]
        elevated=centres < -1.33
        clear=np.minimum(abs((s+18.)%36.-18.),abs((s+24.)%48.-24.))
        heading=l.cross(s-24.*g.way)
        ahead=l.cross(s+12.*g.way)
        faces=np.sum(heading*l.cross(s),axis=1)
        sweep=np.sum(heading*ahead,axis=1)
        # Preserve unobstructed pedestrian strips, square approaches,
        # private driveway sweeps and the open view at tunnel mouths.
        valid=(faces>.94)&(sweep>.899)&(clear>4.33)
        valid&=(land<.813)&((land>-1.467)|elevated)
        valid&=(self.frontage.query(footing)[0]>5.233)
        if l.kind=='tube':valid&=(s<74.)|(s>l.run-74.)
        if g.key in GATES:valid&=s>38.
        if g.tall:
            valid&=(np.abs(p[:,2]-l.at(s-21*g.way)[:,2])<1.955)
        else:valid&=~elevated
        if not valid.any():return False
        # A board on the bridge goes on the outside of the parapet.
        # On the bank prefer a shoulder with a visible set of bolts.
        merit=abs(s-g.origin)+333.*(1.-faces)+37.*(1.-sweep)+np.where(elevated,8.,abs(land+.23)*12.)
        k=int(np.argmin(np.where(valid,merit,np.inf)))
        g.station=float(s[k])
        g.on_deck=bool(elevated[k] or (l.kind=='bridge' and 2500<p[k,0]<3718))
        if g.ahead<25.:return False
        u=footing[k]
        if any(np.linalg.norm(u-other)<22. for other in self.support):return False
        self.selected.append(g)
        self.support.append(u)
        self.keep(g.key,g.way,g.station,124.)
        return True
    def junction(self,key,s,take,name,ward):
        l=self.links[key]
        for way in (1,-1):
            d=min(105.,.66*(s if way>0 else l.run-s))
            if d<37.:continue
            branch=take-l.at(s)[:2]
            alignment=l.cross(s)@branch
            if abs(alignment)<1.35:continue
            side=way*(1 if alignment>0. else -1)
            g=Guide(key,s-d*way,way,name,ward,side,d,'turn')
            self.offer(g,42.,min(36.,d-34.))
    def choose(self):
        # Lay out terminal access before the kilometre signs. On these
        # smaller roads the sign means distance to turn, not a new ward.
        for key,place,parent,*_ in FEEDERS:
            if key in ('ridge','adit'):continue
            start=self.links[key]
            s=project(self.links[parent],start.at(.0)[:2])
            for d in (1,-1):self.keep(parent,d,s,17.)
            self.junction(parent,s,start.at(13.)[:2],place,0)
        for key,target,ward in (('dunes','南珠',42),('estuary','月沙湾',44),('river','岬门',52)):
            source,at=self.forks[key]
            link=self.links['baygate' if key=='river' else 'inland']
            ahead=link.at(link.run-13. if key=='estuary' else 13.)
            self.junction(source,at,ahead[:2],target,ward)
        for key,l in self.links.items():
            group=GATES.get(key,BRANCH.get(key))
            if not group:
                if '_' not in key:continue
                group=tuple(int(q) for q in key.split('_'))
            if l.run<319. or l.kind=='tube':continue
            for way,endpoint in ((1,group[1]),(-1,group[0])):
                if isinstance(endpoint,int):
                    title=DIST[endpoint].name
                    ident=endpoint
                    extra=119.9
                elif key in GATES:
                    title='中心岛'
                    ident=0
                    extra=.0
                else:
                    title={'dunes':'月沙湾路口','estuary':'榕港路口','river':'望潮路口'}[endpoint]
                    ident=0
                    extra=.0
                span=key in GATES or key in ('56_60','60_16','23_56','36_61','63_20','42_48','45_51','51_45','55_47','47_55','56_57','61_62','63_64')
                style='gateway' if key in GATES else 'span' if span else 'mile'
                first=min(154.,l.run*.23)
                if key=='36_32':first=112. if way>0 else l.run-331.
                start=first if way>0 else l.run-first
                guide=Guide(key,start,way,title,ident,0,l.run-first+extra,style)
                if not self.offer(guide,124.,128.) and span:
                    self.offer(guide,23.,min(l.run-first-91.,435.))
        return self.selected

def project(l,p):
    closest=int(np.argmin(np.linalg.norm(l.coords[:,:2]-p,axis=1)))
    offsets=np.clip(l.s[closest]+np.arange(-5.997,6.0,.036),.0,l.run)
    return float(offsets[np.argmin(np.linalg.norm(l.at(offsets)[:,:2]-p,axis=1))])

def install(data,grid,parcels,plans,target,proof):
    info=Survey(data,grid)
    choice=Decisions(info,parcels/'turnouts.json',plans/'floors.tsv')
    b=Plans(target,proof,'ZZGuide')
    signs=choice.choose()
    counts=Counter()
    points=defaultdict(list)
    with (proof/'guides.tsv').open('w') as notes,(proof/'truck.views').open('w') as f:
        print('qa183\twheel\t0\t0\t0\t0\t12\t0',file=f)
        for i,g in enumerate(signs):
            label='guide'+str(i)
            r=info.links[g.key]
            u=r.cross(g.station)*g.way
            angle=atan2(-u[1],-u[0])
            p=Plot(b,g.district or 31,r.at(g.station),angle)
            def ground(v):return float(info.ground(v[:2]))-p.p[2]
            mount,z=mounting(p,r,g,ground)
            counts[g.style]+=1
            # Inspect centre and shoulders without sampling the feet of
            # pedestrians on the road side of the kerb.
            s=np.linspace(-15.,8.,27)*g.way+g.station
            line=r.at(s)
            line[:,:2]+=g.way*r.cross(s)*max(r.half-1.322,r.half*.61)
            line[:,2]+=.018
            check(f,label,line,.581)
            if not g.on_deck:
                path=r.at(s)
                path[:,:2]+=r.cross(s)*g.way*(r.half+r.shoulder*.51)
                for j,t in enumerate(path):b.test(label+'_'+str(j),t+[.0,.0,.078])
            name=f'{label}_{g.key}'
            for distance in (16.001,42.001):
                eye=g.station-g.way*distance
                if eye<0. or eye>r.run:continue
                v=r.at(eye)
                v[:2]+=g.way*r.cross(eye)*r.half*.538
                v[2]+=.059
                delta=p.at(-(r.half*.53 if g.tall else mount+.294),.0,z)-v-[.0,.0,1.63]
                yaw=degrees(atan2(delta[1],delta[0]))
                pitch=degrees(atan2(delta[2],np.linalg.norm(delta[:2])))
                b.stamp(name+'d'+str(int(distance)),v,yaw,pitch*.62,hour=13.673)
            print(i,g.key,g.way,round(g.station,2),g.style,g.text,g.district,g.exit,g.word,
                  *p.p.round(3),round(mount,2),int(g.on_deck),file=notes,sep='\t')
            points[g.key].append((g.way,g.text))
    print('paths',len(points),'directions',counts,'glyphs',cut.cache_info(),'gates',[(k,points[k]) for k in GATES])
    b.end()

if __name__=='__main__':install(*map(Path,sys.argv[1:]))

