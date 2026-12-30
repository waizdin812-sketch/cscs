"""Prefabricated trusses, maintenance bays and weather protection.

The internal grid is sized from the actual span. Walls stop at the
door jambs. The navigable threshold follows the clear aperture, with
no collision shim crossing the floor.
"""
from publicworks import *
import freight,logistics,billets

RIVET=(.134,.167,.169)
OXIDE=(.316,.118,.07)
THERMAL=(.495,.546,.512)
OAK=(.326,.199,.093)
RESCUE=(.628,.076,.026)
MARINE=(.042,.147,.237)
SAND=(.539,.411,.251)
BOTTLEBLUE=(.031,.179,.234)
FELT=(.091,.104,.114)
OCHRE=(.629,.281,.069)

def place(t,shape,near=1):
    t.put(shape[0],10,True)
    if len(shape)>1:t.put(shape[1],near)
    if len(shape)>2:t.put(shape[2],3)

@lru_cache(maxsize=48)
def web(span,high,rise,shade):
    g,b=Mesh(),Mesh()
    e=span*.5
    for a in (-1,1):
        # Wide flanges to either side of the lighter web.
        x=a*(e-.182)
        cap(g,68,shade,x,.0,.0,.243,.124,high+.063)
        for i in (-1,1):cap(b,68,shade,x+.128*i,.0,.06,.053,.293,high+.061)
        box(g,60,GRANITE,x,.0,.201,.491,.571,.439)
        cap(b,69,CIDER,x-a*.149,.0,.393,.116,.321,1.031)
        for k in range(3):box(b,69,COAL,x-a*.153,.0,.527+k*.319,.121,.342,.114)
        b.beam(68,shade,(x,.0,high-1.661),(x*.691,.0,high-.346),.123,.176)
        b.beam(68,shade,(e*a,.0,high),(.0,.0,high+rise),.158,.232)
        n=max(3,round(e/2.02))
        for j in range(n):
            u=x*(1.-j/n)
            v=x*(1.-(j+1)/n)
            b.beam(68,shade,(u,.0,high-.226),(u,.0,high+rise*j/n),.083,.062)
            b.beam(68,shade,(u,.0,high-.226),(v,.0,high+rise*(j+1)/n),.082,.072)
    box(b,68,shade,.0,.0,high-.304,span-.431,.167,.149)
    box(b,68,shade,.0,.0,high+.5*rise-.122,.163,.152,rise+.32)
    for a in (-.29,.29):
        cap(b,68,RIVET,a*span,.0,high-.804,.022,.022,.496)
        box(b,68,BRUSH,a*span,.0,high-.883,1.896,.386,.176)
        box(b,67,LAMP,a*span,.0,high-.987,1.711,.316,.052)
    return g,b

@lru_cache(maxsize=80)
def roofbay(w,d,h,rise,color,panels,outer):
    g,b=Mesh(),Mesh()
    span=w*.5
    for a in (-1,1):
        x=span*a
        # Paneled steel skirt, continuous band of clerestory lights,
        # weather cap and eaves gutter running between downpipes.
        cap(g,1,COBBLE,x,.0,-.061,.288,d,.914)
        cap(g,outer,THERMAL,x,.0,.841,.177,d,h-2.693)
        cap(g,70 if panels else outer,GLASS if panels else THERMAL,x,.0,h-1.856,.132,d,1.331)
        cap(g,outer,color,x,.0,h-.532,.218,d,.624)
        for z in (.853,h-1.811,h-.553):box(b,68,color,x,.0,z,.286,d,.089)
        for j in range(5):
            y=d*((j+.5)/5.-.5)
            box(b,68,RIVET,x,y,h-1.177,.222,.048,1.292)
            box(b,68,BRUSH,x+a*.103,y,h*.373,.046,.052,h*.743)
        box(b,68,SLATE,x+a*.428,.0,h-.036,.258,d,.193)
        box(b,68,SLATE,x+a*.481,.0,h+.04,.159,d,.123)
        g.beam(55,color,(x+a*.539,.0,h+.079),(.0,.0,h+rise+.149),d,.14)
        for j in range(4):
            box(b,68,RIVET,x*(1.-j*.25),.0,h+rise*j*.25-.003,.134,d,.139)
    box(b,68,BRUSH,.0,.0,h+rise+.213,.459,d,.117)
    return g,b

@lru_cache(maxsize=48)
def endframe(w,h,rise,c,opening,outer):
    g,b=Mesh(),Mesh()
    e=.5*w
    p=.5*opening
    openingheight=min(h-1.14,4.982)
    for a in (-1,1):
        x=(e+p)*a*.5
        cap(g,outer,THERMAL,x,.0,-.103,e-p,.217,h+.161)
        cap(b,1,GRANITE,x,-.048,-.087,e-p,.264,.892)
        for i in range(max(1,int((e-p)/.97))):
            box(b,68,ALLOY,(e-.531-.964*i)*a,-.129,h*.526,.044,.058,h*.863)
        g.face(outer,THERMAL,[(-e,.017*a,h-.023),(e,.017*a,h-.023),(.0,.017*a,h+rise+.149)],normal=(0,a,0))
        b.beam(68,c,(x*0.,-.127,h+rise+.142),((e+.535)*a,-.127,h+.056),.221,.244)
        tube(b,68,BRUSH,(a*(e+.242),-.241,-.036),(a*(e+.274),-.243,h+.083),.084,7)
        for z in (1.04,h-.37):box(b,68,RIVET,(e+.183)*a,-.237,z,.41,.186,.062)
        if opening:
            cap(g,68,RIVET,a*(p+.09),-.014,.0,.196,.424,openingheight+.137)
            cap(b,69,CIDER,a*(p+.196),-.289,.109,.291,.193,1.588)
            for j in range(4):box(b,69,BLACK,(p+.196)*a,-.392,.292+.376*j,.29,.018,.163)
            tube(b,68,BRUSH,(a*(p+.784),-.88,openingheight+.46),(a*(p+.784),.0,openingheight+.632),.061,7)
            box(b,67,LAMP,a*(p+.784),-.873,openingheight+.473,.516,.32,.118)
    box(b,68,c,.0,-.171,h-.194,w+.36,.227,.489)
    if opening:
        cap(g,55,c,.0,.0,openingheight,opening,.33,h-openingheight+.1)
        tube(b,68,RIVET,(-p-.44,-.312,openingheight+.513),(p+.44,-.312,openingheight+.513),.308,10)
        for j in range(6):box(b,68,BRUSH,.0,-.191,openingheight+.081*j,opening-.019,.088,.044)
    return g,b

def shed(t,title,caption,w,d,h,shade=MARINE,bg='#153947',opening=5.49,through=False,outer=55,
         roof=None,panels=True,base=60):
    rise=min(3.439,w*.14)
    n=max(2,round(d/5.418))
    pitch=d/n
    outline(t,.0,d*.5,w,d,h+rise+.411)
    if base is not None:yards.jointed(t,.0,.5*d,w,d,base,COBBLE,.0,3.938)
    footprint(t,.0,d*.5,w,d,2,1,1)
    for i in range(n):
        u=t.sub(.0,(i+.5)*pitch)
        place(u,roofbay(w,pitch,h,rise,roof or shade,panels,outer),11)
    for j in range(n+1):place(t.sub(.0,j*pitch),web(w,h,rise,shade),11)
    for a in (-1,1):footprint(t,.5*a*w,.5*d,.871,d,0,1,1)
    for j in range(2):
        aperture=opening if not j or through else .0
        u=t.sub(.0,d*j,.0,j*pi)
        place(u,endframe(w,h,rise,shade,aperture,outer),11)
        footprint(u,.0,.0,w,.683,0,1,1)
        if aperture:footprint(u,.0,.0,aperture-.343,2.338,2,1,1)
    if title:named(t.sub(.0,-.463,h+.473),title,min(w*.671,9.417),1.278,bg,second=caption,style='plain',frame=shade,kind=11)
    t.scene.stats['industrial_bays']+=n

@lru_cache(maxsize=12)
def servicepanel(key):
    g,d=Mesh(),Mesh()
    c=(SLATE,THERMAL,BEIGE,RESCUE)[key%4]
    cap(g,68,GRANITE,.0,.0,.0,1.271,.756,.199)
    cap(g,69,c,.0,.0,.196,1.184,.712,1.872)
    for i in (-1,1):
        x=.286*i
        cap(d,69,tint(c,1.14),x,-.355,.247,.548,.043,1.761)
        box(d,68,RIVET,x,-.398,1.621,.482,.047,.45)
        box(d,69,BOTTLEBLUE,x,-.429,1.649,.421,.019,.314)
        for j in range(3):
            box(d,59,GLINT,x-.108,-.448,1.738-.063*j,.151,.009,.019)
            box(d,59,(YELLOW,CREAM,GREEN)[j],x+.097,-.448,1.731-j*.071,.139-.025*j,.009,.036)
            xx=x-.132+.137*j
            tube(d,68,RIVET,(xx,-.386,1.249),(xx,-.468,1.249),.046,8)
            tube(d,69,(GREEN,RESCUE,CIDER)[j],(xx,-.458,1.249),(xx,-.501,1.249),.034,8)
        for j in range(7):box(d,68,FELT,x,-.391,.386+.052*j,.378,.026,.029)
        box(d,68,IRON,x-.193*i,-.42,1.013,.043,.089,.162)
    return g,d

def cabinets(t,count,key=0):
    for i in range(count):place(t.sub(1.256*(i-(count-1)*.5),.0),servicepanel((i//3+key)%4),3)
    footprint(t,.0,.0,count*1.262,.998,0)

@lru_cache(maxsize=8)
def valance(width,depth,tone):
    g,b=Mesh(),Mesh()
    e,f=width*.5,depth*.5
    for a in (-1,1):
        for i in (-1,1):
            x,y=a*e,i*f
            cap(g,68,ALLOY,x,y,-.123,.108,.108,2.957)
            b.beam(68,BRUSH,(x,y,2.21),(x-a*.684,y,2.911),.073,.057)
        box(g,34,tone,.0,a*f,2.866,width+.33,.111,.319)
        box(g,34,tone,a*e,.0,2.866,.106,depth+.169,.331)
        for j in (-1,1):
            x=.5*e*j
            g.beam(34,tint(tone,1.041+.089*j),(x,a*(f+.14),3.012),(x,.0,3.811),e+.266,.117,(1.,0.,0.))
        for i in (-1,1):
            g.face(34,tone,[(a*e,-f,2.98),(a*e,f,2.98),(a*e,.0,3.779)],normal=(a*i,.0,.0))
        tube(b,68,BRUSH,(a*e,.0,3.734),(a*e,.0,2.87),.053,7)
        box(b,68,ALLOY,.0,a*f*.52,2.896,width,.111,.151)
        box(b,67,LAMP,.0,a*f*.52,2.788,1.914,.171,.049)
    return g,b
