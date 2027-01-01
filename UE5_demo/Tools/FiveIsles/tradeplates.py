"""Directory panels, lamps and projecting trade emblems for side streets.
A branch never borrows a sign slot from a seafront business. The same
sign follows its workshop through the lobby up to the workshop door.
"""
from forms import *
from streettools import NAMES,tenants

# These cells are reserved in the shared 8 x 64 atlas. Keep the ordering
# stable even if more trades are added. register.textimage rejects aliases.
CELLS=(67,68,69,70,72,73,74,*range(76,100),299,317,320,*range(321,330),*range(334,342))
TRADES={
    'bench':('日晷','钟轮','金摆','2a3b49','fff2b8'),
    'optic':('初光','视界','清瞳','d7ecd7','193941'),
    'press':('页岩','折纸','雪松','833a2c','ffe5bf'),
    'stitch':('素绸','斜纹','三寸布','542638','f8d5a7'),
    'camera':('银片','光圈','棱镜','282527','f1bf69'),
    'jewels':('白星','绀青','冠冕','243832','ffe1ac'),
    'reader':('拾光','小楷','潮汐','eadab8','503b28'),
    'keys':('白键','春雨','序曲','241e22','f3ded4'),
    'sound':('回音','深蓝','耳蜗','493245','efc992'),
    'map':('经线','九州','地平','193d4d','d8d9b9'),
    'clay':('赤釉','陶谷','白砂','b9593e','fffbd4'),
    'orchid':('蕨谷','草木','青萤','2b503b','faf3c8'),
    'chart':('摆渡','七桅','艉灯','244669','d7ecf8'),
    'sail':('南风','风舵','扬帆','cfc3a1','1e394e'),
    'motor':('迅驰','飞鱼','远洋','a93c2b','fff4db'),
    'mill':('熔泉','精锻','石钳','33393e','f6c57a'),
    'dispatch':('蓝鲸','顺风','海岸','e1ac46','212934'),
}
assert len(CELLS)==len(set(CELLS))==len(TRADES)*3 and TRADES.keys()==NAMES.keys()

def business(spec,side,level):
    role=tenants(spec.code,spec.key,level)[int(side>0)]
    trade=TRADES[role]
    n=tuple(TRADES).index(role)
    variant=(spec.code//3+level*7+side*11+spec.bias//17)%3
    bg,fg=trade[3:]
    if variant==1:fg,bg=bg,fg
    if variant==2:
        bg='24343d' if role in ('motor','press','dispatch','optic','reader','orchid','sail') else '603e31'
        fg='f3dfb8'
    return role,CELLS[n*3+variant],trade[variant]+NAMES[role],fg,bg,(n+variant*3)%8

def crest(role,fg,bg):
    # The drawing is visible edge-on to the shop, on both faces for
    # pedestrians arriving from either end of the arcade.
    a=Shape()
    c=srgb(fg);mat=srgb(bg)
    roundel=role in ('bench','map','sound','camera','optic','motor','jewels')
    if roundel:
        a.pole(-90,BRASS,(0,-.052,0),(0,.052,0),.351,n=22)
        a.pole(-92,mat,(0,-.066,0),(0,.066,0),.324,n=22)
    else:
        a.block(-90,BRASS,.0,.0,.0,.721,.103,.632)
        a.block(-92,mat,.0,.0,.0,.672,.133,.581)
    a.block(-90,BRONZE,0,0,.393,.087,.098,.246)
    a.block(-91,DARK,0,0,.507,.45,.092,.062)
    for zside in (-1.,1.):
        def line(x,z,u,v,r=.027):
            y=.077*zside
            a.strut(-90,c,(x,y,z),(u,y,v),r,.021)
        def loop(x,z,r,n=10):
            for j in range(n):
                u=j*2*pi/n;v=(j+1)*2*pi/n
                line(x+r*cos(u),z+r*sin(u),x+r*cos(v),z+r*sin(v))
        if role=='bench':
            for j in range(12):
                u=j*pi/6
                line(.205*cos(u),.205*sin(u),.272*cos(u),.272*sin(u))
            line(0,0,-.132,.125,.039);line(0,0,.167,.097)
        elif role=='optic':
            for s in (-1.,1.):loop(s*.131,0,.108)
            line(-.026,.031,.026,.031)
        elif role in ('sail','chart'):
            line(-.253,-.117,.251,-.117,.041)
            line(-.193,-.194,.163,-.194)
            line(-.12,-.079,-.053,.207);line(-.053,.207,.174,-.079)
            line(-.12,-.079,.174,-.079);line(-.053,.207,-.054,-.121)
        elif role in ('sound','keys'):
            for j,h in enumerate((.072,.141,.186,.105,.204,.136,.06)):
                x=(j-3)*.067
                line(x,-h,x,h,.038)
        elif role in ('press','reader'):
            for s in (-1.,1.):
                line(.224*s,-.109,.224*s,.182)
                for h in (-.171,.112,.037,-.041):
                    line(0,h,.224*s,h+.066)
            line(0,-.171,0,.112)
        elif role in ('jewels','map'):
            for s in (-1.,1.):
                line(.207*s,0,0,.212);line(.207*s,0,0,-.212)
                line(.207*s,0,0,0);line(0,0,0,s*.212)
        elif role in ('clay','orchid'):
            line(-.185,.029,.185,.029);line(-.115,-.198,.115,-.198)
            for s in (-1.,1.):line(s*.161,.029,s*.113,-.198)
            if role=='orchid':
                line(0,.03,0,.176)
                for s in (-1.,1.):line(0,.071,s*.115,.194,.047)
            else:line(-.14,.091,.14,.091)
        elif role in ('camera','motor','mill'):
            loop(0,0,.123)
            for j in range(8):
                u=j*pi/4;v=u+.304
                line(.15*cos(u),.15*sin(u),.248*cos(v),.248*sin(v),.048)
        elif role=='stitch':
            for s in (-1.,1.):
                loop(s*.099,-.139,.074)
                line(s*.064,-.097,-s*.139,.207,.034)
        else:
            for z in (-.14,.0,.14):line(-.253,z,.126,z)
            line(.03,.194,.245,0,.052);line(.245,0,.03,-.194,.052)
    return a

def front(b,spec):
    p=b.front
    covered=spec.job=='court' and spec.plan!='row'
    depth=-2.62 if covered else -.447
    width=min(4.768,max(3.09,b.width*.5-3.081))
    z=2.766 if covered else 2.681
    for side in (-1,1):
        role,cell,title,fg,bg,style=business(spec,side,0)
        x=side*(b.width*.25+1.017)
        p.sign(cell,title,'',x,depth,z,width,width/8,0.,fg=fg,bg=bg,motif=style)
        def mount():
            a=Shape()
            reach=.204 if covered else .423
            for vx in (-.347,.347):
                a.block(-91,DARK,vx*width,reach*.5,.046,.141,reach,.178)
            metal=BRASS if style%3==0 else BRONZE if style%3==1 else DARK
            a.block(-90,metal,0,-.096,width/16+.091,width+.303,.331,.061)
            a.block(-123,LAMP,0,-.166,width/16+.054,width-.072,.113,.017)
            a.block(-90,metal,0,-.03,-width/16-.069,width+.17,.123,.043)
            return a
        p.model(('tradebars',width,covered,style%3),mount,x,depth,z,.0,10,hard=False)
        # Keep over 2.14 m beneath projecting forgings. In an arcade the
        # nearest column lies at the shell end so the blade sits inboard.
        y=-1.089
        def brackets():
            a=Shape()
            a.block(-91,DARK,0,.477,3.008,.117,1.471,.085)
            a.strut(-91,BRONZE,(.0,.016,2.971),(.0,.904,2.651),.073,.085)
            return a
        end=side*(b.width*.5-1.111)
        # Project from the wall below any first storey lintel or rail.
        p.model(('bladefoot',),brackets,end,y,.0,.0,10,hard=False)
        p.model(('crest',cell),lambda:crest(role,fg,bg),end,y,2.505,pi*.5,10,hard=False)

def lobby(p,spec,side,level,core,entry):
    _,cell,title,fg,bg,style=business(spec,side,level)
    # Crossing the foyer, look towards the correct leaf on each side.
    p.sign(cell,title,'',side*(core-.147),entry,2.687,2.294,.29,-side*pi*.5,
           fg=fg,bg=bg,motif=style,indoor=True)
