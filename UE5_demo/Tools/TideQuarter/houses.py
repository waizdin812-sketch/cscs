"""Harbour row in local coordinates. Front is -Y, street runs along X."""
from structures import *
def shop(i,w,d,n):
    m=Mesh()
    def part(x,y,z,a,b,h,c,s=4):box(m,s,c,x,y,z,a,b,h)
    c=(bay,brick,teal,slate,umber)[i%5]
    roof=(brick,slate,clay,umber,teal)[i%5]
    half=w*.5
    height=n*3.24
    part(0,d*.5,-.37,w+.39,d+.23,1.03,darkcast,0)
    part(0,d*.5,.161,w+.21,d+.17,.105,cement,7)
    part(0,-.51,.081,2.45,1.,.167,cement,7)
    # Wall panels share one metre-scale UV frame through all openings.
    for k in range(n):
        start=k*3.24+.22
        def wall(x,y,b,t):
            if y-x<.001:return
            points=[(x,0,start+b),(y,0,start+b),(y,0,start+t),(x,0,start+t)]
            uv=[(.02+.96*(p[0]+half)/w,(i%4+.983-.96*(p[2]-start)/3.24)/4) for p in points]
            m.face(52,(1,1,1),points,uv)
            part((x+y)/2,.114,start+(b+t)/2,y-x,.22,t-b,cream,3)
        part(0,d,start+1.62,w,.21,3.24,cream,3)
        part(0,d*.5,start+3.15,w+.19,d+.34,.19,sand,0)
        for side in (-1,1):
            part(side*(half-.09),d*.5,start+1.62,.18,d,3.24,sand,3)
            part(side*(half-.14),-.06,start+1.62,.24,.2,3.24,cream,0)
            for yy in (2.1,d-2.1):
                part(side*(half+.022),yy,start+1.59,.072,1.29,1.63,c)
                for j in range(9):part(side*(half+.073),yy,start+.92+.17*j,.046,1.21,.053,shade(c,1.29))
        last=-half
        for j,x in enumerate((-w*.313,0,w*.313)):
            door=k==0 and j==1
            a=.67 if door else .68 if k else w*.115
            sill=0 if door else (.79 if k else .42)
            wall(last,x-a,0,3.24)
            if sill:wall(x-a,x+a,0,sill)
            wall(x-a,x+a,2.65,3.24)
            last=x+a
            for u in (-a,a):part(x+u,0,start+1.34+sill*.5,.096,.34,2.68-sill,cream)
            for z in (sill,2.65):part(x,-.075,start+z,a*2+.24,.43,.112,sand,0)
            if not door:
                part(x,.19,start+(sill+2.65)*.5,2*a,.031,2.65-sill,skyglass,11)
                part(x,.075,start+(sill+2.65)*.5,.058,.134,2.65-sill,c)
                part(x,.075,start+2.06,a*2,.134,.053,c)
            else:
                part(x+.56,.78,start+1.19,.108,1.29,2.38,c)
                part(x+.47,1.29,start+1.18,.111,.067,.14,brass,9)
            if k:
                for side in (-1,1):
                    xx=x+side*(a+.26)
                    part(xx,-.14,start+1.69,.384,.087,1.82,c)
                    for z in range(10):part(xx,-.20,start+.92+.162*z,.36,.057,.057,shade(c,1.23))
            elif not door:
                part(x,1.25,start+.52,a*2,.68,1.04,timber)
                for l in range(5):part(x+(l-2)*.241,1.24,start+1.19,.17,.25,.31,(cream,teal,ochre)[(l+i)%3])
        wall(last,half,0,3.24)
        if k==1 and i%3:
            part(0,-.487,start-.055,w-.28,1.22,.185,flint,0)
            for z in (.1,.96):part(0,-1.04,start+z,w-.44,.075,.072,coal,9)
            for x in np.arange(-half+.24,half-.2,.18):part(x,-1.04,start+.51,.025,.035,.9,slate,9)
    if i%4!=3:
        for j in range(21):
            x=(j-10)*w/22
            col=c if (j+i)%2 else cream
            beam(m,4,col,(x,-.14,3.08),(x,-1.79,2.55),.041,w/22+.004)
            part(x,-1.78,2.425,w/22+.004,.055,.24,col)
    # Overlapping terracotta rows, copper gutters and downpipe.
    for side in (-1,1):
        slope=1.67 if i%3 else 2.34
        def pt(u):return side*(half+.38)*u,height+.26+slope*(1-u)
        for j in range(14):
            x,z=pt(j/14)
            xx,zz=pt((j+1)/14)
            beam(m,5,shade(roof,1-.05*(j%3)),(x,d*.5,z),(xx,d*.5,zz),.139,d+.97)
        x,z=pt(1)
        tube(m,9,slate,(x,-.41,z),(x,d+.45,z),.095,8)
        m.face(3,cream,[(0,0,pt(0)[1]),(x,0,z),(0,0,z)],normal=forward)
        m.face(3,cream,[(0,d,pt(0)[1]),(x,d,z),(0,d,z)],normal=-forward)
        part(0,d*.5,height+.13,w,d,.32,cream,3)
        part(side*half,-.25,height*.5,.109,.146,height,shade(steel,.7),9)
        for j in range(5):part(side*half,-.25,.69+j*1.38,.162,.19,.063,clay,9)
    part(half*.58,d*.74,height+1.59,.86,.8,3.18,brick,1)
    part(half*.58,d*.74,height+3.18,1.04,.93,.183,cement,0)
    for u in (-1,1):
        x=u*half*.82
        rings(m,4,clay,[(x,-1.43,0),(x,-1.43,.53),(x,-1.43,.61)],[.25,.36,.38],12)
        for j in range(12):
            a=j*2.4
            beam(m,13,shade(grass,1+.34*cos(a)),(x,-1.43,.53),(x+.41*cos(a),-1.43+.41*sin(a),1.04+.19*cos(a*5)),.12,.046)
    return m
