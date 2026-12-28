"""Openings in railings, raised soil beds, evergreen and hedging plants."""
from fittings import *
from ergonomics import tube,Graphite,Powder,Alloy
from civic import Blue
from shopfront import cycle

def privet(upright):
    """Arching shoots. The smaller leaves face outward towards available sky."""
    r=Room()
    g,b=r.fixed,r.close
    height=.847 if upright else .535
    spread=.344 if upright else .458
    # Branch lengths follow the trimming envelope. Basal and upper leaves
    # differ in both inclination and colour; retain the holes between shoots.
    for i in range(19):
        t=(i+.4)/19
        phi=i*2.39996+(.781 if upright else .0)
        stem=np.array((cos(phi),sin(phi),0.))
        across=np.array((-sin(phi),cos(phi),0.))
        apex=height*(1-.537*t*t)+.051*sin(i*5.71)
        root=stem*.049
        fork=stem*spread*(.18+.35*t)+np.array((.0,.0,apex*.64))
        tip=stem*spread*(.064+.878*t)+np.array((.0,.0,apex))
        if i<12:tube(g,4,cedar,root,fork,.009,5,False)
        tube(b,4,cedar,fork,tip,.005,4,False)
        for j in range(5):
            mix=.071+j*.227
            p=fork+(tip-fork)*mix
            a=phi+((j%2)*2-1)*(.781+.234*sin(i+j))
            def shape(angle,sz,up,origin,mesh):
                n=np.array((cos(angle),sin(angle),0))
                w=np.array((-sin(angle),cos(angle),0))
                lift=np.array((0.,0.,1.))
                high=origin+sz*(.55*n+lift*(.58*up+.139))
                l,r=high-.34*sz*w,high+.34*sz*w
                mid=high+sz*lift*.132
                end=origin+sz*(n+up*lift)
                hue=(.087+.104*t+.038*mix,.223+.068*mix+.083*t,.083+.032*mix)
                if upright:hue=(.058+.033*mix,.193+.095*t,.132+.019*t)
                for pts in ([origin,l,mid],[mid,l,end],[origin,mid,r],[mid,end,r]):
                    mesh.face(3,hue,pts,normal=(0,0,1))
            shape(a,.211-.06*mix,.48+.34*cos(j+phi),p,g)
            shape(a+1.064,.122,.824,p,b)
            shape(a-.945,.14,.47,p,b)
    return r

def curb_bed(width,police):
    r=Room()
    g,d=r.fixed,r.close
    stonework=stone if police else Clay
    g.box(0,stonework,(0,0,-.057),(width,.682,.622),omit=(-3,))
    g.box(36,(.332,.271,.19),(0,0,.277),(width-.127,.573,.047))
    for s in (-1,1):
        g.box(0,Bone,(0,s*.323,.274),(width+.036,.086,.092))
        g.box(0,Bone,(s*(width*.5-.03),0,.273),(.093,.706,.092))
        d.box(20,Graphite,(s*width*.263,-.344,.066),(.128,.027,.059))
    return r

def fence(n,official=True):
    """Rail segment from -length/2 to +length/2. Bottom is recessed into the kerb."""
    r=Room()
    g,d=r.fixed,r.close
    width=n*1.224
    color=Blue if official else Graphite
    g.box(0,CementEdge,(0,0,-.149),(width,.186,.652),omit=(-3,))
    for k in range(n+1):
        x=-width*.5+1.224*k
        if k in (0,n):
            g.box(1,stone,(x,0,.186),(.257,.256,1.557))
            g.box(0,Bone,(x,0,1.012),(.301,.299,.099))
            d.box(20,color,(x,0,1.079),(.274,.278,.046))
        else:
            g.box(20,color,(x,0,.667),(.066,.083,1.093))
            g.box(9,zinc,(x,0,.205),(.109,.117,.144))
        if k==n:break
        for j in range(1,9):
            a=x+j*1.224/9
            if k==0 and j==1 or k==n-1 and j==8:continue
            g.box(20,color,(a,0,.618),(.025,.036,.793),omit=(3,-3))
    for z in (.216,1.001,1.112):
        g.box(20,color,(0,0,z),(width,.059,.051))
    return r

CementEdge=(.505,.548,.577)
def lamp():
    r=Room()
    g,b=r.fixed,r.close
    lathe(g,20,Graphite,(0,0,0),[(.178,.0),(.18,.161),(.132,.197),(.123,.602),(.072,.729),(.04,4.263)],12)
    g.rail(20,Graphite,[(0,0,4.159),(0,-.049,4.32),(0,-.176,4.451),(0,-.392,4.54),(0,-1.163,4.58)],
           [(.037*cos(t),.037*sin(t)) for t in np.arange(8)*pi/4],(1,0,0))
    g.box(20,Graphite,(0,-1.296,4.54),(.36,.812,.104))
    b.box(9,Alloy,(0,-1.293,4.481),(.334,.777,.059))
    b.box(12,Paper,(0,-1.363,4.442),(.293,.573,.029))
    for x in (-.08,.08):g.box(20,zinc,(x,-.029,.077),(.081,.351,.145))
    return r

def streetside(label):
    r=Room()
    g,b=r.fixed,r.close
    if label=='bicycle':
        cycle(r)
        for x in (-.56,.56):
            g.rail(20,Alloy,[(x,0,.018),(x,-.006,.579),(x,-.08,.688),(x,-.284,.713),
                             (x,-.463,.684),(x,-.519,.537),(x,-.519,.02)],
                [(.022*cos(a),.022*sin(a)) for a in np.arange(8)*pi/4],(1,0,0))
    elif label=='produce':
        from goods import apple
        for j in (-1,1):
            x=j*.445
            g.box(4,cedar,(x,0,.213),(.804,.617,.426))
            g.box(4,cedar,(x,0,.509),(.756,.56,.172))
            for k in (-1,1):
                g.box(6,Ash,(x,k*.298,.527),(.805,.032,.231))
                g.box(6,Ash,(x+.392*k,0,.521),(.032,.594,.229))
            for u in range(4):
                for v in range(3):
                    # The produce crate is lowered from the market counter datum.
                    q=r.at(0,0,z=-.551)
                    apple(q.close,x+(u-1.5)*.172,(v-1)*.158,u+v,int(j>0))
    elif label=='bin':
        # Twin waste and bottle returns with flaps and a recessed kick.
        g.box(20,Graphite,(0,0,.067),(.717,.435,.129))
        for i in (-1,1):
            x=i*.209
            g.box(20,Teal if i>0 else Powder,(x,0,.497),(.405,.464,.763))
            g.box(20,Ink,(x,-.045,.954),(.367,.322,.171))
            for s in (-1,1):g.box(20,Alloy,(x+s*.181,0,.991),(.033,.44,.237))
            g.box(20,Alloy,(x,0,1.116),(.414,.497,.061))
            b.box(26,Paper,(x,-.237,.732),(.194,.013,.121))
    else:
        # A menu stand with a folding prop. Faces are separate from the frame.
        for k in (-1,1):
            for s in (-1,1):
                g.beam(6,Oak,(s*.328,k*.309,.016),(s*.328,0,1.17),.066,.056,(1,0,0))
        b.box(6,Oak,(0,0,1.155),(.734,.117,.084))
        for j in range(2):
            y=-.171 if not j else .171
            g.box(20,Ink,(0,y,.626),(.609,.067,.924),[(1,0,0),(0,.966,-.259 if not j else .259),(0,.259 if not j else -.259,.966)])
        for j in range(6):
            b.box(22,Paper,(-.068,-.122-j*.02,.947-j*.076),(.338-.041*(j%3),.01,.016))
    return r
