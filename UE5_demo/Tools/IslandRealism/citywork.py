"""Street furniture, utilities and the road cross section in local metres."""
from functools import lru_cache
from math import pi,cos,sin,atan2
import cv2
import numpy as np
from civic_parts import *
from region import Local,height,sample
from landform import terrace
from school import patch

GOLD=(.84,.496,.092)
BLACK=(.023,.03,.034)
BLUE=(.026,.074,.155)
BOTTLE=(.026,.096,.065)
INDIGO=(.031,.062,.125)
YELLOW=(.858,.55,.074)
ALLOY=(.51,.531,.497)
BRUSH=(.387,.422,.437)
LAMP=(.94,.876,.714)
CURB=(.542,.494,.423)
ASPHALT=(.128,.119,.111)
PORPHYRY=(.318,.212,.172)
MILK=(.814,.791,.667)
UMBER=(.32,.103,.054)
PLUM=(.242,.049,.052)
GREEN=(.044,.184,.132)
AQUA=(.034,.192,.225)
SHELL=(.776,.703,.582)

def footprint(s,x,y,w,d,cost=None,roof=None,clear=None):
    # A clipped polygon rather than the enclosing box on a rotated plot.
    shape=np.array([s.xy(x+a*w*.5,y+b*d*.5) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    for arr,value in ((s.scene.nav,cost),(s.scene.roofs,roof),(s.scene.clear,clear)):
        if value is not None:cv2.fillConvexPoly(arr,np.int32(np.round((shape+1023.5)*16)),int(value),shift=4)

def named(s,title,w,h,bg,fg='#fff2d3',second='',style='frame',material=9,
          frame=IRON,back=False,kind=1):
    g=Mesh()
    box(g,material,frame,0,0,0,w+.076,.102,h+.079)
    s.scene.atlas.label(g,title,(0.,-.055,0.),w,h,bg,fg,style=style,second=second)
    if back:s.scene.atlas.label(g,title,(0.,.055,0.),w,h,bg,fg,(0,1,0),style,second)
    s.put(g,kind=kind)
def kerb(g,x,y,dx,dy,level=0.,w=.18):
    l=np.hypot(dx,dy)
    n=max(1,round(l/1.24))
    for j in range(n):
        a=(j+.005)/n
        b=(j+.995)/n
        tone=tuple(a*(.948+.092*cos(2.66*j+x)) for a in CURB)
        g.beam(0,tone,(x+dx*a,y+dy*a,level+.069),(x+dx*b,y+dy*b,level+.069),w,.143,(dy,-dx,0))
def line(g,x1,y1,x2,y2,w=.118,z=.013,c=MILK):
    a=np.array([x1,y1,z]);b=np.array([x2,y2,z])
    delta=b-a
    d=np.array([-delta[1],delta[0],0.])
    d*=.5*w/np.linalg.norm(d)
    g.face(59,c,[a+d,a-d,b-d,b+d],normal=(0,0,1))

def lamp(s,variant=0,scale=1.,mark=''):
    g,b=Mesh(),Mesh()
    h=(5.91 if variant else 4.46)*scale
    span=1.236 if variant else .75
    paint=IRON if variant else BOTTLE
    tube(g,9,paint,(0,0,0),(0,0,h),.098,9,.063)
    tube(g,0,TILE,(0,0,-.08),(0,0,.161),.246,8)
    for z,r,d in ((.161,.184,.08),(.24,.158,.43),(.68,.177,.067),(.747,.132,.06),(h-.49,.106,.046),(h,.083,.1)):
        tube(b,9,paint,(0,0,z),(0,0,z+d),r,9,r*(.77 if d>.1 else 1.))
    for i in (-1,1):
        if variant and i>0:continue
        tube(g,9,paint,(0,0,h-.368),(0,i*span*.59,h-.014),.052,7)
        tube(g,9,paint,(0,i*span*.59,h-.014),(0,i*span,h-.014),.059,7)
        tube(b,9,paint,(0,0,h-.634),(0,i*span*.83,h-.044),.024,6)
        if variant:
            box(g,9,paint,0,i*span,h-.075,.425,.812,.106)
            box(g,66,LAMP,0,i*span,h-.149,.314,.618,.054)
        else:
            tube(g,9,paint,(0,i*span,h-.163),(0,i*span,h+.02),.278,10,.053)
            tube(g,66,LAMP,(0,i*span,h-.506),(0,i*span,h-.171),.111,8,.195)
            tube(b,9,paint,(0,i*span,h-.548),(0,i*span,h-.505),.134,9)
            for j in (-1,1):
                for a in (-1,1):tube(b,9,paint,(a*.08,i*span+j*.08,h-.51),(a*.14,i*span+j*.14,h-.164),.013,5)
    if mark:
        box(b,9,IRON,.516,0,2.677,1.27,.077,.06)
        box(b,9,IRON,.516,0,3.781,1.27,.077,.06)
        named(s.sub(.65,0,3.227),mark,1.016,.855,'#215247',back=True,style='plain')
    s.put(g,kind=1);s.put(b,kind=3)
    s.scene.stats['streetlights']+=1

def pit(s,k=0,h=6.92):
    g,b=Mesh(),Mesh()
    angle=k*2.73
    cap(g,36,(.113,.085,.051),0,0,.001,1.604,1.604,.029)
    for a in (-1,1):
        cap(g,0,CURB,a*.797,0,.02,.123,1.705,.086)
        cap(g,0,CURB,0,a*.797,.02,1.493,.123,.086)
    if k%3:
        for i in range(6):
            a=i*pi/3
            s.plant([2,3,4][(k+i)%3],.506*cos(a),.518*sin(a),.013,.294+.091*sin(a+k),i*1.752)
    else:
        for i in range(-8,9):
            if abs(i)<3:continue
            box(b,9,IRON,i*.083,0,.046,.043,1.437,.032)
            box(b,9,IRON,0,i*.083,.046,.431,.044,.032)
    s.plant(10+k%3,0,0,-.046,h,angle,10)
    s.put(g,kind=1);s.put(b,kind=3)
    footprint(s,0.,0.,1.,1.,0)

def bollard(s,c=IRON):
    g,b=Mesh(),Mesh()
    tube(g,9,c,(0,0,.01),(0,0,.802),.096,9,.085)
    tube(g,9,c,(0,0,.798),(0,0,.884),.091,9,.025)
    for z,d,r,t in ((0,.083,.139,c),(.14,.04,.113,c),(.691,.052,.099,MILK),(.795,.036,.109,c)):
        tube(b,9,t,(0,0,z),(0,0,z+d),r,10)
    s.put(g,kind=1);s.put(b,kind=3)

def hydrant(s):
    b=Mesh()
    tube(b,9,RED,(0,0,0),(0,0,.827),.173,10,.131)
    for z,r,h,c in ((0,.223,.097,BLACK),(.352,.193,.051,RED),(.731,.167,.056,RED),(.806,.168,.116,RED),(.909,.069,.077,ASH)):
        tube(b,9,c,(0,0,z),(0,0,z+h),r,11,.061 if z==.806 else r)
    for i in (-1,1):
        tube(b,9,RED,(0,0,.526),(i*.253,0,.526),.091,10)
        tube(b,9,ZINC,(i*.21,0,.526),(i*.286,0,.526),.111,10)
        tube(b,9,IRON,(i*.281,0,.526),(i*.312,0,.526),.052,6)
    tube(b,9,RED,(0,0,.549),(0,-.194,.549),.13,11)
    tube(b,9,IRON,(0,-.18,.549),(0,-.235,.549),.151,10)
    tube(b,9,ZINC,(0,-.242,.549),(0,-.27,.549),.046,6)
    s.put(b,kind=3)

def binbox(s,bulk=False,c=GREEN):
    b,g=Mesh(),Mesh()
    w,d,h=(1.876,.995,1.062) if bulk else (.571,.551,.881)
    cap(g,59,c,0,0,.115,w-.038,d-.038,h-.115)
    cap(g,9,BLACK,0,0,h,w+.052,d+.025,.088)
    for a in (-1,1):
        box(b,9,IRON,a*(w*.5-.034),0,h-.157,.049,d+.076,.046)
        for v in (-1,1):
            u=a*(w*.5-.121);y=v*(d*.5-.107)
            tube(b,9,BLACK,(u-.04,y,.082),(u+.04,y,.082),.082,8)
            box(b,9,IRON,a*(w*.5-.039),v*(d*.5-.029),.53,.056,.069,.806)
        box(b,9,c,a*w*.257,0,h+.085,w*.466,d,.068)
    box(b,0,LINEN,0,-d*.5,.629,.228,.015,.122)
    if bulk:
        for x in np.linspace(-.73,.73,7):
            box(b,9,c,x,-d*.497,.504,.071,.074,.714)
        for i in range(3):
            x=w*.5+.274+i*.16
            box(b,4,(.453,.318,.132),x,.126,.164+i*.109,.471,.449,.328+i*.218)
            box(b,59,CREAM,x,.126,.171+i*.218,.083,.45,.338+i*.218)
        footprint(s,0,0,w,d,0)
    s.put(g,kind=1);s.put(b,kind=3)

def grate(s,circular=False):
    b=Mesh()
    if circular:
        tube(b,9,IRON,(0,0,-.028),(0,0,.013),.373,20)
        tube(b,9,BLACK,(0,0,.013),(0,0,.018),.338,20)
        tube(b,9,ASH,(0,0,.018),(0,0,.022),.312,20)
        for sign in (-1,1):
            for j in range(-4,5):
                w=.56*np.sqrt(1.-(j*.202)**2)
                x=j*.042
                b.beam(9,IRON,(x-w*.356,x*sign+w*.356*sign,.027),
                       (x+w*.356,x*sign-w*.356*sign,.027),.019,.011,(1,sign,0))
    else:
        cap(b,9,BLACK,0,0,-.028,.864,.309,.035)
        for j in range(15):box(b,9,ZINC,(j-7)*.06,0,.016,.026,.31,.012)
    s.put(b,kind=3)

def signal(s,label,second):
    g,b=Mesh(),Mesh()
    tube(g,9,IRON,(0,0,0),(0,0,5.854),.104,9,.063)
    tube(g,9,IRON,(0,0,5.635),(4.621,0,5.574),.069,9)
    tube(g,9,IRON,(0,0,4.77),(2.207,0,5.587),.049,8)
    tube(b,9,IRON,(0,0,0),(0,0,.651),.184,8,.139)
    for i in (0,1):
        u=i*4.24
        z=3.424+i*1.486
        box(g,9,YELLOW,u,-.208,z,.398,.363,1.137)
        box(b,9,BLACK,u,-.404,z,.334,.052,1.038)
        if i:box(b,9,IRON,u,-.089,z+.556,.077,.305,.135)
        for j in (-1,0,1):
            pos=z+.318*j
            lit=(j==1 if not second else j==-1)
            tone=(.019,.48,.103) if j<0 else (.791,.028,.015) if j else GOLD
            tube(b,12 if lit else 9,tone if lit else BLACK,(u,-.412,pos),(u,-.461,pos),.111,12)
            for a in np.linspace(.239,2.902,8):
                box(b,9,IRON,u+.139*cos(a),-.503,pos+.147*sin(a),.058,.147,.033)
    named(s.sub(1.22,-.218,4.21),label,2.291,.535,'#174f3b',style='plain',back=True)
    s.put(g,kind=1);s.put(b,kind=3)
def kiosk(s,name,accent=GREEN):
    b,g=Mesh(),Mesh()
    cap(g,59,accent,0,0,0,1.24,.746,.884)
    cap(g,0,CREAM,0,0,.881,1.349,.789,.083)
    cap(g,19,GLASS,0,0,.966,1.215,.692,.868)
    cap(g,59,accent,0,0,1.826,1.366,.839,.112)
    for a in (-1,1):
        for j in (-1,1):box(b,9,IRON,a*.593,j*.33,1.421,.055,.061,.896)
    for z in (1.24,1.53):
        box(b,20,ZINC,0,0,z,1.146,.563,.027)
    named(s.sub(0,-.397,.628),name,.97,.226,'#192c36',style='plain')
    s.put(g,kind=1);s.put(b,kind=3)


def grade_strip(s,length,width,m=8,c=ASPHALT,steps=None,ramp=0.,lane=False,seal=False,markings=True):
    """Connect local (0,0) to the existing surface along +Y without a step.
    Fit a gently varying bench and carry smooth crossfall over the last 5m.
    """
    scene=s.scene
    steps=steps or max(2,round(length*.64))
    w=width*.5
    rows=np.linspace(0.,length,steps+1)
    side=np.linspace(-w,w,7)
    v,u=np.meshgrid(rows,side,indexing='ij')
    xy=np.stack((u,v),axis=2)@s.rot+s.origin[:2]
    surface=height(scene.h,xy)
    dist=v/length
    from region import smooth
    initial=s.origin[2]
    dest=surface[-1,3]+.045
    sheet=initial+(dest-initial)*dist
    if ramp:sheet+=(surface-sheet)*np.sin(pi*dist)*ramp
    merge=smooth((v-length+5)/5.)
    ylevel=sheet*(1-merge)+(surface+.052)*merge
    # Two metre survey spacing. Do not change the last shoulder of a public road.
    mid=s.xy(0,length*.5)
    x0,y0=np.int32((mid+1024)*.5)
    q=round(length*.27+w+5)
    span=np.s_[y0-q:y0+q,x0-q:x0+q]
    iy,ix=np.mgrid[span[0],span[1]]
    local=s.local(np.stack((ix*2-1024,iy*2-1024),axis=2))
    x,y=local[:,:,0],local[:,:,1]
    if not seal:
        h=scene.h[span]
        target=np.interp(y,rows,ylevel[:,3])
        fade=smooth((w+4.-abs(x))/2.56)*smooth((length-2-y)/4.)*smooth((y+3.)/3.)
        h+=np.minimum(target-.24-h,0)*fade
    g,b=Mesh(),Mesh()
    xyz=np.dstack((u,v,ylevel-initial))
    for j in range(steps):
        for k in range(6):
            a,b1,c1,d=xyz[j,k],xyz[j,k+1],xyz[j+1,k+1],xyz[j+1,k]
            g.face(m,c,[a,b1,c1,d],normal=(0,0,1))
            if not k or k==5:
                e,f=(a,d) if not k else (c1,b1)
                g.face(0,STONE,[e,f,f-[0,0,1.37],e-[0,0,1.37]],normal=(-1 if not k else 1,0,0))
        if lane and markings:
            for k in (-1,1):
                for off,wd,paint in ((.116,.071,YELLOW),(w-.351,.094,MILK)):
                    x0=k*off
                    a=np.interp(x0,side,ylevel[j])-initial+.014
                    d=np.interp(x0,side,ylevel[j+1])-initial+.014
                    b.face(59,paint,[(x0-wd,rows[j],a),(x0+wd,rows[j],a),
                                (x0+wd,rows[j+1],d),(x0-wd,rows[j+1],d)],normal=(0,0,1))
    s.put(g,10,True);s.put(b,1)
    footprint(s,0,length*.5,width+.704,length,1 if lane else 4,0,1)
    return float(abs((dest-initial)/length))

