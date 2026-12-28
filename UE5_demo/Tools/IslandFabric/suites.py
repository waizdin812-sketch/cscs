"""Assembled room types. The room origin is on top of the finished structural floor."""
from public_rooms import *
from apartments import opening,partition

def compartment(r,hotel):
    """A sliding entry leads to a bed, desk and wardrobe with a low service return."""
    g,d=r.fixed,r.close
    # Return walls and a full-height opening provide privacy from the elevator.
    partition(r.at(-2.339,0,pi*.5),0,0,5.04)
    partition(r.at(2.339,0,pi*.5),0,0,5.04)
    opening(r,0,-2.498,-2.402,2.402,-.454,1.376,slide=True)
    partition(r,.0,2.463,4.65,1.225,.167,6,Oak)
    bed(r.at(.531,1.119),1.654,Teal if hotel else Night)
    for s in [-1,1]:
        x=.514+1.14*s
        cupboard(r.at(x,1.921),.488,.597,.512,1,Ash,True)
        tasklight(d,x,1.951,.528,iron)
    cupboard(r.at(-1.948,-.577,pi/2),2.317,.603,2.366,4,Oak)
    table(r.at(1.825,-1.037,-pi/2),1.773,.79,.751,Ash,True)
    chair(r.at(1.148,-1.034,-pi/2-.076),Oak,Clay)
    book(d,1.712,-.661,.756,Teal)
    tasklight(d,1.97,-1.675,.769)
    if hotel:
        # A folding suitcase stand beside the wardrobe.
        for y in (1.238,1.799):
            for s in [-1,1]:
                g.beam(20,iron,(-1.689+s*.282,y,.017),(-1.689-s*.31,y,.641),.047,.04)
        g.box(23,Sea,(-1.689,1.519,.643),(.654,.663,.043))
    else:
        table(r.at(-1.689,1.752),.658,.745,.878,Oak)
        lathe(d,22,Clay,(-1.654,1.755,.881),[(.103,0),(.168,.146),(.071,.297),(.083,.469),(.056,.471),(.044,.316)],13)
    fixture(d,-.047,-.226,3.54,2.27,.219,Clay)
    g.face(33,(.968,.927,.776),[(-2.279,-2.45,.008),(2.279,-2.45,.008),(2.279,2.39,.008),(-2.279,2.39,.008)])

def kitchenette(r):
    g,d=r.fixed,r.close
    partition(r,0,1.984,3.996,2.75,.181,3,Bone)
    kitchen(r.at(-.197,1.554),Felt)
    shelf(r.at(1.564,1.568),.646,1.813,'tea')
    table(r.at(-.09,-.665),1.84,.814,.847,Ash)
    for s in [-1,1]:
        chair(r.at(.498*s,-1.375),Oak,Teal)
        mug(d,.432*s,-.711,.849,Bone)
    book(d,.744,-.441,.852,Clay)
    ceiling(d,3.561,0,.29)

def passenger(r,back=True):
    """Paired bolted seat rails leave a gap for luggage and wheelchair access."""
    g,d=r.fixed,r.close
    for s in ([-1,1] if back else [1]):
        q=r.at(0,-s*.365,0 if s>0 else pi)
        a,b=q.fixed,q.close
        a.box(20,iron,(0,0,.327),(3.252,.129,.12))
        for x in [-1.181,1.181]:
            a.beam(20,Steel,(x,-.183,.048),(x,.027,.33),.083,.106,(1,0,0))
            a.box(20,iron,(x,.0,.04),(.092,.602,.078))
        for j in range(5):
            x=(j-2)*.636
            a.box(20,Steel,(x,0,.403),(.556,.514,.045))
            a.beam(20,iron,(x,.193,.351),(x,.326,.956),.557,.054,(1,0,0))
            padded(b,Sea,(x,-.021,.458),(.563,.527,.084))
            padded(b,Sea,(x,.19,.731),(.552,.116,.482),tilt=-.123)
            if j in (0,2,4):
                for k in [-1,1]:
                    a.box(9,zinc,(x+k*.301,.1,.514),(.038,.049,.285))
                    b.box(26,Ink,(x+k*.301,-.04,.658),(.054,.391,.039))

def bathing(r):
    """Lockers on a tile plinth, coat hooks and a drained changing bench."""
    g,d=r.fixed,r.close
    g.box(38,Bone,(0,1.544,1.219),(3.53,.163,2.429))
    g.box(38,Bone,(0,1.118,.097),(3.384,.719,.193))
    for j in range(6):
        x=.535*(j-2.5)
        g.box(20,Steel,(x,1.146,1.2),(.518,.61,2.047))
        for z in [.702,1.716]:
            g.box(20,Teal,(x,.835,z),(.498,.054,.976))
            d.box(9,zinc,(x+.148,.786,z-.056),(.041,.065,.127))
            for v in range(4):d.box(26,Ink,(x,.801,z+.271+.031*v),(.189,.015,.014))
    for x in [-1.235,1.235]:g.box(20,iron,(x,-.478,.212),(.143,.53,.419))
    for i in range(4):g.box(6,Ash,(0,-.682+i*.128,.448),(3.175,.116,.051))
    ceiling(d,3.56)

def display(r):
    """Low, two-sided merchandise stand with integral plinth and stock."""
    g,d=r.fixed,r.close
    g.box(6,Oak,(0,0,.103),(3.121,1.038,.207))
    for s in [-1,1]:
        shelf(r.at(0,-s*.236,0 if s>0 else pi,z=.208),3.09,1.467,'store')
    g.box(6,Ash,(0,0,1.69),(3.17,1.11,.09))

def reading(r):
    shelf(r.at(0,1.771),3.47,2.273,'book')
    table(r.at(0,-.481),2.524,.853,.77,Oak)
    for s in (-1,1):
        chair(r.at(s*.61,-1.246).post('read',int(s<0)),Oak,Sea)
        tasklight(r.close,s*.979,-.346,.774,Teal)
        book(r.close,s*.609,-.54,.773,Clay)
    ceiling(r.close,3.544)

def pew(r):
    g,d=r.fixed,r.close
    for x in (-1.682,.0,1.682):
        g.box(4,cedar,(x,.021,.247),(.096,.643,.49))
        g.box(6,Oak,(x,.296,.738),(.09,.083,.738))
    g.box(6,Ash,(0,0,.478),(3.618,.531,.06))
    g.box(6,Oak,(0,.317,.875),(3.645,.093,.348))
    d.box(4,Ash,(0,.312,1.064),(3.74,.174,.064))
    d.box(6,Oak,(0,.439,.704),(3.585,.199,.043))

def make(name):
    from offices import special
    r=Room()
    if name in special:special[name](r)
    elif name in ('suite','hotel'):compartment(r,name=='hotel')
    elif name=='reception':
        welcome(r)
        ceiling(r.close,3.585)
    elif name=='cafe':dining(r,True)
    elif name=='screened':
        private_office(r)
        ceiling(r.close,3.518)
    elif name=='sofa':
        sofa(r,Sea,1.92)
        r.at(.397,-.116,pi).post('break',2)
    elif name=='parlour':
        lounge(r)
        fixture(r.close,.0,.0,3.591,2.239,.279,Clay)
    elif name in ('desk','pair'):
        deskbank(r,name=='pair')
        ceiling(r.close,3.599,0,0,1.21 if name=='pair' else 2.251)
    elif name in ('huddle','conference'):
        meeting(r,name=='conference')
        ceiling(r.close,3.594)
    elif name=='kitchen':kitchenette(r)
    elif name=='shop':display(r)
    elif name=='bench':passenger(r)
    elif name=='pew':pew(r)
    elif name=='library':reading(r)
    elif name=='gallery':gallery(r,3.749)
    elif name=='bookcase':
        shelf(r,2.754,2.267,'book')
        r.at(.309,-.763).post('review',3)
    elif name=='boxroom':shelf(r,2.231,2.12,'store')
    elif name=='machine':workbench(r)
    elif name=='lockers':bathing(r)
    elif name=='vanity':
        cupboard(r,2.818,.684,.782,4,Teal)
        for u in (-.717,.717):sink(r.at(u,0,z=.812),True,True)
        r.fixed.box(38,Paper,(0,.398,.913),(2.879,.123,1.823))
        r.close.box(20,Steel,(0,.314,1.441),(2.476,.061,.679))
    elif name=='dorm':
        partition(r,0,1.44,2.489,1.791,.159,4,Oak)
        bed(r.at(-.334,.17),1.486,Felt)
        cupboard(r.at(.846,1.024),.562,.604,.568,1,Oak,True)
        tasklight(r.close,.83,1.08,.581)
    elif name=='crates':
        for x,y,n in [(-.659,.18,1),(.526,.284,2),(.478,-.531,1)]:
            for i in range(n):
                r.fixed.box(6,Oak,(x,y,.313+.652*i),(1.017,.751,.612))
                for v in (-.348,.348):r.close.box(4,Ash,(x+v,y,.317+.652*i),(.061,.783,.636))
    else:raise ValueError(name)
    return r
