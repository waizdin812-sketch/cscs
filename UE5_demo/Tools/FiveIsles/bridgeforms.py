"""Engineering details for long straits. All offsets in surveyed map metres.

Use existing bearings and continuous driving surfaces. Each footing samples
the bed below its own shaft. The cable system is fitted in plan and section,
including over a curving span. No beam crosses a lane below the clearance
envelope. Where an arch changes sweep, paired outriggers carry the hangers.
"""
from pathlib import Path
from math import sin,cos,atan2,pi,degrees,ceil
import numpy as np
from forms import Shape,srgb,tone,WHITE,CREAM,MIST,BRASS,BRONZE,DARK,ASH,CEDAR,NUT,LAMP
from roads import STEEL,SAFETY,ROADSTONE,FOAM
from parcels import Plot,Plans
from roadbook import Survey
from motorgraph import check
from channels import SPANS

RED=srgb('a1422c')
TEAL=srgb('295059')
BLUE=srgb('2e6080')
YELLOW=srgb('db972c')
ZINC=srgb('9faead')
NIGHT=srgb('303e48')
IVORY=srgb('dfded2')
SHALE=srgb('535a5b')
SOIL=srgb('8a573d')
COPPER=srgb('85452d')
HAZARD=srgb('ff432c')
SPIRE=srgb('d5d6c9')

def rotate(n):
    return atan2(-n[0],n[1])

class Frame:
    """Partition long members at their bracing so streaming stays local."""
    def __init__(self,q,s):
        self.q=q
        self.p=q.p(s)
        self.data=Plot(q.book,q.ward,self.p)
        self.detail=Shape()
        self.remote=Shape()
    def beam(self,m,c,x,y,w,d=None,*,far=True,up=None):
        left=x-self.p
        right=y-self.p
        self.detail.strut(m,c,left,right,w,d,up=up)
        if far:self.remote.strut(m,c,left,right,max(.164,w),max(.17,d or w),up=up)
    def cable(self,c,x,y,r,far=True):
        self.detail.pole(-91,c,x-self.p,y-self.p,r,n=9,cap=False)
        if far:self.remote.strut(-91,c,x-self.p,y-self.p,max(.155,r*1.82))
    def box(self,m,c,s,x,z,w,d,h,far=False):
        q=self.q
        theta=rotate(q.r.cross(s))
        center=q.p(s,x,z)-self.p
        self.detail.block(m,c,*center,w,d,h,theta)
        if far:self.remote.block(m,c,*center,w,d,h,theta)
    def finish(self):
        self.data.pair(self.detail,self.remote)

class Span:
    def __init__(self,book,survey,ward,name,lo,hi,tag):
        self.r=survey.links[name]
        self.ward=ward
        self.survey=survey
        self.book=book
        self.lo=lo;self.hi=hi
        self.tag=tag
        self.edge=self.r.edge
        assert lo%18==hi%18==0. and 0.<lo<hi<self.r.run
        # The next chicane must stay clear even if the steelwork and its
        # foundations extend beyond the chord on the outside of the bend.
        t=np.arange(lo,hi+1,.999)
        z=self.r.at(t)[:,2]
        for side in (-1.,1.):
            p=self.r.at(t)[:,:2]+self.r.cross(t)*((self.edge+1.093)*side)
            assert np.min(z-survey.ground(p))>2.,name
    def p(self,s,x=.0,z=.0):
        n=self.r.cross(s)
        return self.r.at(s)+[n[0]*x,n[1]*x,z]
    def base(self,s,reach,span,color,foundation=False):
        # Centre the cap on the existing eighteen-metre pier grid.
        assert s%18==0.
        g=Frame(self,s)
        g.box(81,ROADSTONE,s,.0,-1.476,span*1.08,reach*2.+1.56,1.672,True)
        g.box(91,SHALE,s,.0,-.802,span,reach*2.+1.112,.293,True)
        for side in (-1.,1.):
            x=reach*side
            for h,w in [(-.517,span*.82),(-.164,span*.704)]:
                g.box(91,color,s,x,h,w,1.42,.367,True)
            g.beam(81,ROADSTONE,self.p(s,x*.552,-3.547),self.p(s,x,-1.18),span*.67,1.29)
            if foundation:
                bank=self.p(s,x)
                foot=self.survey.ground(bank[:2])-.709
                v,height=bank-g.p,bank[2]
                for m in (g.detail,g.remote):
                    m.drum(81,ROADSTONE,*v[:2],foot-height,1.49,height-foot-1.364,12,1.181)
                    m.drum(81,SHALE,*v[:2],min(.436,foot+.834)-height,1.55,.941,12)
                    m.drum(91,color,*v[:2],-3.496,1.234,1.565,12,1.331)
                g.detail.drum(91,SAFETY,*v[:2],1.25-height,1.422,.286,16)
                g.detail.drum(91,STEEL,*v[:2],1.064-height,1.383,.169,16)
        g.finish()
    def tab(self,g,s,x,shade):
        side=1. if x>0 else -1.
        g.beam(91,shade,self.p(s,side*(self.edge-.751),-.596),self.p(s,x,-.595),.813,.611)
        g.box(91,STEEL,s,x,-.47,.826,.655,.673)
        g.box(91,shade,s,x,-.143,.718,.47,.363)
    def views(self,high,focal):
        # QA only. All poses are relative to the same metre samples as traffic.
        mid=(self.lo+self.hi)*.5
        for i,(s,x,z,w,level,hour) in enumerate([
            (self.lo-79.,1.759,.14,self.lo+54.,3.146,12.41),
            (self.hi+40.,-1.947,.09,self.hi-78.,2.411,14.42),
            (focal-31.,-1.785,.073,focal,high*.186,13.1),
            (mid,min(246.,.83*(self.hi-self.lo)),high*.796,mid,high*.296,12.2),
            (focal+31.,-42.17,high*.439,focal,high*.333,17.2),
            (self.lo-32.,1.694,.26,self.lo+85.,3.39,20.5)]):
            s=np.clip(s,.0,self.r.run-.1)
            x0=self.p(s,x,z)
            d=self.p(w,.0,level)-x0-[.0,.0,1.5]
            self.book.stamp(self.tag+str(i),x0,degrees(atan2(d[1],d[0])),
                            degrees(atan2(d[2],np.linalg.norm(d[:2]))),hour=hour)
    def underside(self):
        # A pair of continuous longitudinal girders carries the roadway
        # between the towers. Horizontal diaphragms at the hanger stations
        # replace the original short pavement bents over the ship channel.
        reach=self.r.half*.733
        for at in range(self.lo,self.hi,18):
            g=Frame(self,at+9.)
            for u in [at,at+9.]:
                v=u+9.
                for side in (-1.,1.):
                    x=reach*side
                    for z,w,h,m,color in ((-1.31,.386,1.144,91,SHALE),(-1.882,.81,.124,91,ZINC)):
                        g.beam(m,color,self.p(u,x,z),self.p(v,x,z),w,h)
                    g.beam(91,STEEL,self.p(u,x,-1.634),self.p(u+4.5,0.,-1.487),.226,.212,far=False)
                    g.beam(91,STEEL,self.p(v,x,-1.634),self.p(u+4.5,0.,-1.487),.226,.212,far=False)
                g.box(91,SHALE,u,.0,-1.17,.346,2.*self.edge-.184,.827,True)
            g.finish()
        # Along the water at small-craft height, looking beneath the span.
        mid=(self.lo+self.hi)*.5
        pier=self.p(mid)
        normal=self.r.cross(mid)
        at=pier.copy()
        at[:2]+=normal*41.
        at[2]=.946
        self.book.stamp(self.tag+'strait',at,degrees(atan2(-normal[1],-normal[0])),
            degrees(atan2(max(1.,pier[2]-3.)*.52,41.)),hour=8.6)

    def test(self,f):
        t=np.linspace(self.lo-14.,self.hi+14.,int((self.hi-self.lo)*.61)+1)
        for side in (-1.,1.):
            p=self.r.at(t)
            p[:,:2]+=self.r.cross(t)*(self.r.half-.854)*side
            p[:,2]+=.084
            for i,v in enumerate(p):
                self.book.test(self.tag+'edge'+str(int(side))+'.'+str(i),v)
            road=self.r.at(t)
            road[:,:2]+=self.r.cross(t)*(1.833 if self.r.coast!='E' else 3.91)*side
            check(f,self.tag+('+' if side>0 else '-'),road[::int(side)],.516)

def birdlight(g,s,x,z,tint=HAZARD):
    g.box(91,NIGHT,s,x,z,.534,.519,.468)
    g.box(-123,tint,s,x,z+.422,.421,.386,.443,True)
    g.box(-91,STEEL,s,x,z+.712,.528,.493,.073)

def ribs(q,sizes,rises,shade,trim,wood=False):
    # Segmented tied arches with pinned feet, a top chord, diagonal pairs,
    # joint collars and a separate, continuous tension member.
    a=q.lo
    offset=q.edge+1.544
    for idx,(length,h) in enumerate(zip(sizes,rises,strict=True)):
        end=a+length
        if not idx:q.base(a,offset,3.328,trim,True)
        q.base(end,offset,3.328,trim,True)
        intervals=int(length//4.5)
        def leg(j):
            t=j/intervals
            return a+length*t,.918+h*4.*t*(1.-t)
        for j in range(intervals):
            start,z=leg(j)
            b,y=leg(j+1)
            g=Frame(q,(start+b)*.5)
            for side in (-1,1):
                x=offset*side
                u=q.p(start,x,z);v=q.p(b,x,y)
                m=87 if wood else 91
                g.beam(m,shade,u,v,.871,1.02)
                g.beam(m,trim,u+[0,0,-.713],v+[0,0,-.713],.743,.339,far=False)
                g.beam(91,shade,q.p(start,x,-.117),q.p(b,x,-.117),.819,1.126)
                if wood:
                    g.beam(87,ASH,u+[0,0,.551],v+[0,0,.551],.754,.151,far=False)
                if j%2==0:
                    q.tab(g,start,x,trim)
                    g.box(91,trim,start,x,z,.477,1.023,1.161)
                    if j:
                        g.beam(m,trim,q.p(start,x,.32),u,.221,.258)
                        if 2<j<intervals-2 and not wood:
                            r1=q.p(start,x,.319);r2=q.p(start+4.5,x,(z+y)*.49)
                            g.cable(ZINC,r1,r2,.047,False)
                        g.box(91,DARK,start,x,.627,.625,.638,.423)
                        g.box(-110,LAMP,start,x,.83,.462,.426,.076)
                    else:
                        g.box(91,trim,start,x,.851,1.749,1.37,2.611,True)
                if j==intervals-1:g.box(91,trim,b,x,.851,1.749,1.37,2.611,True)
            if j%4==0 and z>11.5:
                g.beam(91,trim,q.p(start,-offset,z-.251),q.p(start,offset,z-.251),.328,.573)
                for k in (-1.,1.):
                    g.beam(91,shade,q.p(start,k*offset,z-3.06),q.p(start,k*(offset-3.691),z-.235),.317,.417)
            if j==intervals//2:
                for side in (-1,1):birdlight(g,start,offset*side,z+.547)
            g.finish()
        a=end
    assert a==q.hi
    q.views(max(rises),q.lo+sizes[0]*.43)

def truss(q,pace,color,trim,h):
    # Polygonal Warren panels with the floor outside the traffic lane.
    assert q.lo%18==0 and (q.hi-q.lo)%(2*pace)==0
    web=q.edge+1.179
    count=(q.hi-q.lo)//pace
    for k in range(0,count,2):
        left=q.lo+k*pace
        g=Frame(q,left+pace)
        x1=left+pace
        x2=left+2*pace
        if not k%10:q.base(left,web,2.841,trim,True)
        if k==count-2:q.base(x2,web,2.841,trim,True)
        for side in (-1.,1.):
            x=side*web
            for start,end in ((left,x1),(x1,x2)):
                g.beam(91,color,q.p(start,x,-.36),q.p(end,x,-.36),.613,.887)
                q.tab(g,start,x,trim)
            for e in [left,x2]:
                g.beam(91,color,q.p(e,x,.0),q.p(x1,x,h),.458,.431)
            g.box(91,trim,x1,x,h,.871,.649,1.06)
            g.box(91,trim,left,x,.26,1.431,.683,1.492)
            g.box(-120,SAFETY,left,x-side*.351,.447,.621,.019,.123)
            if k!=count-2:
                for alpha in (.0,.5):
                    a=x1+2.*alpha*pace
                    b=a+pace
                    g.beam(91,color,q.p(a,x,h),q.p(b,x,h),.708,.703)
                    if not k%4:
                        g.beam(91,trim,q.p(a,x if not alpha else .0,h+.319),q.p(b,.0 if not alpha else -x,h+.319),.156,.138,far=False)
        g.beam(91,trim,q.p(x1,-web,h-.077),q.p(x1,web,h-.077),.528,.457)
        if not k%6:
            g.box(91,STEEL,x1,.0,h-.383,1.049,2.514,.233)
            g.box(-110,LAMP,x1,.0,h-.517,.938,2.342,.081)
        g.finish()
    q.views(h,q.lo+pace)


def saddle(q,s,reach,h,color,trim):
    """Paired portal legs, wind diagonals, maintenance walks and saddles."""
    q.base(s,reach,4.635,color,True)
    g=Frame(q,s)
    for sign in (-1.,1.):
        x=reach*sign
        g.box(81,SHALE,s,x,1.083,3.65,2.153,2.45,True)
        g.box(91,color,s,x,h*.5,2.67,1.55,h+.172,True)
        for side in (-1.,1.):
            for offset in (-.633,.633):
                g.beam(91,trim,q.p(s+side*1.361,x+offset,2.261),q.p(s+side*1.361,x+offset,h-.135),.171,.293,far=False)
        for z in (2.512,h*.28,h*.71,h-1.472):
            g.box(91,trim,s,x,z,3.164,2.014,.264,True)
        g.box(91,trim,s,x,h-.62,4.414,2.318,1.27,True)
        g.box(91,color,s,x,h+.239,2.716,1.939,.827,True)
        g.box(-91,STEEL,s,x,h+.697,3.048,2.159,.14)
        birdlight(g,s,x,h+.953)
        for a,b in ((.315,.648),(.648,.949)):
            g.beam(91,color,q.p(s,x,a*h),q.p(s,-x,b*h),.492,.675)
        g.box(91,trim,s,x,h*.291,3.861,2.643,.332)
    for z in (.303,.656,.957):
        g.box(91,color,s,.0,z*h,1.804,reach*2.,1.156,True)
        for side in (-1.,1.):
            g.box(91,trim,s+side*.927,.0,z*h+.471,.172,reach*2.,.176)
    # A narrow underside inspection gantry, including a guardrail on
    # the side facing the channel. Anchor the uprights to the grating.
    h0=.303*h+.682
    g.box(91,SHALE,s+1.061,.0,h0,1.42,reach*2.-1.,.166)
    for x in np.linspace(-reach+.43,reach-.43,int(1.75*reach)+1):
        g.box(91,ZINC,s+1.715,x,h0+.523,.074,.07,1.047)
    g.box(91,ZINC,s+1.715,.0,h0+1.037,.115,reach*2.-.72,.09)
    g.finish()

def suspension(q,a,b,height,fill,trim):
    assert all(not k%18 for k in (a,b)) and q.lo<a<b<q.hi and height>38.
    # The cable follows a chord in the horizontal plane. The hangers meet
    # the road on the actual normal at each outrigger. Increase the offset
    # by the worst deviation of the alignment from the chord.
    spans=[(q.lo,a,2.41,height,4.6),(a,b,height,height,height-8.56),(b,q.hi,height,2.41,4.6)]
    def cord(s,u,v,z0,z1,sag,x):
        t=(s-u)/(v-u)
        return (1.-t)*q.p(u,x,z0)+t*q.p(v,x,z1)-[0,0,sag*4.*t*(1.-t)]
    reach=q.edge+1.68
    for k in range(4):
        excess=0.
        for row in spans:
            for s in np.linspace(*row[:2],91):
                for side in (-1.,1.):
                    p=cord(s,*row,reach*side)
                    excess=max(excess,q.edge+1.67-side*np.dot(p[:2]-q.p(s)[:2],q.r.cross(s)))
        if excess<.01:break
        reach+=excess+.13
    assert reach<q.edge+8.17,(q.tag,reach)
    print(q.tag,'cable spread',reach)
    for s in (a,b):saddle(q,s,reach,height,fill,trim)
    for s in (q.lo,q.hi):
        q.base(s,reach,5.428,SHALE,True)
        g=Frame(q,s)
        for side in (-1.,1.):
            g.box(81,ROADSTONE,s,reach*side,1.143,5.232,2.46,2.57,True)
            g.box(91,fill,s,reach*side,2.437,3.85,2.029,.452,True)
            g.box(91,trim,s,reach*side,2.65,2.389,1.672,.121)
        g.finish()
    for row in spans:
        u,v=row[:2]
        for s in np.arange(u,v,4.5):
            g=Frame(q,s+2.25)
            for sign in (-1.,1.):
                x=reach*sign
                hook=cord(s,*row,x)
                next_hook=cord(s+4.5,*row,x)
                g.cable(fill,hook,next_hook,.282)
                side=(q.edge+.718)*sign
                g.beam(91,fill,q.p(s,side,-.624),q.p(s+4.5,side,-.624),.811,.927)
                if s==u:continue
                assert hook[2]>q.p(s)[2]+2.14
                g.cable(trim,hook,hook+[0,0,.03]+(next_hook-hook)*.1,.312,False)
                q.tab(g,s,side,fill)
                g.cable(IVORY,q.p(s,side,.026),hook,.087)
                g.box(91,trim,s,side,.43,.372,.41,1.095)
                if not (s-u)%18:
                    g.box(-110,LAMP,s,side,1.011,.362,.386,.166)
            g.finish()
    q.views(height,a)

def stays(q,summits,height,wing,fill,trim,lean=False):
    """A split mast with harp stays or a pair of raked staysail masts."""
    for place,direction in summits:
        reach=q.edge+2.13
        q.base(place,reach,4.787,trim,True)
        g=Frame(q,place)
        rake=direction*.246*height if lean else .0
        gap=reach-.524 if lean else 1.874
        for sign in (-1.,1.):
            x=reach*sign
            bottom=q.p(place,x,-.135)
            crown=q.p(place+rake,gap*sign,height)
            g.beam(89,fill,bottom,crown,2.17,3.267)
            g.beam(91,trim,bottom,q.p(place,x,3.127),2.938,3.636)
            for off in (-1.,1.):
                d=np.r_[q.r.cross(place)*off*1.103,.0]
                g.beam(91,trim,bottom+d,crown+d,.18,.312,far=False)
            g.box(91,trim,place+rake,gap*sign,height-.069,3.496,2.426,1.191,True)
            birdlight(g,place+rake,gap*sign,height+.744)
            for j in range(1,wing+1):
                for side in (-1.,1.):
                    k=.517+.419*j/wing
                    stay=bottom*(1.-k)+crown*k
                    length=9.*j
                    if lean and side==direction:length*=.613
                    end=place+side*length
                    assert q.lo<=end<=q.hi
                    offset=q.edge+1.147
                    # Fit the lowest ten metres of a straight stay outside
                    # the lamps as well as the parapet.
                    for rep in range(5):
                        base=q.p(end,offset*sign,.325)
                        over=.0
                        for t in np.linspace(.0,.41,23):
                            node=(1.-t)*base+t*stay
                            station=end*(1.-t)+(place+rake*k)*t
                            if node[2]-q.p(station)[2]>10.49:break
                            clear=np.dot(q.r.cross(station),node[:2]-q.p(station)[:2])*sign
                            over=max(over,q.edge+.323-clear)
                        if over<.015:break
                        offset+=over*1.47
                    assert offset<q.edge+4.453,(q.tag,end,offset)
                    h=Frame(q,(place+end)*.5)
                    q.tab(h,end,offset*sign,trim)
                    h.cable(IVORY,base,stay,.133)
                    h.cable(trim,base,base+(stay-base)*.078,.202,False)
                    h.cable(trim,stay,stay+(base-stay)*.044,.194,False)
                    h.box(91,trim,end,offset*sign,.271,.912,.751,.595,True)
                    h.finish()
        for k in (.297,.753,.978):
            if lean and k==.753:continue
            p=place+k*rake
            half=(1.-k)*reach+k*gap
            g.beam(89,fill,q.p(p,half,height*k),q.p(p,-half,height*k),2.133,1.539)
            g.beam(91,trim,q.p(p,half,height*k-.806),q.p(p,-half,height*k-.806),2.154,.203,far=False)
        g.finish()
    q.views(height,summits[0][0])

def install(world,fields,dest,proof):
    survey=Survey(world,fields/'fields.npz')
    book=Plans(dest,proof,'ZZSpans')
    with (proof/'wheels.views').open('w') as f:
        print('qa183\twheel\t0\t0\t0\t0\t12\t0',file=f)
        def channel(tag):
            q=Span(book,survey,*SPANS[tag],tag)
            q.underside()
            q.test(f)
            return q
        suspension(channel('fly'),630,846,46.744,TEAL,ZINC)
        ribs(channel('copper'),[90,126,90],[18.,26.63,18.],RED,COPPER)
        stays(channel('sail'),[(558.,1),(738.,-1)],51.226,14,IVORY,BLUE,True)
        stays(channel('firn'),[(954.,1),(1170.,1)],59.645,11,SPIRE,NIGHT)
        ribs(channel('larch'),[72,108,72],[15.,18.977,15.],NUT,STEEL,True)
        truss(channel('brass'),9,YELLOW,SHALE,12.742)
        truss(channel('inlet'),9,BLUE,ZINC,11.087)
    book.end()

if __name__=='__main__':
    import sys
    install(*map(Path,sys.argv[1:]))
