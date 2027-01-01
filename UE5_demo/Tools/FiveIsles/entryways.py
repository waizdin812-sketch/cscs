"""Swing doors built for the roads between the island towns.
The hinge stays at local zero. Preserve the original reveal and door
page, including its moving mesh, collision, handle and opening convention.
"""
from itertools import product
from forms import Shape,pi,sin,cos,tone,srgb,BRASS,BRONZE,WHITE,GLAZE,MIST,CREAM,DARK,TEAL,NUT,ASH,CEDAR,PLUM
from parcels import Plot
from postmarks import DEPARTMENTS,HOME

CHOICE={
    'N':'glacier cross brace arched',
    'W':'brace cross frame cottage',
    'E':'hatch flush frame arched',
    'S':'louvre hatch frame cottage'
}
PAINT={
    'N':['855231','365950','584235','943d2e','75604a'],
    'W':['714735','864131','35564b','9d7553','6c8488'],
    'E':['375059','425f71','53423a','595348','954e34'],
    'S':['136367','9b7553','9e593f','2e5c78','4d634c']
}
METAL=srgb('4b4945')
WHISPER=srgb('ddcda9')

def hardware(a,bar=False,handle=BRASS):
    for s in (-1.,1.):
        a.block(-90,handle,.057*s,1.316,1.067,.029,.111,.248)
        if not bar:
            a.pole(-90,handle,(.057*s,1.317,1.105),(.126*s,1.317,1.105),.028,n=10)
            a.pole(-90,handle,(.131*s,1.062,1.105),(.131*s,1.348,1.105),.021,n=10)
            a.pole(-90,handle,(.131*s,1.081,1.105),(.095*s,1.056,1.105),.02,n=8)
        else:
            for z in (.831,1.571):
                a.pole(-90,handle,(s*.049,1.336,z),(s*.147,1.336,z),.026,n=8)
            a.drum(-90,handle,s*.145,1.336,.774,.028,.848,n=10)
        a.pole(-91,DARK,(s*.071,1.311,.998),(s*.087,1.311,.998),.017,n=9)
    for z in (.261,1.248,2.159):a.drum(-91,METAL,.042,.031,z,.029,.134,9)

def glazed(kind,c):
    a=Shape()
    m=91 if kind=='atrium' else 87
    base=.113 if kind=='atrium' else .729 if kind=='cottage' else 1.432
    top=2.32
    for y in (.092,1.392):
        a.block(m,c,.0,y,1.25,.098,.156,2.446)
    a.block(m,c,.0,.743,base*.5+.011,.086,1.198,base-.022)
    a.block(m,c,.0,.743,2.388,.088,1.213,.156)
    a.block(111,GLAZE,.0,.743,(base+top)*.5,.026,1.163,top-base)
    for z in (base,top):a.block(m,c,.0,.747,z,.097,1.162,.105)
    for s in (-1.,1.):
        a.block(-90,BRASS,s*.05,.747,.122,.015,1.239,.126)
        if kind=='atrium':
            for z,h in ((1.34,.095),(1.441,.025)):
                a.block(-96,CREAM,.016*s,.748,z,.005,1.173,h)
            a.block(-91,MIST,s*.056,.841,2.358,.039,.381,.093)
        else:
            a.block(-87,tone(c,.76),s*.049,.742,base*.516,.024,1.004,base-.277)
            a.block(-87,tone(c,1.235),s*.068,.74,base*.516,.023,.884,base-.427)
    if kind=='glacier':
        for y in (.555,.92):a.block(87,c,.0,y,1.839,.068,.054,.789)
        a.block(87,c,.0,.743,1.914,.058,1.193,.061)
    elif kind=='cottage':
        a.block(87,c,.0,.743,1.519,.06,.063,1.544)
        for y in (1.172,1.798):a.block(87,c,.0,.743,y,.066,1.179,.061)
    hardware(a,kind=='atrium',MIST if m==91 else BRASS)
    return a

def solid_leaf(style,c):
    a=Shape()
    m=91 if style in ('hatch','steel') else 87
    a.block(m,c,.0,.742,1.25,.069,1.459,2.45)
    for side in (-1.,1.):
        u=side*.045
        for y in (.076,1.408):a.block(-m,tone(c,.67),u,y,1.253,.028,.106,2.429)
        for z in (.127,2.358):a.block(-m,tone(c,.76),u,.747,z,.028,1.275,.156)
        if style in ('frame','cross','arched'):
            for i,(z,h) in enumerate(((.489,.472),(1.078,.527),(1.859,.826))):
                n=2 if style=='cross' or (style=='frame' and i==0) else 1
                if style=='arched' and i==2:
                    for j in range(11):
                        p=.224+j*.104
                        top=1.536+.571*(1.-((j-5)*.164)**2)**.5
                        a.block(-m,tone(c,1.26 if j%2 else .954),.043*side,p,(1.446+top)*.5,.025,.099,top-1.446)
                    continue
                for k in range(n):
                    w=1.097/n;y=.741+(k-(n-1)*.5)*(w+.068)
                    a.block(-m,tone(c,.76),u,y,z,.023,w,h)
                    a.block(-m,tone(c,1.254),.059*side,y,z,.028,w-.081,h-.094)
        elif style=='brace':
            for j in range(8):
                a.block(-87,tone(c,.811+.071*(j%4)),u,.217+.15*j,1.251,.021,.133,2.171)
            for z in (.332,1.198,2.207):
                a.block(-87,tone(c,1.21),side*.065,.744,z,.038,1.216,.133)
                for y in (.237,1.207):a.pole(-91,METAL,(.089*side,y,z),(.11*side,y,z),.02,n=7)
            for y,z,p,t in ((.213,.367,1.217,1.169),(1.217,1.277,.213,2.167)):
                a.strut(-87,tone(c,1.167),(side*.06,y,z),(side*.06,p,t),.029,.131)
        elif style=='louvre':
            for j in range(18):
                a.block(-88,tone(c,.874+.1*(j%3)),side*.053,.744,.346+.11*j,.057,1.151,.096)
            a.block(-87,c,side*.071,.711,1.304,.054,.056,2.122)
        elif style=='steel':
            for j in range(9):
                a.block(-91,tone(c,1.33),u,.211+.133*j,1.286,.034,.057,2.1)
            for z in (.418,2.188):a.block(-91,METAL,side*.061,.743,z,.051,1.207,.194)
            for j in range(4):
                a.block(-91,METAL,side*.07,.751,1.536+.079*j,.043,.792,.041)
        elif style=='hatch':
            a.pole(-90,BRASS,(side*.034,.727,1.718),(side*.096,.727,1.718),.366,n=20)
            a.pole(-91,DARK,(side*.095,.727,1.718),(side*.113,.727,1.718),.312,n=20)
            # Opal backing behind the fitted circular pane.
            a.pole(-111,GLAZE,(side*.113,.727,1.718),(side*.128,.727,1.718),.29,n=20)
            for i in range(12):
                y=.727+.337*sin(pi*i/6)
                z=1.718+.337*cos(pi*i/6)
                a.pole(-91,MIST,(side*.096,y,z),(side*.117,y,z),.014,n=6)
            a.block(-91,METAL,side*.046,.743,.23,.032,1.218,.21)
        else:
            for j in range(5):a.block(-90,BRONZE,u,.743,.476+.376*j,.023,1.163,.016)
            a.block(-87,tone(c,.773),u,.304,1.256,.034,.206,2.147)
    hardware(a,False,MIST if m==91 else BRASS)
    return a

class Address(Plot):
    """A local door schedule scoped to a single building, including shifts
    to upper floors. Older districts keep their original joinery."""
    def __init__(self,root,unit):
        super().__init__(root.plans,root.key,root.p,root.a,root.service)
        self.unit=unit
    def shift(self,*a,**kw):return Address(super().shift(*a,**kw),self.unit)
    def lit(self,hours):return Address(super().lit(hours),self.unit)
    def door(self,style,x,y,z,angle,design,inside=False,span=1.47,height=2.48):
        h=self.unit
        seed=h.theme*13+h.key+h.plan*7
        choices=CHOICE[h.coast].split()
        if style[0]=='entry':
            if self.p[2]>h.lot.doorbase+2.47:choices=['atrium','cottage','glacier']
            elif h.job in DEPARTMENTS:
                if h.coast=='E':choices=['atrium','atrium','cottage']
                elif h.coast=='N':choices=['glacier','cottage']
                else:choices=['atrium','cottage']
            elif h.job in ('cargo','tanks','forge','timber','radio'):choices=['steel','brace','hatch']
            elif h.job=='villa':choices=['frame','arched','atrium']
            paint=srgb(PAINT[h.coast][(h.key+h.theme)%5])
        elif style[0]=='room':
            choices=['louvre','frame','flush','cross','arched']
            seed+=int(self.p[2]//3.17)
            paint=(CEDAR,ASH,NUT,srgb('8e9383'),srgb('a39674'))[(h.theme+int(x*.44))%5]
        else:return super().door(style,x,y,z,angle,design,inside,span,height)
        mode=choices[seed%len(choices)]
        maker=glazed if mode in ('atrium','cottage','glacier') else solid_leaf
        super().door(('verge',mode,paint),x,y,z,angle,lambda:maker(mode,paint),inside,span,height)
