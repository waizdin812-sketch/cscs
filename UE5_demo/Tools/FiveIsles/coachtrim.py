"""Stamped details for each make in the touring fleet.

Forward X in metres. The lens, visible reflector and electrical circuit
are separate layers. Plate mounting points stay common to all models.
The public city templates keep their own lamps, grille and door stamp.
"""
from math import cos,sin,pi
import numpy as np
from fleet import (tube,polygon,paint,stamped,black,seam,red,rubber,ivory,
                   silver,cab,rib,white,amber)

CAST=(.163,.197,.219)
DULL=(.25,.302,.314)
CHROME=(.502,.541,.572)
BRIGHT=(.683,.785,.814)
POLAR=(.527,.674,.72)
CLEAR=(.781,.848,.882)
BRASS=(.671,.371,.157)
VIOLET=(.079,.131,.207)
SCARLET=(.487,.024,.023)
GOLD=(.794,.326,.067)

# lens centre as a fraction of shoulder height and half width, height,
# taper to the wing and frame shade, intake width, lamp count.
FACES={
    'Saloon':(.719,.386,.128,.048,CHROME,.927,2),
    'Estate':(.731,.382,.161,.029,CAST,.873,2),
    'Panel':(.702,.337,.211,.016,CAST,.961,1),
    'Taxi':(.715,.351,.199,.005,BRIGHT,.871,2),
    'Hatch':(.701,.377,.163,.065,DULL,.776,1),
    'Pickup':(.753,.406,.215,.009,CHROME,.965,2),
    'Chiller':(.683,.387,.183,.041,CAST,1.02,2),
    'Shuttle':(.713,.357,.172,.036,CHROME,.974,2),
}
def rim(g,c,points,r=.009,k=6):
    for a,b in zip(points,points[1:]):tube(g,9,c,a,b,r,k)

def sweep(g,c,x,side,w,h,dz,run,low,depth,m=9):
    """The corners of a bumper sweep back under the wheel openings."""
    sections=[]
    n=6 if not low else 3
    for i in range(-n,n+1):
        t=i/n
        drop=max(.0,abs(t)-.625)/.375
        dist=drop*drop*run+.008*t*t
        scale=1.-.142*drop
        y=t*w
        profile=[(-depth,-.354),(-.017,-.493),(.0,-.297),(.0,.29),(-.017,.484),(-depth,.397)]
        if low:profile=[profile[j] for j in (0,1,4,5)]
        sections.append([(x+side*(p-dist),y,h+q*scale*dz) for p,q in profile])
    start=g.start(m)
    for a,b in zip(sections,sections[1:]):
        for j in range(len(a)):
            p,q=a[j-1:j+1] if j else (a[-1],a[0])
            normal=(q[2]-p[2],0.,p[0]-q[0])
            polygon(g,m,c,[p,b[j-1],b[j],q],np.array(normal)*side)
    g.curve(m,start,.687)
    polygon(g,m,c,sections[0],(0.,-1.,0.))
    polygon(g,m,c,sections[-1],(0.,1.,0.))

def bumper(g,s,x,direction,base,low):
    w=s.track
    working=s.shape in ('Pickup','Panel','Chiller')
    lip=s.shape in ('Saloon','Hatch')
    front=direction==1
    bottom=base-.043
    high=.189 if working else .141
    body=paint if not working else CAST if s.shape!='Pickup' else CHROME
    sweep(g,body,x+.038*direction,direction,w*.96,bottom+.064,high,.141,low,.223)
    if low:return
    sweep(g,rubber,x+.043*direction,direction,w*.943,bottom+.007,.058,.126,False,.174)
    if working:
        if front:
            for sign in (-1,1):
                y=.464*sign
                g.box(9,seam,(x+.024,y,.268),(.048,.122,.118))
                for z in (.242,.288):
                    tube(g,9,BRASS,(x+.041,y-.029,z),(x+.041,y+.029,z),.012,7)
        else:
            g.box(9,rubber,(x-.013,.0,bottom+.141),(.061,1.05,.047))
            for y in np.linspace(-.461,.461,12):
                g.box(9,DULL,(x-.014,y,bottom+.166),(.053,.033,.009))
    if lip:
        sweep(g,DULL if s.shape=='Saloon' else CAST,x+.049*direction,direction,.882*w,
              bottom+.111,.024,.092,False,.063)
    if front:
        # Blanked cooling recesses either side of the lower air scoop.
        for d in (-1.,1.):
            y=w*d*.722
            z=base+.146
            g.box(9,rubber,(x+.004,y,z),(.048,.251,.121))
            if s.shape in ('Hatch','Shuttle','Pickup','Taxi'):
                tube(g,9,DULL,(x+.013,y,z),(x+.04,y,z),.055,13)
                tube(g,9,ivory,(x+.038,y,z),(x+.045,y,z),.037,13)
            else:
                for i in (-1,1):g.box(9,CAST,(x+.031,y,z+.021*i),(.019,.218,.009))
    else:
        for d in (-1.,1.):
            g.box(9,seam,(x,.693*w*d,.322),(.056,.219,.068))
            g.box(9,red,(x-.031,.693*w*d,.323),(.014,.186,.042))

def mirror(g,s,x,d):
    z=s.shoulder
    v=d*(s.track+.137)
    wide=s.shape in ('Pickup','Chiller','Panel')
    y=.127 if wide else .113
    h=.148 if wide else .117
    ax=x-.082
    tube(g,9,rubber,(ax-.037,d*s.track,z-.009),(ax,d*(s.track+.127),z+.109),.022,8)

    def shell(c,span,stations):
        # Use the same crown profile as the body, centred on each stalk.
        start=g.start(9)
        stamped(g,9,c,[(ax+a,span*r,z+.069+.5*h*(1.-r),z+.069+.5*h*(1.+r)) for a,r in stations])
        verts=g.parts[9][0]
        for i in range(start,len(verts)):
            xx,zz,yy,*rest=verts[i]
            verts[i]=(xx,zz,yy+v,*rest)
    shell(paint,y,[(-.065,.945),(-.033,1.),(.024,.992),(.066,.829),(.082,.543)])
    shell(seam,y*.987,[(-.071,.907),(-.063,.971)])
    shell(POLAR,y*.918,[(-.076,.802),(-.071,.874)])
    tube(g,9,BRIGHT,(ax+.06,v-y*.756,z+.137),(ax+.06,v+y*.756,z+.137),.007,5)

def headlight(g,s,parts,d,low):
    ratio,w,h,tip,frame,_,n=FACES[s.shape]
    z=s.shoulder*ratio
    y=s.track*.651
    u=s.nose
    def lens(x,merit,rise):
        # Positive merit is outboard. The lens bends towards the wing.
        return (u+x-.086*max(0.,merit-.4)**2,d*(y+.5*merit*w),z+tip*merit*.5+rise*h*.5)
    ring=[(-1.,-.539),(-.826,-1.),(.662,-.779),(.979,.061),(.996,.91),(.844,1.),(-.808,.917),(-1.,.448)]
    if s.shape in ('Pickup','Panel','Taxi'):
        ring=[(-1.,-.731),(-.86,-1.),(.86,-1.),(1.,-.731),(1.,.731),(.808,1.),(-.82,1.),(-1.,.765)]
    start=g.start(9)
    for j in range(len(ring)):
        a,b=ring[j-1];m,q=ring[j]
        normal=(.3,(q-b)*d,a-m)
        def point(x,r,t,k):return lens(x,r*k,t*k)
        polygon(g,9,frame,[point(-.072,a,b,1.14),point(-.072,m,q,1.14),
                        point(.022,m,q,1.021),point(.022,a,b,1.021)],normal)
    g.curve(9,start,.53)
    for col,depth,size in ((frame,.017,1.015),(CAST if low else seam,.026,.853)):
        polygon(g,9,col,[lens(depth,x*size,b*size) for x,b in ring],(1,d*.042,.0))
    if low:
        # At bridge distances a decimated headlamp needs a broad luminous
        # area. Keep the indicator on its own switch at the outer corner.
        for slot,colour,left,right in ((4,white,-.79,.47),(5 if d<0 else 6,amber,.54,.844)):
            polygon(parts[slot],12,colour,[lens(.049,a,b) for a,b in
                    ((left,-.625),(right,-.496),(right,.647),(left,.647))],(1,d*.042,.0))
        return
    r=.312*h if n==2 else .349*h
    for j in range(n):
        a0=(-.451+.612*j if n>1 else -.187)
        x,yy,zz=lens(.023,a0,.0)
        for t,radius,col in ((.012,r*1.18,CHROME),(.016,r,VIOLET),(.02,r*.63,BRIGHT),(.022,r*.406,POLAR)):
            tube(g,9,col,(x,yy,zz),(x+t,yy,zz),radius,13)
        tube(parts[4],12,white,(x+.023,yy,zz),(x+.026,yy,zz),r*.837,12)
    # Separate day reflector, switched low beam and amber repeater.
    for start,end in ((-.866,.1),(.1,.734)):
        p=lens(.044,start,.732);q=lens(.044,end,.732)
        tube(g,9,CLEAR,p,q,.009,6)
        tube(parts[4],12,white,np.add(p,[.006,0,0]),np.add(q,[.006,0,0]),.012,6)
    p=lens(.039,.643,-.347);q=lens(.039,.764,.479)
    tube(g,9,GOLD,p,q,.014,7)
    tube(parts[5 if d<0 else 6],12,amber,np.add(p,[.009,0,0]),np.add(q,[.009,0,0]),.014,6)

def rear(g,s,parts,d,low):
    x=-s.tail
    parcel=s.shape in ('Panel','Chiller','Shuttle','Estate')
    step=s.shape=='Pickup'
    split=s.shape in ('Saloon','Hatch')
    y=s.track*d*(.722 if parcel else .683)
    h=s.shoulder*(.706 if parcel else .761)
    w=.224 if parcel else .254 if step else .338
    tall=.286 if parcel else .221 if step else .153
    g.box(9,rubber,(x+.006,y,h),(.059,w+.047,tall+.031))
    g.box(9,SCARLET,(x-.023,y,h),(.027,w,tall))
    # A dim position strip at night stays visible when the brakes release.
    # The stop, reverse and turn lamps all have independent circuits.
    def pane(slot,tint,side,rise,width,height):
        polygon(parts[slot],12,tint,[(x-.056,y+d*w*(side+a*width),h+tall*(rise+b*height))
                for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],(-1.,0.,0.))
    ruby=(.376,.002,.0009)
    pane(4,ruby,.0,-.401,.856,.145 if low else .103)
    # Wrap the outer edge instead of lighting a single horizontal slit.
    # Keep enough separation from the amber turn and white reverse optics.
    pane(4,ruby,.46,-.068,.074,.748)
    if s.shape in ('Panel','Chiller','Shuttle'):
        # The minibus rear glass slopes inwards below a projecting
        # cap. Keep its clearance lamps on that cap. The reefer has a
        # recessed door and a separate surround above the locking bars.
        shuttle=s.shape=='Shuttle'
        top=2.401 if s.shape=='Chiller' else s.top-(.089 if shuttle else .143)
        marker=d*s.track*(.709 if shuttle else .81)
        mount=s.back-.119 if shuttle else x
        g.box(9,rubber,(mount+.023,marker,top),(.104,.109,.063))
        g.box(9,SCARLET,(mount-.032,marker,top),(.019,.086,.045))
        parts[4].box(12,ruby,(mount-.047,marker,top),(.012,.073,.031))
    if low:
        pane(3,red,.0,.237,.91,.36)
        pane(5 if d<0 else 6,amber,.232,-.15,.372,.266)
        pane(7,ivory,-.207,-.15,.355,.263)
        return
    if split:
        # The liftgate lamps taper towards the plate recess.
        q=(x-.022,y-.169*d,h+.025)
        b=(x-.024,d*.249,h+.033)
        tube(g,9,red,q,b,.024,7)
        tube(parts[3],12,red,np.subtract(q,[.022,0,0]),np.subtract(b,[.022,0,0]),.013,7)
    for i in range(3):
        a=h+(.178+.092*i)*tall
        g.box(9,red,(x-.039,y,a),(.013,w*.919,.014))
        parts[3].box(12,red,(x-.047,y,a),(.007,w*.833,.013))
    g.box(9,BRIGHT,(x-.04,y-.204*w*d,h-.172*tall),(.014,w*.394,.05))
    parts[7].box(12,ivory,(x-.05,y-.204*w*d,h-.172*tall),(.006,w*.368,.039))
    g.box(9,GOLD,(x-.041,y+.238*w*d,h-.178*tall),(.014,w*.333,.051))
    parts[5 if d<0 else 6].box(12,amber,(x-.049,y+.238*w*d,h-.178*tall),(.007,w*.34,.043))
    # Slim upper repeater at the edge of a long tailgate.
    if parcel:
        rise=min(s.top,s.shoulder+.61)-.146
        off=(.846 if s.shape not in ('Panel','Chiller') else .739)*d
        if s.shape in ('Estate','Shuttle'):return
        g.box(9,rubber,(x+.009,off,rise),(.085,.063,.347))
        g.box(9,red,(x-.033,off,rise),(.037,.043,.295))
        parts[3].box(12,red,(x-.058,off,rise),(.017,.032,.276))

def shaped_intake(g,x,h,span,depth,taper,c):
    # Hexagonal lip with a rolled top shoulder.
    profile=[(-.5,.285),(-.438,.5),(.438,.5),(.5,.285),(.5*taper,-.412),
             (.418*taper,-.5),(-.418*taper,-.5),(-.5*taper,-.412)]
    def point(index,dx,r):
        a,b=profile[index]
        return (x+dx,r*a*span,h+r*b*depth)
    polygon(g,9,seam,[point(i,.012,.982) for i in range(len(profile))],(1,0,0))
    for i in range(len(profile)):
        for j,k,r,t in ((-.021,.029,1.094,1.),(.029,.016,1.,.884)):
            polygon(g,9,c,[point(i-1,j,r),point(i,j,r),point(i,k,t),point(i-1,k,t)],(1,0,0))

def grille(g,s,low):
    family=s.shape
    x=s.nose
    z=s.shoulder
    yaw,w,h,tip,c,width,n=FACES[family]
    industrial=family in ('Chiller','Panel','Pickup')
    high=yaw*z
    height=h+.084 if industrial else h+.026
    span=width if industrial else width-.145 if family!='Estate' else width-.131
    if family in ('Pickup','Chiller'):
        span-=.177
        high-=.036
    if family in ('Hatch','Shuttle'):
        high+=.033
        height=.102
    lower_w=(.847 if family=='Saloon' else 1.048 if family=='Hatch' else .849)
    lower_h=.211 if not industrial else .243
    shaped_intake(g,x,.439,lower_w,lower_h,.827,CAST)
    shaped_intake(g,x,high,span,height,.806 if family in ('Saloon','Taxi') else .897,c)
    if low:return
    # Alternating ribs, woven insets and cast brass marque. Slats are
    # behind the plate bed even at grazing angles.
    for i in range(-2,3):
        g.box(9,rib,(x+.03,.0,.439+.035*i),(.021,lower_w*(.76+.025*i),.012))
    if family in ('Saloon','Taxi','Pickup'):
        for y in np.linspace(-.389,.389,15 if family=='Saloon' else 9):
            g.box(9,c,(x+.031,y*span,high),(.021,.027 if industrial else .012,
                            height*(.83-.245*abs(y))))
    elif family in ('Chiller','Panel','Estate'):
        for i in (-2,-1,0,1,2):
            g.box(9,DULL if i%2 else CHROME,(x+.033,.0,high+.148*i*height),(.022,.784*span,.019))
    else:
        for i in range(-8,9):
            y=i*span*.044
            for j in (-1,1):
                tube(g,9,DULL,(x+.019,y-j*.027,high-height*.314),
                     (x+.019,y+j*.027,high+height*.314),.005,4)
    # Original island wing insignia. No external marks or decals.
    tube(g,9,DULL,(x+.035,0.,high),(x+.05,0.,high),.057,13)
    tube(g,9,VIOLET,(x+.051,0.,high),(x+.056,0.,high),.046,13)
    for sign in (-1,1):
        rim(g,BRIGHT,[(x+.059,.0,high-.021),(x+.059,.024*sign,high+.015),
                      (x+.056,.079*sign,high+.019)],.008,5)

def lamps(s,g,part,lo):
    grille(g,s,lo)
    for direction,x,z in ((1,s.nose,.446),(-1,-s.tail,.485)):
        g.box(9,rubber,(x+.023*direction,.0,z),(.079,.512,.161))
        g.box(9,CHROME,(x+.061*direction,.0,z),(.014,.473,.138))
        g.box(9,CREAM_PLATE,(x+.069*direction,.0,z),(.004,.448,.119))
        if not lo:
            for sign in (-1.,1.):
                tube(g,9,CAST,(x+.067*direction,sign*.229,z),
                     (x+.073*direction,sign*.229,z),.009,7)
    for side in (-1.,1.):
        headlight(g,s,part,side,lo)
        rear(g,s,part,side,lo)
    if lo:return
    # Brake strip at the foot of the backlight or cab. Do not use
    # glass or the body for emission. Only the brake circuit lights it.
    if s.shape in ('Saloon','Hatch','Taxi','Estate'):
        pos=(s.deck+.009,.0,s.shoulder+.113)
        g.box(9,seam,pos,(.166,.469,.057))
        part[3].box(12,red,np.subtract(pos,[.085,0.,0.]),(.013,.394,.023))
    elif s.shape=='Pickup':
        pos=(s.back-.062,.0,s.top-.072)
        g.box(9,cab,pos,(.067,.371,.071))
        part[3].box(12,red,np.subtract(pos,[.034,0.,.0]),(.017,.317,.045))

CREAM_PLATE=(.781,.742,.586)

def relief(g,door,s,d,left,right,lip,base):
    """Separate rocker trim, door embossing and a folded rain gutter."""
    z=s.shoulder
    w=s.track
    touring=s.shape in ('Estate','Taxi','Saloon')
    tall=s.shape in ('Panel','Pickup','Chiller','Shuttle')
    belt=CHROME if touring else CAST if tall else seam
    x0=s.rear+lip+.034
    x1=s.front-lip-.041
    # The lower shoulder follows the slight crown of each panel. Break
    # the trim at both hinges so it follows the actual moving door.
    for sheet,p,q in ((door,left+.015,right-.017),(g,x0,left-.022),(g,right+.022,x1)):
        if q-p<.041:continue
        mid=(p+q)*.5
        h=base+.156
        sheet.box(9,seam,(mid,d*w*.981,h),(q-p,.038,.069))
        sheet.box(9,belt,(mid,d*w*.999,h+.026),(q-p,.018,.023))
        sheet.box(9,belt,(mid,d*w*.964,z+.021),(q-p,.016,.021))
        if s.shape!='Taxi':
            cuts=[]
            for x in (p,mid,q):
                t=(x-x0)/(x1-x0)
                cuts.append((x,d*(w+.001),z-.276+.068*t))
            rim(sheet,rib if tall else paint,cuts,.015,6)
        if tall and s.shape!='Pickup':
            sheet.box(9,rubber,(mid,d*w,base+.287),(q-p,.036,.106))
            sheet.box(9,rib,(mid,d*(w+.021),base+.271),(q-p,.015,.026))
    # Recessed door pulls and lock sockets.
    pulls=[(door,-.284)]
    if s.doors>2:pulls.append((g,x0+.126))
    for sheet,x in pulls:
        y=d*(w+.001)
        sheet.box(9,cab,(x,y,z-.132),(.246,.027,.061))
        tube(sheet,9,belt,(x-.091,y+.022*d,z-.125),(x+.091,y+.022*d,z-.125),.017,7)
        tube(sheet,9,CAST,(x-.138,y-.005*d,z-.132),(x-.138,y+.023*d,z-.132),.019,8)
    # Off-side fuel filler on the rear wing.
    if d>0:
        x=s.rear-.095
        y=w*.988
        h=z-.101
        tube(g,9,cab,(x,y-.037,h),(x,y+.009,h),.084,15)
        tube(g,9,paint,(x,y,h),(x,y+.014,h),.077,15)
    # A thin amber inset on the front fender.
    xx=s.front-lip+.031
    tube(g,9,CAST,(xx,d*(w-.018),z-.125),(xx,d*(w+.016),z-.125),.046,8)
    tube(g,9,GOLD,(xx,d*(w+.015),z-.125),(xx,d*(w+.022),z-.125),.034,8)
    if s.shape in ('Panel','Chiller','Pickup'):
        for x in (s.front,s.rear):
            for k in range(9):
                t=pi*(k+.5)/9
                ax=x+lip*1.052*cos(t);az=s.tyre+lip*1.052*sin(t)
                tube(g,9,DULL,(ax,w*d,az),(ax,(w+.018)*d,az),.015,6)


# Each manufacturer forms a different bonnet. The wing edge and the
# return on the pressed cover use one curve right down to the lamp bed.
# depth of the leading edge, crown, shoulder width, rib and roll-off
PRESS={
    'Saloon':(.159,.033,.697,.011,2.34),
    'Estate':(.127,.043,.746,.009,2.66),
    'Hatch':(.173,.039,.621,.016,1.91),
    'Panel':(.156,.031,.841,.006,2.45),
    'Taxi':(.123,.044,.72,.010,2.2),
    'Pickup':(.118,.052,.553,.029,3.03),
    'Chiller':(.174,.028,.804,.013,2.03),
    'Shuttle':(.151,.036,.737,.010,2.1),
}

def _roll(s,x):
    loss,_,_,_,exponent=PRESS[s.shape]
    t=max(0.,(x-s.screen)/(s.nose-s.screen))
    arc=max(0.,1.-(s.nose-x)/.449)
    return .014*sin(t*pi)-loss*t**exponent,1.-.119*arc**2.23

def wing(s,x,h,d,base):
    z=s.shoulder
    shift,narrow=_roll(s,x)
    t=(h-base)/(z-base)
    upper=max(0.,(t-.721)/.279)
    return (x,d*s.track*narrow*(.93+.07*sin(t*pi*.823)),h+shift*upper)

def bonnet(g,s,lo):
    base=.241 if s.shape in ('Pickup','Chiller') else .17
    lip=s.tyre+.061
    # Exact rim stations avoid daylight above a wheel at grazing angles.
    if lo:
        rimx=[s.front+n*lip for n in (-1.,-.766,0.,.766,1.)]
        wingx=[s.nose-.163,s.nose]
    else:
        rimx=[s.front-lip*cos(pi*j/18) for j in range(19)]
        gap=s.nose-s.front-lip
        wingx=[s.nose-min(.228,(gap+.163)*.5),s.nose-.163,s.nose-.082,s.nose-.033,s.nose]
    ends=[s.screen-.081,s.screen]
    for x in sorted(rimx+wingx):
        if x-ends[-1]>.004:ends.append(x)
    _,height,crease,step,_=PRESS[s.shape]
    cuts=[0.,crease,.923,1.] if lo else [0.,.32,crease-.044,crease,crease+.082,.919,.971,1.]
    for d in [-1,1]:
        start=g.start(9)
        previous=None
        join=[]
        edge=[]
        for x in ends:
            t=max(0.,(x-s.screen)/(s.nose-s.screen))
            _,y,q=wing(s,x,s.shoulder,d,base)
            def rise(f):
                crown=height*(1.-f**4)
                rib=step*max(0.,1.-abs(f-crease)/.087)*sin(t*pi)
                return crown+rib
            strip=[(x,y*f,q+rise(f)) for f in cuts]
            edge.append(strip[-1])
            if previous:
                for j in range(1,len(strip)):
                    polygon(g,9,paint,[previous[j-1],strip[j-1],strip[j],previous[j]],(.07,0.,1.))
            previous=strip
            if not lo and x>=s.screen:
                join.append((x,y*crease,q+rise(crease)+.001))
        g.curve(9,start,.729)
        if join:rim(g,seam,join,.0035,5)
        # Sweep the rounded end of each wing behind the lamp and meet the
        # bumper cheek. Return the leading seam down over the radiator.
        start=g.start(9)
        for x1,x2 in zip(ends,ends[1:]):
            if x1<s.nose-.1631:continue
            rows=[base,base+.118,s.shoulder-.136,s.shoulder]
            for u,v in zip(rows,rows[1:]):
                polygon(g,9,paint,[wing(s,r,h,d,base) for r,h in [(x1,u),(x2,u),(x2,v),(x1,v)]],(0.,d,0.))
        g.curve(9,start,.485)
        # Close the front panel against the same folded cross-sections
        # as the wings. A separate stamped nose would stick through the
        # paint just behind the lamp, particularly on the short hatch.
        start=g.start(9)
        lower=[]
        for level in (base,base+.118,s.shoulder-.136):
            x,y,h=wing(s,s.nose,level,d,base)
            section=[(x-.013*(1.-t*t),y*t,h) for t in cuts]
            lower.append(section)
        lower.append(previous)
        for bottom,top in zip(lower,lower[1:]):
            for j in range(1,len(cuts)):
                polygon(g,9,paint,[bottom[j-1],bottom[j],top[j],top[j-1]],(1.,0.,0.))
        g.curve(9,start,.743)
        # Blackout below the scuttle if seen from the driver's seat.
        x=ends[0]
        polygon(g,9,seam,[(x,0.,s.shoulder+.029),(x,edge[0][1],s.shoulder),
                           (x,edge[0][1],s.shoulder-.089),(x,0.,s.shoulder-.085)],(-1.,0.,0.))

def pillar(g,s,p,q,sign,side,lo):
    # Rolled perimeter instead of the exposed flat cap of an inclined rod.
    van=s.shape in ('Shuttle','Panel','Chiller')
    half=(.05 if van else .039) if sign>0 else (.063 if van else .058)
    across=np.array([0.,side,0.])
    face=np.array([q[2]-p[2],0.,p[0]-q[0]])*sign
    face/=np.linalg.norm(face)
    a=g.start(9)
    previous=None
    n=7 if lo else 12
    for t,width in ((-.041,1.35),(.151,1.09),(.712,.934),(.966,1.08),(1.022,.92)):
        core=p*(1.-t)+q*t
        strip=[core+face*half*width*cos(i*2.*pi/n)+across*.041*sin(i*2.*pi/n) for i in range(n)]
        if previous is not None:
            for j in range(n):
                polygon(g,9,paint,[previous[j-1],strip[j-1],strip[j],previous[j]],
                        (strip[j-1]+strip[j])*.5-core)
        previous=strip
    g.curve(9,a,.549)
    polygon(g,9,paint,previous,(0.,0.,1.))

def canopy(g,s,w,lo):
    tall=s.shape in ('Panel','Shuttle','Chiller')
    arc=.056 if tall else .077 if s.shape in ('Saloon','Hatch') else .063
    shape=(
        (-.046,.972,.052),(.0,.998,.034),(.109,1.019,.012),(.354,1.022,.002),
        (.523,1.021,.0),(.762,1.014,.008),(.914,1.011,.023),
        (1.,1.,.044),(1.036,.948,.061))
    rows=[]
    for i,(r,k,sag) in enumerate(shape):
        if lo and i in (1,3,5,7):continue
        x=s.back+(s.header-s.back)*r
        top=s.top-sag
        rows.append((x,w*k,min(s.top-.106,top-arc),top))
    stamped(g,9,paint,rows)
    if not lo:
        for d in (-1.,1.):
            rim(g,seam,[(x,d*w1*.941,top-.008) for x,w1,_,top in rows],.007,6)
        if s.shape in ('Saloon','Hatch'):
            # Short swept roof aerial with rubber gasket, below the upper
            # survey limit of this body.
            x=s.back+.016
            g.box(9,rubber,(x,0.,s.top-.032),(.111,.067,.027))
            tube(g,9,seam,(x,0.,s.top-.021),(x-.131,0.,s.top+.019),.009,8)

