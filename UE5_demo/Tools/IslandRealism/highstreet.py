"""Locate the original shop doors by the hinge in the shared base pages.

Both the ground-floor businesses and the surrounding land predate the
residential infill. Never move the original door, hinge, parcel or storey;
saved resident, delivery and household indices must stay stable.
"""
from publicworks import *
import headlands,yards,citywork,curbgarden,shopfit,produce
from functools import lru_cache
from scipy.spatial import cKDTree
from region import rot
from PIL import Image,ImageDraw
from collections import defaultdict

BRONZE=(.363,.212,.098)
WOOD=(.256,.116,.061)
OAK=(.426,.263,.139)
SKY=(.136,.251,.296)
TIN=(.276,.299,.294)
IVORY=(.676,.642,.507)
VINE=(.047,.097,.057)
SHELL=(.548,.469,.338)
PITCH=(.043,.041,.038)
STONE=(.41,.402,.369)
PAPER=(.768,.714,.601)
GOLD=(.793,.482,.096)
MARINE=(.039,.157,.253)
CARMINE=(.441,.064,.034)
WHITE=(.742,.737,.674)
GLASS=(.063,.179,.198)
INK=(.047,.061,.067)
BULB=(.803,.571,.263)
SHADES=(
 ('#6d2e22',(.421,.102,.067)),
 ('#16443a',(.041,.174,.104)),
 ('#133b58',(.042,.142,.243)),
 ('#563b24',(.241,.124,.061)),
 ('#502b3f',(.254,.073,.113)),
 ('#20343a',(.054,.098,.096)),
 ('#854219',(.519,.147,.034)),
 ('#254c51',(.056,.178,.193)),
 ('#2d333f',(.073,.076,.112)),
 ('#405338',(.121,.197,.083)),
 ('#462125',(.226,.04,.06)),
 ('#2b4c73',(.04,.137,.331)))

class Fronts:
    def __init__(self,p):
        self.p=p
        self.names={}
        self.labels={}
        self.plots={}
        self.pieces=defaultdict(list)
        self.omit=set()
        data=(p.data/'Lanwan/Doors.tsv').read_text(encoding='utf-8-sig').splitlines()
        leaves=np.stack([rs[0] for k,x,y,rs in p.pages if k==12 and len(rs)>1])
        arr=leaves[:,[9,17,13]]
        tree=cKDTree(arr)
        for j,row in enumerate(data[:238]):
            address,label,x,y,z=row.split('\t')
            pos=np.array([x,y,z],float)
            gap,i=tree.query(pos)
            assert gap<.031 and int(address)==j+1,(label,gap)
            axis=atan2(leaves[i,14],leaves[i,6])-pi*.5
            point=pos.copy()
            point[:2]-=.74*rot(axis)[0]
            self.plots[j+1]=Local(p,point,axis)
            self.names[j+1]=label
        centres=np.array([s.origin for s in self.plots.values()])
        index=cKDTree(centres)
        # Only the coloured cloth awnings and the small repeated barber
        # trims are removable. None of the collision or entry records are
        # candidates, including those on a page with other shops.
        for page,(k,x,y,rs) in enumerate(p.pages):
            if k not in (1,14):continue
            ids,finish=rs[:,:2].view('<i4').T
            slots=np.flatnonzero((finish==23)&np.isin(ids,[2867,3009,3016,6898,6877]))
            for slot in slots:
                v=rs[slot]
                gap,j=index.query(v[[9,17,13]])
                if gap>.041:continue
                self.pieces[j+1].append((page,int(slot),int(ids[slot]),23))
    def __getitem__(self,k):
        return self.plots[k]
    def call(self,k,name):
        original=self.names[k]
        text=original.partition(' ')[0]+' '+name
        assert k not in self.labels or self.labels[k]==text
        assert len(name)>1 and not any(ch in text for ch in '\n\t\r')
        self.labels[k]=text
    def remove(self,k,trim=True):
        count=0
        for item in self.pieces[k]:
            if item in self.omit:continue
            a,j,model,mat=item
            if not trim and model in (6877,6898):continue
            assert model<self.p.base
            assert self.p.pages[a][0]==(14 if model in (6877,6898) else 1)
            assert int(self.p.pages[a][3][j].view('<i4')[0])==model
            for variant in (1,2,4):self.p.revisions[variant].append(item)
            self.omit.add(item);count+=1
        self.p.stats['old_canopies_replaced']+=count
        return count
    def write(self):
        # The current street must still match before applying any name.
        # No placeholder entries, alternate world coordinates or extra pins.
        with (self.p.out/'Shopfronts.tsv').open('w',encoding='utf-8')as f:
            for k,name in sorted(self.labels.items()):
                print(k,self.names[k],name,sep='\t',file=f)
        self.p.stats['named_addresses']=len(self.labels)
        # Material slot 29 maps one physical 1.6 x .4 m plaque to each
        # 512 x 128 cell. Retain the address UVs used in older buildings.
        # Render only the public addresses. The residential register,
        # encoded below these rows, remains in its original order.
        atlas=self.p.atlas
        with Image.open(self.p.data/'Union/Addresses.png') as source:
            assert source.size==(4096,4096)
            plaques=source.convert('RGB')
        dr=ImageDraw.Draw(plaques)
        for k,label in sorted(self.labels.items()):
            street,_,name=label.partition(' ')
            assert name and self.names[k].partition(' ')[0]==street
            x,y=(k-1)%8*512,(k-1)//8*128
            bg=SHADES[(k+k//7)%len(SHADES)][0]
            c='#fde3ab' if k%3 else '#fff7dd'
            dr.rectangle((x,y,x+511,y+127),fill=bg)
            dr.rectangle((x+8,y+8,x+503,y+119),outline=c,width=3)
            dr.line((x+122,y+13,x+122,y+114),fill=c,width=3)
            dr.text((x+66,y+51),f'{k:03}',font=atlas.font(43),anchor='mm',fill=c)
            dr.text((x+66,y+93),'LANWAN',font=atlas.font(16),anchor='mm',fill=c)
            for text,cy,start in ((name,46,51),(street,94,21)):
                size=start
                while atlas.font(size).getlength(text)>361:size-=1
                assert size>=15
                dr.text((x+313,y+cy),text,font=atlas.font(size),anchor='mm',fill=c)
        plaques.save(self.p.out/'Addresses.png',compress_level=4)

def fronts(p):
    if not hasattr(p,'historic_streets'):
        q=p.historic_streets=Fronts(p)
        for addr,title in ((179,'邻里中心 · 南场航空公园'),(184,'松原游泳场'),(185,'静园'),
              (202,'航模研学中心 · 南场东馆'),(203,'飞行俱乐部 · 海岬机场旧航站楼'),(204,'海岛航空史馆 · 南场西馆')):
            q.call(addr,title)
            q.remove(addr)
    return p.historic_streets

def facade(s,width,style,shade,side=0,base=2.872,depth=1.943):
    """Edge hardware, seam tape, scalloped valances and return brackets.
    All five variants clear a 2.45 m swing even with the old canopy below."""
    m,b,d=Mesh(),Mesh(),Mesh()
    c=SHADES[shade%len(SHADES)][1]
    a=width*.5;h=base
    style%=6
    wid=max(6,round(width/.463))
    def p(x,q):
        if style==0:return (x,-.239-q*depth,h+.507-.461*q)
        if style==1:return (x,-.263-q*depth,h+.232-.063*q)
        if style==2:return (x,-.234-sin(1.46*q)*depth,h+.827-.781*(1.-cos(1.46*q)))
        if style==3:return (x,-.224-q*depth,h+.618-.481*q-.123*sin(pi*q))
        if style==4:return (x,-.331-q*depth,h+.242+.316*(1-abs(x/a))-.126*q)
        return (x,-.31-q*depth,h+.417-.256*q)
    for i in (-1,1):
        x=i*(a-.081)
        u,v=p(x,0),p(x,1)
        for z in (h-.24,h+.133):
            box(d,68,TIN,x,-.321,z,.213,.156,.133)
        b.beam(68,INK,(x,-.191,h-.377),v,.067,.062,(1.,.0,.0))
        tube(b,68,TIN,(x,-.319,h+.128),p(x,.718),.033,7)
        if style!=2:
            m.beam(68,BRONZE,u,v,.067,.074,(1.,.0,.0))
        else:
            for j in range(8):
                tube(b,68,BRONZE,p(x,j/8.),p(x,(j+1)/8.),.032,7)
    parts=6 if style in (2,3) else 1
    for j in range(wid):
        l=width*j/wid-a;r=l+width/wid
        if style in (0,2,3):
            col=(IVORY if (j+side)%(4 if style==3 else 3)==0 else c) if style!=2 else tint(c,.895+.079*sin(j*1.3))
            for k in range(parts):
                pa,pb=p(l,k/parts),p(l,(k+1)/parts)
                face=[pa,pb,p(r,(k+1)/parts),p(r,k/parts)]
                m.face(78,col,face);m.face(78,col,face[::-1])
                tube(d,68,BRONZE if style==2 else SHELL,pa,pb,.009,5)
            for t in range(5):
                x=l+(r-l)*t/5.;u=x+(r-l)/5.
                f0,f1=p(x,1),p(u,1)
                u0=np.array(f0)-(.0,.0,.12+.084*sin(pi*t/5))
                u1=np.array(f1)-(.0,.0,.12+.084*sin(pi*(t+1)/5))
                d.face(78,col,[f0,f1,u1,u0],normal=(0.,-1.,0.))
                d.face(78,col,[f0,u0,u1,f1],normal=(0.,1.,0.))
                tube(d,78,IVORY,u0,u1,.012,6)
        else:
            wood=style==5
            x=(l+r)*.5
            m.beam(4 if wood else 68 if style==4 else 70,
                tint(OAK,.851+.273*cos(j*1.691)) if wood else c if style==4 else GLASS,
                p(x,0.),p(x,1.),r-l-(.053 if wood else .008),.114 if wood else .057,(1.,.0,.0))
            if j%3==0 or j==wid-1:
                b.beam(68,INK,p(l,.0),p(l,1.),.057,.081,(1.,.0,.0))
            if j%5==2:
                x,y,z=p(l,.941)
                box(d,67,BULB,x,y,z-.105,.327,.094,.067)
    for j in range(2):
        u=np.array(p((j-1)*a,1.));v=np.array(p(j*a,1.))
        m.beam(68,c,u,v,.116,.169 if style==1 else .096)
    s.put(m,11);s.put(b,1);s.put(d,3)

def woodwork(s,width,hue,key,lights=True):
    b,d=Mesh(),Mesh()
    c=SHADES[hue%len(SHADES)][1]
    for sign in (-1,1):
        x=sign*(width*.5-.109)
        box(b,4 if key%3 else 68,c,x,-.482,1.705,.213,.245,3.521)
        box(b,0,STONE,x,-.49,.167,.33,.337,.414)
        box(d,68,BRONZE,x,-.49,.42,.289,.295,.111)
        box(d,68,TIN,x,-.49,3.537,.361,.394,.137)
        if not lights:continue
        x=sign*(width*.5-.466)
        box(b,68,INK,x,-.414,2.517,.112,.145,.372)
        tube(b,68,INK,(x,-.346,2.613),(x,-.873,2.614),.046,8)
        tube(b,68,INK,(x,-.879,2.433),(x,-.879,2.651),.028,8)
        tube(d,68,c,(x,-.876,2.417),(x,-.876,2.308),.077,10,.222)
        tube(d,67,BULB,(x,-.876,2.138),(x,-.876,2.337),.132,10)
        tube(d,68,INK,(x,-.876,2.117),(x,-.876,2.152),.16,10)
    s.put(b,1);s.put(d,3)
