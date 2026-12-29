"""Public gallery behind the bronze forecourt. +Y runs along the central hall."""
from exhibits import *

def barrel(s):
    g,b=Mesh(),Mesh()
    arcs=np.linspace(-pi*.5,pi*.5,41)
    def pt(y,a,r=.0):return ((14.389+r)*sin(a),y,13.43+(9.9+r)*cos(a))
    for j in range(13):
        y=-2.+j*3.675
        for i,(a,q) in enumerate(zip(arcs,arcs[1:])):
            normal=(sin(a),0.,cos(a))
            one=pt(y,a);two=pt(y,q)
            if j<12:
                # Seamed copper vault, long glazed laylight at the crown.
                rim=[one,two,pt(y+3.675,q),pt(y+3.675,a)]
                isglass=16<=i<24 and j in range(1,11)
                g.face(70 if isglass else 68,GLASS if isglass else tint(PATINA,.91+.117*sin(i+j*.593)),
                       rim,normal=normal)
                if not isglass:
                    b.face(6,tint(TEAK,.96+.162*cos(i)),np.array(rim)-np.array(normal)*.09,normal=-np.array(normal))
                if j==0:g.beam(68,BRONZE,pt(y,a,.036),pt(42.1,a,.036),.089,.148,(1,0,0))
            if j in (0,12):
                g.beam(68,COPPER,one,two,.48,.46)
            else:b.beam(6,WOOD,pt(y,a,-.291),pt(y,q,-.291),.199,.44)
            if j==0:
                for yp in (.034,41.227):
                    g.face(70,GLASS,[pt(yp,a),pt(yp,q),(.0,yp,13.405)],normal=(0,-1 if yp<3 else 1,0))
                    if i%2==0:b.beam(68,BRONZE,(.0,yp,13.407),pt(yp,a),.085,.14)
    for y in (-.211,41.291):
        box(g,68,COPPER,.0,y,13.208,29.823,.54,.618)
    s.put(g,11);s.put(b,1)

def wing(s,side):
    # Recessed bronze louvers between cast-stone returns. The garden
    # elevation steps down towards the pergola with two sheltered terraces.
    g,b,f=Mesh(),Mesh(),Mesh()
    h=29.18 if side<0 else 22.73
    roof=h-3.753
    for x in (-8.226,8.226):
        cap(g,0,GRANITE,x,20.622,7.29,1.03,41.512,roof-7.29)
    for y in (.324,40.957):
        cap(g,60,OYSTER,.0,y,.0,17.324,.707,roof)
        for j in range(5):
            cap(f,0,SANDSTONE,-8.55+4.31*j,y-.411,6.946,.082,.133,roof-7.)
    for a in (-1,1):
        # Narrow vertical glazed reveals behind projected limestone blades.
        y=.0 if a==-1 else 41.268
        for j in range(7):
            x=(j-3)*2.252
            cap(g,68,SHALE,x,y+.15*a,8.048,1.634,.319,roof-8.619)
            cap(f,68,PATINA,x+.594,y+.357*a,8.174,.059,.165,roof-8.864)
            for z in np.arange(9.617,roof-.56,2.66):
                box(b,68,BRONZE,x,y+.374*a,z,1.61,.185,.121)
            cap(f,0,OYSTER,x-1.042,y+a*.583,7.37,.415,1.313,roof-7.441)
        box(g,0,OYSTER,.0,y+.429*a,7.38,18.29,1.861,1.484)
        box(g,68,COPPER,.0,y+.907*a,6.59,17.953,.967,.146)
        box(g,68,PATINA,.0,y+.419*a,roof+.03,18.693,2.124,.471)
        for x in (-7.921,-2.588,2.588,7.921):
            cap(g,0,SANDSTONE,x,y+.367*a,.0,.804,1.63,6.512)
            cap(g,0,GRANITE,x,y+.367*a,.0,.998,1.88,.794)
            box(f,68,COPPER,x,y+1.195*a,3.56,.099,.07,5.834)
    cap(g,51,GRANITE,.0,20.62,roof-.113,17.351,41.285,.336)
    cap(g,68,PATINA,.0,20.99,roof+.168,14.64,33.987,3.51)
    box(g,68,COPPER,.0,20.99,h-.126,15.719,35.181,.415)
    for j in range(10):
        y=2.651+j*4.02
        x=side*8.573
        cap(g,0,OYSTER,x,y,.0,.667,1.236,roof)
        cap(g,68,SHALE,x,y,8.,.51,3.952,roof-8.)
        for k in range(3):
            cap(g,68,PATINA,x+side*.39,y+(k-1)*1.313,7.745,.84,.132,roof-7.734)
        for z in np.arange(7.514,roof,4.12):
            box(g,0,SANDSTONE,x+side*.336,y,z,1.243,4.019,.629)
            if j%3==1 and z+.992<roof:
                box(b,67,HONEY,x+side*.278,y+.467,z+.718,.045,.79,.72)
    cap(g,0,OYSTER,side*8.423,20.627,roof-.558,1.646,42.083,.87)
    s.put(g,10,True);s.put(f,11);s.put(b,1)
    glazing(s.sub(8.527*side,20.62,.0,pi*.5*side),41.223,6.971,.813,BRONZE,2.174,rows=False)
    footprint(s,.0,.361,17.593,1.741,0)
    footprint(s,.0,40.83,17.593,1.581,0)

def forehall(s):
    # A clear entrance under a bronze canopy and a full-height lobby.
    for a in (-1,1):
        glazing(s.sub(8.889*a,0.),10.478,13.274,.512,BRONZE,1.659,rows=False)
    portal(s,7.35,BRONZE)
    glazing(s.sub(.0,.0,3.034),7.319,10.161,.439,BRONZE,1.411,rows=False)
    glazing(s.sub(.0,41.189,.0,pi),28.3,13.419,.664,BRONZE,1.873,rows=False)
    footprint(s,.0,.0,4.68,5.271,2,1,1)
    g,b,q=Mesh(),Mesh(),Mesh()
    for a in (-1,1):
        x=a*13.913
        for y in (1.413,8.961,15.626,22.471,29.391,38.114):
            tube(g,0,OYSTER,(x,y,.0),(x,y,13.441),.449,12,.323)
            tube(g,0,GRANITE,(x,y,.0),(x,y,.511),.603,12)
            tube(b,68,COPPER,(x,y,.511),(x,y,.648),.475,12)
            g.beam(68,BRONZE,(x,y,10.351),(x-2.882*a,y,18.611),.311,.334)
            footprint(s,x,y,1.353,1.353,0)
        for z in (7.818,10.782):
            box(g,68,BRONZE,x,20.513,z,.491,41.227,.468)
        cap(g,68,PATINA,x,20.646,7.261,.157,41.324,6.414)
        for j in range(10):
            tube(b,68,COPPER,(x,1.691+j*4.,7.451),(x,1.691+j*4.,13.321),.146,8)
        for x in (5.371,12.92):
            tube(g,0,SANDSTONE,(a*x,-3.618,-.13),(a*x,-3.618,5.714),.287,12,.216)
            tube(g,68,BRONZE,(a*x,-3.618,-.12),(a*x,-3.618,.644),.336,12)
            for u in (-1,1):g.beam(68,BRONZE,(a*x,-3.618,3.817),(a*x+u*1.751,-3.618,5.473),.123,.129)
            footprint(s,a*x,-3.61,.962,.96,0,0)
        for x in (8.051,15.287):
            tube(g,68,COPPER,(a*x,-.459,5.471),(a*x,-4.625,5.471),.076,8)
        box(q,67,HONEY,8.13*a,-3.242,5.278,7.464,.113,.081)
    box(g,68,PATINA,.0,-2.417,5.641,31.549,5.363,.556)
    box(g,68,COPPER,.0,-5.133,5.633,31.658,.18,.62)
    box(g,68,OBSIDIAN,.0,-.327,7.39,23.721,.394,2.74)
    named(s.sub(.0,-.611,7.378),'海 岬 城 市 美 术 馆',22.712,2.58,INKSTONE,fg='#f2d49c',
          second='C A P E     M U S E U M     O F     A R T',material=68,style='plain',kind=11)
    # Suspended luminaire of graduated anodised leaves beneath the laylight.
    for j in range(47):
        a=j*2.4
        x=3.271*cos(a)*(1.+sin(j*.327)*.34);y=9.97+3.376*sin(a)
        z=6.381+2.314*sin(j*.384)+.731*cos(a)
        cap(q,68,BRONZE,x,y,z,.018,.018,22.34-z)
        tube(q,68,COPPER,(x,y,z-.476),(x,y,z+.344),.064,6,.391)
        tube(q,67,HONEY,(x,y,z+.343),(x,y,z+.61),.392,6,.038)
    s.put(g,10,True);s.put(b,11);s.put(q,1)
    for k,a in enumerate((-1,1)):
        named(s.sub(22.61*a,-.575,3.781),'当 代 雕 塑' if k else '山 海 之 间',
              3.949,3.47,'#225358' if k else '#983925',second='SCULPTURE' if k else 'LANDSCAPE',material=68,kind=11)
        for j in range(3):
            t=s.sub(a*9.51,22.118+6.571*j)
            plinth(t,k+2*j)
            if j==0:spot(t,-1.715*a,-.721,32. if a>0 else 158.,18+k,.062,(9,19))
        for j in range(2):
            bench(s.sub(a*5.23,24.446+6.478*j,.027,-.5*pi*a),3.441)
        walk(s,a*4.243,5.478,a*4.243,15.624,.028,18+k,(8,21))
        spot(s,a*4.569,-.973,241.+k*45.,9+k,.039,(7,23))
    enquiry=s.sub(-7.653,9.647)
    shopfit.simple_lobby(enquiry,10.371,10.431,PATINA)
    for j in range(3):spot(enquiry,-3.217+1.183*j,6.372,-90.,3+j%2,.042,(8,21))
    named(enquiry.sub(-1.834,5.34,2.446),'导览    /    INFORMATION',4.15,.461,INKSTONE,material=68)
    shopfit.bistro(s.sub(8.944,5.444),8.641,9.414,PATINA)
    trace(s,'gallery_spine',[(.0,-4.711,.012),(.0,38.714,.041)])
    trace(s,'gallery_links',[(-28.25,2.691,.079),(28.25,2.691,.079)])

def building(p):
    t=Local(p,SITE,pi*.5)
    # A separate plaza under the stone portico, flush with the lower level.
    yards.jointed(t,.0,-2.63,63.483,5.682,52,SANDSTONE,.071,2.29)
    floor(t,.0,20.654,62.61,41.622,22,OYSTER,2.129,GRANITE,.094)
    s=t.sub(.0,.0,.095)
    for a in (-1,1):wing(s.sub(22.619*a,.0),a)
    barrel(s);rooms(s);forehall(s)
    p.stats['gallery_walkable_levels']=2
