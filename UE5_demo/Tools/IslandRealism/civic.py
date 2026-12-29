"""Civic infill, preserving each duty waypoint and road connection."""
from civic_parts import *
from school import base,patch,commons,fence_at

CLINICS={
  7:(15.6,10.46,(.022,.177,.133),0),
  16:(17.49,11.72,(.132,.208,.244),1),
  17:(16.67,13.26,(.39,.175,.062),2),
  19:(14.18,9.48,(.041,.183,.143),1),
  22:(16.86,11.82,(.067,.217,.252),3),
  23:(14.64,10.2,(.12,.268,.212),2),
  26:(16.34,12.24,(.093,.195,.214),0),
  27:(13.77,10.5,(.041,.217,.205),3)}
BRIGADES={8:(1,4.93,1),13:(-1,5.19,0),21:(1,4.66,0),28:(-1,4.81,1)}
HALLS={
  9:(17.61,13.42,'town',0),
  10:(17.43,14.25,'reading',2),
  11:(16.84,13.92,'harbour',0),
  14:(16.49,11.52,'town',2),
  20:(15.23,12.34,'market',1),
  25:(14.67,12.61,'gallery',1),
  29:(15.86,13.43,'gallery',2)}

def branding(site,g,b,title,width,h,y,bg='#154243',x=0,ht=.846):
    box(g,9,IRON,x,y,h,width+.083,.11,ht+.083)
    site.scene.atlas.label(b,title,(x,y-.061,h),width,ht,bg,'#ffecc2')

def desk(g,b,x,y,width,c):
    cap(g,6,TEAK,x,y,0,width,.79,1.042)
    box(b,59,c,x,y-.409,.589,width-.083,.072,.737)
    cap(g,22,LINEN,x,y,1.042,width+.214,.995,.068)
    for u in [x-.284*width,x+.192*width]:
        box(b,9,IRON,u,y,1.251,.088,.12,.29)
        box(b,59,IRON,u,y,1.49,.632,.062,.382)
        cap(b,59,LINEN,u+.509,y-.048,1.112,.223,.312,.037)
    box(b,9,ZINC,x,y-.417,1.448,.38,.12,.662)
    box(b,59,CREAM,x,y-.482,1.481,.311,.04,.48)

def shell(where,width,depth,c,m,accent,entrance,mode,sun=False):
    a=width*.5
    far,g,b=Mesh(),Mesh(),Mesh()
    cap(g,22,TILE,0,depth*.5,-.132,width+.26,depth+.26,.19)
    cap(g,0,STONE,0,depth*.5,H-.198,width+.38,depth+.38,.198)
    door(g,far,m,c,0,0,0,entrance)
    for s in (-1,1):
        l,r=sorted((entrance*.5*s,s*a))
        n=max(1,round((r-l)/2.87))
        for j in range(n):
            v=l+(r-l)*j/n
            t=v+(r-l)/n
            wall(g,m,c,v,v+.29,0)
            window(g,far,m,c,v+.29,t-.29,0,0,.734 if mode else 1.11,2.856,-1,IRON,sun,.58 if not mode else 0)
            wall(g,m,c,t-.29,t,0)
        box(g,m,c,a*s,depth*.5,H*.5,.214,depth,H)
        box(far,59,accent,a*s,depth*.5,.337,.257,depth+.13,.612)
        box(far,59,accent,(l+r)*.5,-.12,.267,r-l,.092,.382)
        for j in range(2):
            x=s*(j+.5)*a/2.
            window(g,far,m,c,x-a*.187,x+a*.187,depth,0,1.14,2.843,1)
            for k in (-1,1):wall(g,m,c,x+k*a*.2185-a*.0315,x+k*a*.2185+a*.0315,depth)
        drain(b,a*s,depth+.174,0,H)
        for v in np.arange(1.56,depth-.43,3.278):
            light(b,s*.47*a,v,H-.259,1.418)
            box(far,51,c,s*a,v,H*.47,.389,.293,H*.94)
    for s in (-1,1):
        box(g,51,c,s*(entrance*.5+.076),-.092,H*.5,.23,.38,H)
    where.put(g,solid=True)
    where.put(far)
    where.put(b,kind=1)
    where.block(0,depth*.5,width,depth,H)
    where.nav(0,depth*.27-1.28,entrance-.14,depth*.54+3.56,3)
    where.scene.points.append(('门厅',where.xy(0,1.2)))
    # All entrances share the 3m and 5m duty line, clear of counters.
    where.nav(0,2.52,1.76,6.38,3)


def clinic(where,title,index):
    width,depth,tone,style=CLINICS[index]
    m,c=(1,(.572,.337,.203)) if style==2 else (51,LINEN)
    shell(where,width,depth,c,m,tone,2.81,False,style%2)
    a=width*.5
    g,b=Mesh(),Mesh()
    if style==2:
        pitched(g,b,0,depth*.5,H+.12,width+1.02,depth+1.42,2.,c,5,tone,3.52)
    else:
        parapet(g,LINEN,0,depth*.5,H,width+.34,depth+.34,.655)
        for j in range(2):
            fan(b,-a+1.52+j*1.39,depth-1.691,H+.471)
        cap(g,51,c,a*.479,depth*.71,H,4.39,3.8,1.62 if style==3 else .631)
        cap(g,9,tone,a*.479,depth*.71,H+(1.62 if style==3 else .631),4.59,4.05,.119)
    # Independently framed ambulance bay at the emergency station.
    length=5.67 if index==16 else (2.714 if style in (0,3) else 1.894)
    w=6.175 if index!=16 else 8.184
    cap(g,59,tone,0,-length*.5,3.143,w,length+.43,.286)
    cap(g,0,TILE,0,-length*.5,3.415,w+.14,length+.56,.109)
    cap(g,22,STONE,0,-length*.5,-.094,w+.62,length+.74,.152)
    for s in (-1,1):
        x=s*(w*.5-.32)
        cap(g,51,c,x,-length+.21,0,.32,.394,3.173)
        cap(g,0,STONE,x,-length+.21,0,.473,.52,.618)
        light(b,s*1.68,-1.251,3.07,.871)
        where.nav(x,-length+.21,1.,1.)
        # Low wards on the sides, benches between the doors and partitions.
        box(g,51,CREAM,s*3.47,depth*.635,1.54,.149,depth*.68,3.)
        for y in (depth*.388,depth*.77):
            x=s*(a+3.47)*.5
            cap(g,9,ZINC,x,y,.44,1.004,2.127,.162)
            cap(g,20,LINEN,x,y,.601,1.024,2.113,.19)
            cap(b,20,WHITE,x,y+.76,.791,.792,.461,.131)
            cap(b,59,tone,x,y-.337,.794,1.058,1.24,.097)
            for j in (-1,1):
                box(b,9,IRON,x,y+j*1.014,.558,.936,.082,1.084)
                box(b,9,ZINC,x,y+j*1.014,1.089,1.096,.126,.071)
        bench(where.sub(s*2.784,3.642,.061,-s*pi*.5),2.6)
    # Wayfinding logo is modelled, with deep shadow at the face.
    x=a-1.542 if style in (1,2) else -a+1.51
    cap(g,59,tone,x,.295,.07,1.913,1.398,5.221)
    for w0,h0 in ((.42,1.219),(1.219,.42)):box(b,59,WHITE,x,-.47,4.189,w0,.175,h0)
    branding(where,g,b,title,min(5.396,w-.84),3.563,-length-.244)
    desk(g,b,0,depth*.685,4.449,tone)
    where.scene.atlas.label(b,'挂号   ·   咨询',(0,depth*.685-.454,.576),3.232,.589,'#14423d')
    for j in range(4):
        box(g,9,LINEN,-2.213+1.478*j,depth-.491,1.221,1.46,.693,2.33)
        for k in range(4):
            cap(b,9,ZINC,-2.213+1.478*j,depth-.854,.37+k*.485,1.442,.06,.054)
            for n in range(6):
                cap(b,59,[JADE,CREAM,LINEN,RED][(j+k+n)%4],-2.784+j*1.478+n*.225,depth-.879,.422+k*.485,.138,.099,.217)
    where.put(g,solid=True);where.put(b,kind=1)
    if index!=16:
        for s in (-1,1):plantbed(where.sub(s*(a-.747),-3.126,0,pi*.5),3.682,4.172,index+s)
    where.scene.stats['health']+=1


def brigade(site,title,index):
    hand,high,caproof=BRIGADES[index]
    g,b=Mesh(),Mesh()
    c=(.484,.153,.085) if caproof else (.651,.613,.493)
    m=1 if caproof else 51
    u=hand*5.588
    opposite=-hand*5.424
    # Open central watch room and glazed garage doors, one raised.
    cap(g,0,TILE,0,6.38,-.151,17.83,13.3,.228)
    cap(g,0,STONE,0,6.38,high,18.22,13.58,.268)
    for s in (-1,1):
        for x in (2.406,8.665):
            box(g,m,c,x*s,6.494,high*.5,.321,13.21,high)
        center=s*5.529
        wall(g,m,c,center-3.086,center+3.086,0,3.984,high-3.984)
        for t in (-1,1):
            box(g,59,RED,center+2.781*t,-.062,2.054,.642,.48,4.116)
            for j in range(4):box(b,59,CREAM,center+2.781*t,-.323,.316+j*.287,.619,.062,.112)
        reach=8 if s==hand else 2
        for j in range(reach):
            z=3.726-.463*j
            box(g,19 if j in (3,4) else 59,GLASS if j in (3,4) else RED,center,-.014,z,4.982,.113,.461)
            box(b,9,IRON,center,-.081,z-.203,4.989,.052,.039)
            if j in (3,4):
                for a in range(-2,3):box(b,9,IRON,center+a*.955,-.063,z,.054,.113,.448)
        # Appliance bays and turnout clothing lockers.
        for j in range(8):
            y=3.338+j*.842
            box(g,9,IRON,7.97*s,y,1.181,.917,.794,2.334)
            box(b,59,RED,7.49*s,y,1.18,.058,.716,2.213)
            for k in range(4):box(b,9,IRON,7.452*s,y,1.687+k*.087,.024,.416,.029)
        for y in (2.433,6.324,10.186):light(b,center,y,high-.077,2.37)
        for t in (-1,1):patch(b,59,(.658,.452,.097),center+t*2.09,2.068,.097,16.31,.084)
        site.nav(center,0,4.937,1.01,0)
        if s!=hand:site.nav(center,1.743,4.652,8.,3)
        tube(b,9,(.348,.264,.105),(1.868*s,9.,.07),(1.868*s,9.,high),.091,12)
    wall(g,m,c,-8.774,8.774,13.016,0,high)
    wall(g,51,LINEN,-2.418,2.418,0,2.745,high-2.711)
    for s in (-1,1):box(g,59,RED,1.907*s,0,1.361,.932,.3,2.746)
    cap(g,59,RED,0,-.719,3.101,5.24,1.958,.238)
    branding(site,g,b,title,4.952,4.028,-.26,'#922d1e')
    desk(g,b,0,6.91,3.605,RED)
    # Drying and observation tower, with gallery, emergency beacon, antenna.
    height=11.261+index%5*.817
    cap(g,1,c,u,10.24,high+.268,4.58,4.97,height-high-.268)
    for z in np.arange(high+1.45,height-.488,2.361):
        for a in (-1,1):
            box(b,11,GLASS,u+a*.788,7.725,z,1.082,.13,1.461)
            box(b,9,IRON,u+a*.788,7.649,z,.062,.089,1.471)
            box(b,11,GLASS,u+a*2.316,10.24,z,.118,2.642,1.504)
        cap(g,59,RED,u,10.24,z-.907,4.821,5.198,.173)
    cap(g,0,TILE,u,10.24,height,5.332,5.811,.287)
    if caproof:
        pitched(g,b,u,10.24,height+.389,5.683,6.1,1.283,c,55,RED,2.057)
    else:parapet(g,RED,u,10.24,height+.287,5.321,5.8,.519)
    tube(b,9,IRON,(u,10.24,height),(u,10.24,height+4.214),.063,8,.035)
    box(b,12,(.53,.029,.019),u,10.24,height+4.315,.146,.151,.2)
    for j in range(3):fan(b,opposite-1.41+1.412*j,10.34,high+.73)
    site.put(g,solid=True);site.put(b,kind=1)
    site.block(0,6.445,17.74,13.272,high+.38)
    site.nav(0,2.58,2.58,6.78,3)
    site.nav(opposite,4.,4.32,9.63,3)
    site.scene.points.append(('车库',site.xy(opposite,3)))
    site.scene.stats['fire']+=1


def hall(where,title,index):
    width,depth,kind,style=HALLS[index]
    a=width*.5
    timber=style==1
    m=1 if style in (1,2) else 0
    c=(.422,.264,.175) if style else (.61,.576,.511)
    accent=TEAK if timber else (.12,.136,.127)
    shell(where,width,depth,c,m,accent,3.516,True,False)
    g,b=Mesh(),Mesh()
    if style==1:
        pitched(g,b,0,depth*.5,H+.214,width+1.537,depth+1.472,3.411,c,5,(.125,.104,.087),2.12)
        for x in np.linspace(-a,a,7):
            if abs(x)<1.7:continue
            box(g,4,TEAK,x,-1.993,1.836,.266,.313,3.672)
            box(g,0,STONE,x,-1.993,.327,.429,.472,.654)
            g.beam(4,WOOD,(x,-1.993,2.73),(x+.611,-1.993,3.424),.164,.196)
            g.beam(4,WOOD,(x,-1.993,2.73),(x-.611,-1.993,3.424),.164,.196)
        cap(g,4,TEAK,0,-1.127,3.423,width+1.73,2.616,.252)
        pitched(g,b,0,-1.127,3.679,width+1.73,2.843,.749,c,5,ASH,1.263)
        branding(where,g,b,title,4.238,3.392,-2.521,'#533120')
    elif kind=='harbour':
        for j in range(3):
            x=(j-1)*width/3.
            pitched(g,b,x,depth*.5,3.703,width/3.+.066,depth+.71,2.782,c,55,ZINC,0.,False)
            box(g,59,IRON,x,-.421,4.74,2.087,.228,1.526)
            for k in range(5):box(b,11,GLASS,x+(k-2)*.383,-.568,4.739,.323,.074,1.347)
        cap(g,9,IRON,0,-1.42,3.049,9.382,3.192,.194)
        for s in (-1,1):
            tube(g,9,IRON,(s*4.31,-2.74,.07),(s*3.66,-2.74,3.09),.128,10)
        branding(where,g,b,title,5.432,3.462,-3.078)
    else:
        parapet(g,c,0,depth*.5,H,width+.29,depth+.29,.887)
        # A full height clerestory, or a town square portico.
        high=2.261 if index==9 else 1.466
        cap(g,11,GLASS,0,depth*.52,H+.06,width*.76,depth*.672,high)
        cap(g,0,TILE,0,depth*.52,H+high,width*.804,depth*.718,.303)
        for x in np.linspace(-width*.37,width*.37,15):
            box(g,9,IRON,x,depth*.182,H+.5*high,.124,.133,high)
        for j in range(6 if style==0 else 4):
            x=(1.-2.*j/(5 if style==0 else 3))*(a-.59)
            if abs(x)<2.19:x=np.sign(x)*2.19
            cap(g,0,STONE,x,-2.11,.017,.777,.777,.482)
            if style==0:
                tube(g,0,CREAM,(x,-2.11,.476),(x,-2.11,4.129),.303,12,.239)
                cap(g,0,CREAM,x,-2.11,3.992,.79,.79,.193)
            else:
                box(g,4,TEAK,x,-2.11,1.981,.259,.388,3.967)
        cap(g,0,c,0,-1.315,3.979,width+.27,2.982,.613)
        cap(g,59,accent,0,-1.315,4.592,width+.52,3.211,.15)
        if index==9:pitched(g,b,0,-1.283,4.742,width+.522,3.324,1.542,c,5,ASH,0.,False)
        branding(where,g,b,title,5.21,4.139,-2.87)
        if style==2:
            for j in range(12):
                for s in (-1,1):box(b,4,TEAK,s*(a-.38),-.339+j*.864,2.247,.637,.184,4.43)
    for s in (-1,1):
        light(b,s*2.947,-1.264,3.012 if kind=='harbour' else (3.362 if timber else 3.916),.803)
        plantbed(where.sub(s*6.263,-5.451),4.234,4.64 if style==2 else 0,index+s)
    if kind in ('town','market'):
        desk(g,b,0,7.62,9.812,accent)
        for j in range(3):
            u=(j-1)*3.23
            box(g,4,TEAK,u,depth-.467,1.326,2.83,.616,2.65)
            for k in range(6):
                box(b,6,WOOD,u,depth-.803,.23+k*.412,2.71,.124,.061)
                for l in range(8):
                    cap(b,59,[CREAM,TEAK,RED,JADE,TILE][(l+k)%5],u+(l-3.5)*.335,depth-.835,.261+k*.412,.312,.217,.26)
        for s in (-1,1):
            for j in range(3):bench(where.sub(s*4.492,1.782+j*1.591,.061,pi),3.38)
    else:
        for s in (-1,1):
            if kind=='reading':
                fit=commons(5.634,True)
                wing=where.sub(s*4.749,2.38,.061)
                wing.put(fit[0],solid=True)
                wing.put(fit[1],kind=3)
            else:
                # Plinths and framed reliefs in the galleries.
                for j in range(3):
                    u=s*(a*.58)
                    v=2.386+j*3.713
                    cap(g,0,STONE,u,v,.069,2.33,1.21,.894)
                    box(b,19,GLASS,u,v,1.468,2.224,1.133,.996)
                    for k in (-1,0,1):
                        x=u+k*.605
                        tube(b,5,(.284,.118,.058),(x,v,.966),(x,v,1.245),.139,12,.212)
                        tube(b,5,(.284,.118,.058),(x,v,1.24),(x,v,1.472+.142*k),.212,12,.075)
                        tube(b,5,(.284,.118,.058),(x,v,1.471+.142*k),(x,v,1.537+.142*k),.098,12)
                    box(b,4,TEAK,s*(a-.192),v,1.861,.184,2.542,1.783)
                    box(b,59,CREAM,s*(a-.316),v,1.861,.092,2.314,1.573)
                bench(where.sub(s*2.176,7.111,.061,s*pi/2),2.4)
        desk(g,b,0,depth-2.183,4.76,JADE)
    where.put(g,solid=True);where.put(b,kind=1)
    where.scene.stats['halls']+=1

def infill(plan):
    for selection,fn in ((CLINICS,clinic),(BRIGADES,brigade),(HALLS,hall)):
        for i in sorted(selection):
            title,s=plan.sites[i]
            base(s,-10.,10.,-8.1,19.5,60 if i in BRIGADES else 52)
            fn(s,title,i)
            if i not in BRIGADES:
                for j in (-1,1):
                    plantbed(s.sub(j*6.461,17.241),4.472,5.53+.45*j,i+j)
            plan.stats['civic']+=1

