"""Dairy cattle and a small flock at the agricultural cooperative.
Metres, local +X towards the muzzle. Build from anatomical sections,
with uneven piebald markings and separate joints, cloven feet and ears.
"""
from workshed import *
import marine
from animalpose import mount,move_to_joint,recolour

CHALK=(.702,.661,.534)
HIDE=(.046,.031,.021)
UMBER=(.139,.054,.02)
HOOF=(.054,.049,.043)
PINK=(.616,.302,.217)
WATTLE=(.527,.037,.013)
FUR=(HIDE,(.367,.109,.022),(.056,.041,.026),(.246,.111,.047))
MATERIAL=77

def loft(g,sections,coat,count=12,m=MATERIAL):
    """Sections are X, Y, height, half-breadth and vertical radius."""
    start=g.start(m)
    q=None
    # The seam runs along the underside. Keep U longitudinal as the neck
    # and face bend downwards, V runs around each cross section.
    radius=np.max(np.asarray(sections)[:,3:5],axis=0)
    step=sum(radius)*pi/count
    for idx,(x,y,z,w,h) in enumerate(sections):
        p=[(x,y+w*cos(a),z+h*sin(a)) for a in np.arange(count)*(2.*pi/count)-pi*.5]
        if q is None:
            g.face(m,coat(x,y,z) if callable(coat) else coat,p[::-1],normal=(-1.,0.,0.))
        else:
            for k in range(count):
                f=[q[k-1],q[k],p[k],p[k-1]]
                c=coat(*np.mean(f,0)) if callable(coat) else coat
                u0=q[0][0]
                g.face(m,c,f,[(u0,(k-1)*step),(u0,k*step),(x,k*step),(x,(k-1)*step)])
        q=p
    g.face(m,coat(x,y,z) if callable(coat) else coat,p,normal=(1.,0.,0.))
    g.curve(m,start,.358)
    if callable(coat):recolour(g,m,start,coat)

def oval(g,c,x,y,z,l,w,h,n=9,m=MATERIAL,tilt=.0):
    profile=[(-.997,.078),(-.876,.482),(-.49,.868),(.0,1.),(.49,.868),(.876,.482),(.997,.078)]
    loft(g,[(x+i*l,y,z+i*tilt,w*r,h*r)for i,r in profile],c,n,m)

def limb(g,positions,hair):
    # A rounded transition at the knee and hock, taper into the pastern.
    for j,((x,y,z,r),(u,v,w,r2)) in enumerate(zip(positions,positions[1:])):
        tube(g,MATERIAL,hair if not callable(hair) else hair(x,y,z),(x,y,z),(u,v,w),r,9,r2)
        if j in (0,2):
            c=hair if not callable(hair) else hair(u,v,w)
            oval(g,c,u,v,w,r2*1.03,r2*1.04,r2*1.073,7)

@lru_cache(maxsize=8)
def cow(k):
    g,d=Mesh(),Mesh()
    base=FUR[k%4]
    mark=k%3
    def coat(x,y,z):
        n=sin(x*8.761-y*6.13+k)+.69*sin(y*4.67+z*9.31-k)+.23*sin(17.*z+x*16.43)
        n+=.119*cos(x*37.-y*53.+z*19.)+.054*sin(y*97.-x*86.+12.*z)
        bright=.0 if mark==1 else min(1.,max(.0,.5+(max(n-.546+.38*mark,(.328-z)*6.)*8.4)))
        light=(.821+.077*n)*(.742+.235*min(1.,z*.877))
        dark=(.84+.153*n)*(.631+.318*min(1.,z))
        return tuple(bright*light*chalk+(1.-bright)*dark*fur for chalk,fur in zip(CHALK,base))
    body=[(-1.121,1.117,.096,.198),(-1.029,1.072,.268,.352),
        (-.892,1.018,.338,.469),(-.698,1.021,.352,.461),(-.51,.993,.38,.46),(-.316,.971,.417,.456),
        (-.118,.946,.435,.493),(.142,.947,.402,.506),(.347,.916,.364,.519),(.586,.949,.331,.509),
        (.773,1.061,.281,.366),(.876,1.124,.19,.23)]
    # Subdivide for the undulating edges of the colour patches.
    body=np.array(body)
    from scipy.interpolate import PchipInterpolator
    def hide(section,n,circ,target,paint):
        shape=PchipInterpolator(np.arange(len(section)),section)
        sample=shape(np.linspace(0.,len(section)-1,n))
        loft(target,[(x,.0,z,w,h)for x,z,w,h in sample],paint,circ)
    hide(body,89,62,g,coat)
    for a in (-1,1):
        # Shoulder, hip, upper forelimb and hock are different shapes.
        x0=.53+.136*sin(k*2.75+a*1.58)
        x1=-.815+.109*sin(k*2.11+a*1.65)
        y=.233*a
        oval(g,coat,.492,y,.995,.268,.131,.386,10,tilt=.028)
        oval(g,coat,-.842,y,1.006,.281,.157,.417,10,tilt=.063)
        limb(g,[(.571,y,.939,.164),(.537,y,.643,.109),(x0-.018,y,.395,.069),
              (x0-.024,y,.213,.047),(x0,y,.129,.068),(x0+.028,y,.082,.061)],coat)
        limb(g,[(-.824,y,.942,.197),(-.673,y,.697,.129),(x1-.092,y,.417,.078),
              (x1-.059,y,.274,.051),(x1,y,.149,.061),(x1+.017,y,.091,.062)],coat)
        for x in (x0,x1):
            for dy in (-.031,.031):
                oval(d,HOOF,x+.071,y+dy,.066,.097,.036,.067,7,69,-.017)
    grazing=k in (0,3,4)
    c=.0 if grazing else .51+.13*sin(k)
    z=.467 if grazing else 1.246+.107*cos(k)
    joint=(.961,.0,.776+.691*c)
    # The broad neck joint stays tucked behind the ears through the
    # full head cycle. Keep the feet, udder and tail on the body page.
    hide([(.455,1.118,.315,.34),(.712,1.049+.116*c,.284,.41),
          (.888,.909+.409*c,.239,.34),(.975,joint[2],.196,.27),
          (1.053,.67*joint[2]+.33*z,.126,.168)],23,28,g,coat)
    head=Mesh()
    hide([(.862,.879+.498*c,.106,.159),(.964,joint[2],.19,.249),
          (1.111,z+.088,.169,.243),(1.211,z+.061,.137,.187)],19,29,head,coat)
    end=.137 if grazing else z-.247
    face=[(1.061,z+.046,.113,.182),(1.178,z+.018,.182,.246),
          (1.277,z,.19,.219),(1.369,z-.048,.147,.199),
          (1.462,end+.092,.132,.164),(1.56,end+.011,.114,.107),
          (1.643,end,.071,.08)]
    def blaze(x,y,h):
        w=.039+.024*sin(15.*x+2.16*k)+.016*cos(16.*h)+.007*sin(46.*h+2.*y)
        return tint(CHALK,.837+.051*cos(x*17.)) if abs(y)<w and mark!=1 else tint(base,.891+.115*sin(x*21.+h*11.))
    hide(face,32,31,head,blaze)
    # Lip and lower jaw with a dark, interrupted mouth line.
    oval(head,tint(base,.683),1.443,.0,end+.023,.146,.113,.109,13,MATERIAL,-.062)
    oval(head,HOOF,1.546,.0,end-.039,.091,.123,.031,11,69,-.024)
    oval(head,PINK if mark!=1 else HOOF,1.579,.0,end+.014,.104,.139,.091,12,69,-.021)
    for a in (-1,1):
        oval(head,HIDE,1.651,.078*a,end+.043,.031,.027,.015,7,69)
        oval(head,tint(base,.681),1.302,.158*a,z+.061,.063,.047,.045,11,69,-.008)
        oval(head,BLACK,1.324,.187*a,z+.052,.026,.020,.017,11,38)
        oval(head,CHALK,1.335,.204*a,z+.059,.004,.004,.004,6,69)
        tube(head,MATERIAL,base,(1.17,.102*a,z+.138),(1.057,.312*a,z+.168),.043,8,.078)
        tube(head,MATERIAL,base,(1.057,.312*a,z+.168),(1.041,.398*a,z+.172),.079,8,.012)
        oval(head,PINK,1.107,.307*a,z+.176,.056,.061,.022,7)
        if a==1 or not k%2:
            box(head,69,CIDER,1.067,.319*a,z+.101,.026,.082,.118)
            for i in range(4):box(head,69,HOOF,1.082,(.294+.016*i)*a,z+.091,.005,.006,.029+.01*cos(i*1.49))
        if k%3==2:
            tube(head,69,CHALK,(1.193,.099*a,z+.15),(1.202,.236*a,z+.286),.043,8,.025)
            tube(head,69,CHALK,(1.202,.236*a,z+.286),(1.248,.273*a,z+.346),.025,8,.004)
        for x in (-.713,-.532):tube(d,MATERIAL,PINK,(x,.077*a,.487),(x,.081*a,.355),.026,7,.018)
    oval(g,PINK,-.61,.0,.535,.241,.184,.142,9)
    sway=.224*cos(k*.96)
    tail=[(-1.064,.0,1.319),(-1.128,.034,1.051),(-1.136,sway*.7,.68),(-1.176,sway,.52),(-1.163,sway+.081,.292)]
    for j,(a,b)in enumerate(zip(tail,tail[1:])):
        tube(d,MATERIAL,base if j<3 else HOOF,a,b,.032 if j<3 else .056,7,.023)
    return (move_to_joint(g,joint),move_to_joint(d,joint),move_to_joint(head,joint),joint)

def cattle(t,k):
    mount(t,*cow(k%6),22+k%6,6.313+1.32*(k%4)+.43*cos(k*2.),5,139.*k)
    footprint(t,.24,.0,2.547,.883,0)
    t.scene.stats['dairy_cows']+=1

@lru_cache(maxsize=6)
def chicken(k):
    g=Mesh()
    feathers=(CHALK,UMBER,(.427,.195,.051),(.046,.076,.067))[k%4]
    low=k%2==0
    oval(g,feathers,.0,.0,.264,.214,.112,.141,9,tilt=-.019)
    for a in (-1,1):
        oval(g,tint(feathers,.83),-.031,.072*a,.268,.138,.058,.104,8,tilt=-.011)
        tube(g,69,CIDER,(-.03,a*.064,.178),(-.066,a*.053,.102),.016,6,.011)
        tube(g,69,CIDER,(-.066,a*.053,.102),(-.018,a*.054,.013),.011,6,.009)
        for i in range(3):tube(g,69,OCHRE,(-.024,a*.053,.016),(.046,a*.053+(i-1)*.039,.006),.009,5,.004)
        for j in range(3):
            y=a*(.011+.016*j)
            tube(g,MATERIAL,feathers if k!=3 else HIDE,(-.116,y,.296),(-.329,y,.477-j*.046),.053,6,.009)
    joint=(.128,.0,.262)
    body=g
    g=Mesh()
    pos=(.306,.0,.112) if low else (.214,.0,.486)
    x,y,z=pos
    tube(g,MATERIAL,feathers,(.128,.0,.262),pos,.093,9,.053)
    oval(g,feathers,*pos,.074,.058,.063,10)
    tube(g,69,CIDER,(x+.046,y,z-.001),(x+.116,y,z-.025),.027,6,.003)
    for a in (-1,1):
        oval(g,BLACK,x+.033,.047*a,z+.029,.009,.009,.009,6,69)
        oval(g,WATTLE,x+.049,.011*a,z-.052,.018,.012,.031,6,69)
    for i in range(3):oval(g,WATTLE,x-.041+.033*i,.0,z+.058,.026,.016,.039,7,69)
    return move_to_joint(body,joint),None,move_to_joint(g,joint),joint

@lru_cache(maxsize=3)
def hay(k):
    g,b=Mesh(),Mesh()
    c=(.562,.376,.14)
    tube(g,4,c,(.0,-.628,.69),(.0,.628,.69),.698,19)
    for a in (-1,1):
        for j in range(7):marine.ring(b,.0,.644*a,.69,.074+j*.093,.023,tint(c,.681+.146*sin(j+k)))
    for j in range(18):
        a=j*.349066
        tube(b,4,tint(c,.72+.144*sin(j+k)),(.697*cos(a),-.653,.69+.697*sin(a)),(.691*cos(a),.651,.69+.693*sin(a)),.025,6)
    for y in (-.39,.391):marine.ring(b,.0,y,.691,.704,.021,CHALK)
    return g,b

def splitrail(t,length,h=1.146):
    g,b=Mesh(),Mesh()
    n=max(1,round(length/2.737))
    for i in range(n+1):
        x=length*i/n
        z=h+.043*cos(i*3.731)
        box(g,4,OAK,x,.0,z*.5,.14,.16,z+.224)
        box(b,68,RAIL,x,.0,z+.111,.164,.181,.031)
        for m in (1,.681,.389):
            tube(b,68,BRUSH,(x,-.172,h*m),(x,-.136,h*m),.024,6)
    for i in (1,.681,.389):box(g,6,BEIGE,length*.5,-.111,h*i,length,.081,.119)
    place(t,(g,b),11)
    footprint(t,length*.5,.0,length,.526,0,0,1)

def dairy(t):
    # Open barn with central feed aisle. Each animal has a separate
    # bay, partition, water bowl and sloping trough.
    g,b,d=Mesh(),Mesh(),Mesh()
    yards.jointed(t,.0,7.646,24.331,15.634,60,COBBLE,.0,3.12)
    for side in (-1,1):
        for j in range(5):
            x=side*(2.433+j*2.334)
            cap(g,1,REDWOOD,x,15.12,.0,2.331,.312,1.72)
            for y in (.29,14.858):
                cap(g,6,OAK,x,y,.0,.178,.188,4.387)
                b.beam(4,BEIGE,(x,y,3.336),(x,y+(.959 if y<1 else -.959),4.267),.137,.158,(1,0,0))
                box(b,0,COBBLE,x,y,.236,.312,.318,.517)
            if j%2==0:
                u=t.sub(x,7.453,.0,-pi*.5+.052*cos(j+side))
                cattle(u,(j//2+(3 if side>0 else 0))%6)
            else:
                place(t.sub(x,6.356,.0,.134*j),hay(j%3))
                footprint(t,x,6.356,1.463,1.463,0)
            for shift in (-1,1):
                u=x+shift*1.104
                for v in (4.167,9.123):tube(g,68,BRUSH,(u,v,.0),(u,v,1.386),.057,8)
                tube(b,68,BRUSH,(u,4.167,1.369),(u,9.122,1.369),.047,7)
                tube(b,68,BRUSH,(u,4.167,.699),(u,9.122,.699),.041,7)
                box(b,6,OAK,x,4.416+.23*shift,.318,2.141,.071,.394)
            box(g,0,GRANITE,x,4.435,.183,2.167,.568,.229)
            for k in range(28):
                u=x+.917*cos(k*11.371)
                d.beam(4,(.587,.421,.15),(u,4.41+.14*sin(k*2.612),.29),(u+.12,4.369,.427+.065*sin(k)),.059,.093)
            for z in (.647,1.041,1.711):
                tube(g,4,OAK,(x-1.146,.316,z),(x+1.146,.316,z),.074,7)
        for h in (.772,1.261,1.983):tube(g,4,OAK,(11.761*side,.29,h),(11.761*side,14.858,h),.086,7)
        footprint(t,side*7.076,6.572,11.116,5.682,0,1,1)
        footprint(t,side*7.076,.174,11.191,.76,0,1,1)
    for i in range(6):
        x=(i-2.5)*4.866
        box(g,4,OAK,x,7.683,4.377,.226,15.391,.222)
        for y in (.0,15.476):
            g.beam(55,(.269,.073,.038),(x,y,4.497),(x,7.736,6.729),4.899,.163,(1.,.0,.0))
            b.beam(6,OAK,(x,y,4.459),(x,7.736,6.427),.229,.231,(1.,.0,.0))
        box(b,68,IRON,x,7.7,5.39,.154,.131,2.069)
        for y in (2.417,12.843):
            box(b,68,RIVET,x,y,4.139,1.473,.297,.137)
            box(b,67,LAMP,x,y,4.053,1.333,.211,.079)
    tube(g,55,OXIDE,(-14.66,7.747,6.738),(14.66,7.747,6.738),.169,9)
    # The roof ends and hayloft rail are held by raking braces.
    for a in (-1,1):
        for y in (.339,14.712):
            cap(g,6,TEAK,a*14.363,y,.0,.22,.216,4.416)
            b.beam(6,OAK,(a*14.363,y,2.942),(a*12.979,y,4.412),.172,.173)
    place(t,(g,b,d),11)
    named(t.sub(.0,-.268,4.861),'榕河牧场   /   牛舍',6.027,.964,'#784223',style='plain',material=6,kind=11)
    footprint(t,.0,7.676,29.32,15.49,None,1,1)
    spot(t,-3.731,3.287,80.,16,.033,DAILY)
    walk(t,4.116,11.422,10.586,11.422,.029,17,DAILY)
    sound(t,'Bovine',3.424,7.613,1.331,51.,.477,6.,(5,23),(5.,27.))

def pen(t):
    splitrail(t,18.139)
    splitrail(t.sub(.0,.0,.0,.5*pi),16.26)
    splitrail(t.sub(18.139,.0,.0,.5*pi),16.26)
    splitrail(t.sub(.0,16.26),18.139)
    footprint(t,9.,8.,18.309,16.441,0,0,1)
    for j in range(18):
        x=2.267+13.813*(.5+.5*cos(j*4.197));y=2.496+6.198*(.5+.5*sin(j*2.736))
        bird=t.sub(x,y,.015,j*2.361)
        mount(bird,*chicken(j%4),28+j%4,19.731+5.213*sin(j*3.53),6,j*137.41)
    p=t.scene
    p.stats['hens']+=18
    g,b=Mesh(),Mesh()
    for x in (4.241,12.647):
        for i in (-1,1):
            for a in (-1,1):cap(g,6,OAK,x+2.592*a,12.136+1.396*i,.0,.119,.116,1.341)
            b.beam(55,MOSS,(x,12.136+i*2.063,2.339),(x,12.136,3.414),6.154,.141,(1,0,0))
        box(g,4,BEIGE,x,12.147,1.643,5.574,3.404,1.629)
        box(g,6,HIDE,x,10.394,1.268,1.049,.162,.801)
        g.beam(6,OAK,(x,10.52,.841),(x,8.476,.0),.991,.085,(1.,.0,.0))
        for j in range(9):box(b,4,BEIGE,x,8.616+j*.207,.099+j*.086,.967,.062,.046)
        for j in range(11):
            box(b,6,TEAK,x+(j-5)*.481,10.42,1.659,.037,.049,1.561)
        for i in (-1,1):
            tube(g,69,CIDER,(x+1.946*i,6.668,.052),(x+1.946*i,6.668,.611),.321,10,.162)
            tube(g,9,RAIL,(x+1.946*i,6.668,.045),(x+1.946*i,6.668,.186),.518,12)
    place(t,(g,b),11)
    sound(t,'Barnyard',8.429,6.161,.697,46.,.386,4.,(4,21))
