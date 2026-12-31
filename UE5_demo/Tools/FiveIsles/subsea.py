"""Twin maritime passages. Coordinates are local to each surveyed station.
The aperture of the portal is the interior wall outline. The outer armour,
clearance paint and water barrier follow the very same deck profile.
"""
from forms import *

def portals(radius,palette):
    a=Shape()
    for side in (-1,1):
        p=side*radius
        a.block(81,GREY,2.,p+side*1.33,1.,4.,2.49,9.28)
        a.block(82,MIST,.23,p+side*.94,3.5,.86,1.88,7.)
        a.block(91,palette,-.19,p+side*.41,2.82,.1,.74,4.9)
        for i in range(5):
            a.strut(-120,WHITE,(-.28,p+side*.07,.95+.81*i),(-.28,p+side*.72,.63+.81*i),.127)
        for step in range(7):
            a.block(81,GREY,-.56-step*1.25,p+side*(1.48+.38*step),.34-step*.43,
                    1.53,1.09,9.-step*.36,side*-.3)
            a.block(-82,MIST,-.56-step*1.25,p+side*(1.48+.38*step),4.88-step*.61,
                    1.56,1.15,.143,side*-.3)
        a.block(-91,DARK,-.44,side*2.23,6.58,.29,1.27,.72)
        for h in (-1.,1.):
            a.strut(-123,LEAF if side>0 else COPPER,(-.61,side*2.23+h*.365,6.77),(-.61,side*2.23 if side>0 else side*2.23-h*.365,6.362),.123)
        # Clearance rings and light-grey steel arch outside the opening.
        a.pole(91,GREY,(-.42,p,6.83),(-.42,p,9.956),.072)
        a.drum(-123,COPPER,-.42,p,9.956,.102,.17)
        a.block(81,MIST,.38,side*(radius-.408),5.8,1.32,1.76,1.57)
    a.block(82,MIST,1.25,0,7.21,3.43,2*radius+4.,1.585)
    a.block(91,palette,1.25,0,8.1,3.85,2*radius+4.45,.24)
    for i in range(11):a.block(-120,WHITE,-1.37-i*.68,0,.024,.22,2*radius-2.98,.019)
    return a

def fixtures(radius,hue,n):
    a=Shape()
    for side in (-1.,1.):
        y=side*(radius-.175)
        a.block(-91,DARK,0,y,3.47,2.88,.244,.247)
        a.block(-110,PAPER,0,y-side*.11,3.44,2.61,.163,.124)
        for step in (-3.,1.):
            a.block(-123,WHITE,step,y+side*.092,.49,.127,.056,.104)
        if not n:
            a.block(91,hue,0,y,1.26,.78,.27,1.24)
            a.block(-92,BLACK,0,y-side*.141,1.44,.52,.045,.54)
            a.drum(-114,COPPER,0,y-side*.187,.897,.124,.621,9)
            for i in (-1.,1.):
                a.block(-120,WHITE,0,y-side*.16,1.26+.394*i,.374,.052,.034)
        if n==1:
            a.block(-91,DARK,0,y,4.414,1.8,.23,.64)
            for k in (-1,1):
                a.strut(-123,LEAF,(-.66*side,y-side*.13,4.39+k*.258),(-.28*side,y-side*.13,4.39),.092)
                a.block(-123,WHITE,k*.362+.23,y-side*.13,4.39,.146,.064,.32)
        if n==3:
            q=side*2.32
            a.pole(-91,GREY,(-1.398,q,5.59),(1.398,q,5.59),.468,n=12)
            for x in (-1.31,1.31):
                a.pole(-91,MIST,(x-.135,q,5.59),(x+.135,q,5.59),.491,n=12)
                a.pole(-91,DARK,(x-.144,q,5.59),(x+.144,q,5.59),.393,n=12)
                a.strut(-91,DARK,(x,q,5.96),(x,q,6.29),.13)
                for i in range(6):
                    t=pi*i/3.
                    a.strut(-91,GREY,(x*1.112,q,5.59),(x*1.112,q+.342*cos(t),5.59+.342*sin(t)),.052)
    return a

def gallery(B,r,q,right,s,shoulder,band):
    radius=r.width*.5+shoulder-.11
    hue=srgb('23546b') if r.side=='N' else srgb('ae5533')
    # Keep 24 m of daylight between the main street and the abutment.
    j0,j1=5,len(q)-6
    for j in (j0,j1):
        yaw=atan2(-right[j,0],right[j,1])+(pi if j==j1 else 0)
        B.put(B.family(('portal',r.side),lambda:portals(radius,hue)),q[j],yaw,exposure=.27)
    for i in range(j0,j1,10):
        stop=min(j1,i+10)
        group=slice(i,stop+1)
        sec=q[group].copy()
        sec[0]+=(sec[0]-sec[1])*.015
        sec[-1]+=(sec[-1]-sec[-2])*.015
        p=q[(i+stop)//2]
        inner=Shape();outer=Shape()
        def panel(mesh,material,c,x,z,y,w,direction):
            band(mesh,material,c,sec-p,right[group],s[group],x,z,y,w,direction)
        for sign in (-1.,1.):
            w=radius*sign
            inward=-sign*right[i]
            panel(inner,81,GREY,w,-.21,w,.67,inward)
            panel(inner,82,CREAM,w,.67,w,1.06,inward)
            panel(inner,89,hue,w,1.06,w,1.39,inward)
            panel(inner,82,MIST,w,1.39,w,3.967,inward)
            panel(inner,81,GREY,w,3.967,w,4.56,inward)
            panel(inner,81,GREY,w,4.56,w*.805,5.74,inward+[0,0,-1])
            panel(inner,81,DARK,w*.805,5.74,w*.664,6.214,inward+[0,0,-1])
            for h in (1.49,3.81):
                panel(inner,-91,BRASS,w*.995,h,w*.995,h+.056,inward)
            for offset in (.53,.633):
                panel(inner,-91,GREY,w*offset,6.08,w*(offset+.045),6.08,(0,0,-1))
            ext=w+sign*.68
            panel(outer,81,GREY,ext,-1.23,ext,5.13,-inward)
            panel(outer,79,GREY,ext,5.13,w*.71,6.98,-inward+[0,0,1])
        panel(inner,81,DARK,-radius*.664,6.214,radius*.664,6.214,(0,0,-1))
        panel(outer,81,ROADGREY,-radius*.71,6.98,radius*.71,6.98,(0,0,1))
        panel(outer,81,GREY,-radius-.68,-1.23,radius+.68,-1.23,(0,0,-1))
        B.put(inner,p,exposure=0.)
        B.put(outer,p,exposure=.89)
    for k,j in enumerate(range(j0+1,j1,2)):
        yaw=atan2(-right[j,0],right[j,1])
        n=k%8
        B.put(B.family(('fit',r.side,n),lambda:fixtures(radius,hue,n)),q[j],yaw,kind=13,exposure=0.)
    return q[j0:j1+1]

ROADGREY=srgb('68665f')

