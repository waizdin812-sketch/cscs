"""Added working parts for older rooms and narrow tenements."""
from mesh import *
from village import stone,white,iron,zinc,cedar,bench

def interior(panes):
    g=Mesh()
    for q in panes.reshape(-1,4,11):
        u=q[:,0];z=q[:,1];w=float(np.ptp(u));h=float(np.ptp(z));x=u.mean()
        lo=z.min();high=z.max()
        # Inside return, bottom rail, opening sash. Hardware must stop short of the clear entrance.
        for s in (-1,1):
            g.box(4,cedar,(x+s*(w/2-.041),.092,lo+h*.5),(.082,.19,h),omit=(2*s,))
        g.box(4,cedar,(x,.096,high-.046),(w-.164,.171,.092))
        g.box(4,cedar,(x,.115,lo+.032),(w+.076,.233,.064))
        g.box(4,cedar,(x,.071,lo+.5*h),(.058,.077,h-.096))
        if lo>.54:g.box(6,(.53,.42,.277),(x,.196,lo-.037),(w+.20,.362,.074))
    return g

def loggia(span,at,wood):
    g=Mesh();trim=Mesh()
    # Cast or framed projecting bay, returned on both flanks and carried on a pair of knee braces.
    m=4 if wood else 20;frame=cedar if wood else iron
    front=-1.19 if wood else -1.36
    left=at-span*.5;right=at+span*.5
    g.box(4 if wood else 0,cedar if wood else stone,(at,(front-.08)*.5,.029),(span,-front-.08,.191))
    for x in (left+.205,right-.205):
        g.beam(m,frame,(x,-.222,-.728),(x,front+.21,-.054),.132,.135,(1,0,0))
        g.box(m,frame,(x,(front-.18)*.5,-.103),(.14,-front-.18,.14))
    for s in (-1,1):
        x=at+s*(span/2-.054)
        g.box(m,frame,(x,front+.052,.607),(.108,.104,1.119))
        g.box(m,frame,(x,(front-.19)*.5,1.151),(.087,-front-.19,.079))
        g.box(m,frame,(x,(front-.24)*.5,.334),(.077,-front-.24,.063))
        for y in np.arange(front+.221,-.24,.16):
            trim.box(m,frame,(x,y,.735),(.032,.044,.8),omit=(3,-3))
    for z,h in [(1.151,.071),(.335,.071)]:
        g.box(m,frame,(at,front+.054,z),(span-.163,.081,h))
    if wood:
        for x in np.linspace(left+.21,right-.21,round(span/.16)):
            trim.box(4,frame,(x,front+.054,.739),(.109,.039,.781),omit=(3,-3))
    else:
        for x in np.linspace(left+.16,right-.16,round(span/.163)):
            trim.box(m,frame,(x,front+.054,.724),(.032,.048,.782),omit=(3,-3))
    return g,trim

def shelves():
    g=Mesh()
    for x in [-1.84,-.615,.615,1.84]:
        g.box(6,cedar,(x,-.214,1.522),(.052,.445,3.044))
    for x in [-1.23,0,1.23]:
        g.box(6,cedar,(x,-.174,.095),(1.189,.367,.19))
        for s in [-1,1]:
            g.box(6,(.55,.36,.197),(x+s*.292,-.402,.469),(.571,.053,.434))
            g.box(9,zinc,(x+s*.069,-.454,.501),(.032,.058,.139))
    g.box(6,cedar,(0,-.227,3.087),(3.79,.526,.076))
    return g

def lighting():
    g=Mesh()
    g.box(20,iron,(0,0,.084),(.445,.445,.139))
    for a in (-1,1):
        for b in (-1,1):
            g.box(9,zinc,(a*.177,b*.177,.18),(.049,.049,.06))
        g.beam(20,iron,(a*.212,0,.143),(a*.093,0,.539),.116,.051)
    g.beam(20,iron,(0,0,3.442),(0,-.504,3.895),.057,.068,(1,0,0))
    g.box(20,iron,(0,-.408,3.879),(.083,.442,.077))
    g.box(9,zinc,(0,-.716,3.847),(.403,.635,.107))
    g.box(12,(1,.83,.63),(0,-.725,3.773),(.317,.52,.045))
    return g

def wharf():
    g=Mesh()
    for s in (-1,1):
        for k in range(4):
            x=(k-1.5)*1.47
            g.beam(9,zinc,(x-.6,s*1.251,.216),(x+.6,s*1.251,2.391),.064,.105)
        # Latching bars and gate hinge plates on the accessible end.
        for y in (-.82,-.31,.31,.82):
            g.box(9,zinc,(s*3.066,y,1.312),(.058,.048,2.243))
            for z in (.28,2.34):
                g.box(20,iron,(s*3.046,y,z),(.071,.152,.128))
            g.box(9,zinc,(s*3.101,y-.107,.955),(.036,.241,.049))
    return g

def additions(pack,entries):
    for p,s,k,i,m,r in entries(pack.pages):
        def use(key,name,make,kind):
            if key not in pack.cache:pack.register(key,make())
            pack.put(key,name,r[6:22],kind)
        if k==10 and m in (18,19):
            v=pack.models[i][0]
            if len(v) not in (16,20) or abs(v[:,2]).max()>.01 or np.ptp(v[:,0])<=12:continue
            use(('lining',i),'inner_sash',lambda:interior(v),15)
            # End of a row facing away from the fire stairs. Retain a short window
            # maintenance gallery below the hinged shutters on masonry elevations.
            if m==18 and len(v)==20:
                pos=r[[9,17]]
                inward=r[[8,16]];toward=r[[6,14]]
                distance,j=pack.near.query(pos)
                delta=pack.doors[j,:2]-pos
                side=np.dot(delta,toward)
                if abs(abs(side)-7)<1.1 and 6<np.dot(delta,inward)<8 and r[13]-pack.doors[j,2]>3.1:
                    wood=v[:,0].max()<6.4 and r[9]<500
                    at=2.8 if side>0 else -2.8
                    tall=v[:,1].min()<.34
                    key=('gallery',at,wood,tall)
                    if key not in pack.cache:
                        g,trim=loggia(3.39 if tall else 3.68,at,wood)
                        pack.register(key,g)
                        pack.register((key,'rails'),trim)
                    pack.put(key,'balcony' if tall else 'gallery',r[6:22],10,solid=True)
                    pack.put((key,'rails'),'spindles',r[6:22],1)
        if k in (13,3) and i==45:use('case','cabinet',shelves,15)
        if k==1 and i==2756:use('lamp','streetlight',lighting,14)
        if k==1 and i in (3757,3759,3761,3763):use('lock','container',wharf,14)
