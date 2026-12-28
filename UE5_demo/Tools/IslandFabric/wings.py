"""Functions of compact adjoining rooms. The stair corridor is at local Y -3.57."""
from workrooms import *
from public_rooms import triage,mail,dining
from apartments import opening,partition
from offices import guest_seat,copier
from service_bays import bedside,examination
from ergonomics import computer,worktop,island_table,task_seat,Denim,Graphite

def place(r,name,side):
    g,d=r.fixed,r.close
    if name in ('security','nurse','client'):
        welcome(r.at(0,-.239),name=='nurse')
        if name=='security':
            mail(r.at(1.76,3.931,-pi/2))
            shelf(r.at(-1.67,4.336,pi/2),2.322,2.23,'archive')
        elif name=='nurse':
            triage(r.at(-.246,4.638))
        else:
            sofa(r.at(.0,5.46),Felt)
            table(r.at(-.09,4.339),1.362,.741,.409,Oak)
            book(d,-.092,4.273,.416)
    elif name=='pharmacy':
        for s in (-1,1):shelf(r.at(1.76*s,4.073,-s*pi/2),3.925,2.292,'store')
        cupboard(r.at(0,-.549),3.029,.752,1.019,5,Teal,True)
        computer(r.at(-.514,-.529,pi),1.036,4)
        shelf(r.at(0,6.077),2.77,2.213,'store')
    elif name in ('ward','triage'):
        if name=='ward':
            for bay in (r.at(-.293,-.007),r.at(.297,4.196,pi)):
                triage(bay)
                bedside(bay)
        else:
            examination(r)
            cupboard(r.at(.184,5.719),3.279,.639,.77,5,Bone,opening=(-.976,-.041,.597,.421))
            sink(r.at(-.792,5.717,z=.776))
            table(r.at(.806,3.461),2.088,.76,.774,Oak,True)
            computer(r.at(.708,3.485,pi),.781,4)
            spun_chair(r.at(.571,4.288,pi),Teal)
    elif name in ('brief','mission','training','lounge'):
        if name=='lounge':lounge(r)
        else:meeting(r.at(0,.18),False)
        partition(r,-.41,2.313,3.45,2.855,.148)
        g.box(20,Graphite,(-.401,2.196,1.716),(2.263,.102,1.341))
        screen_insert(r.at(-.401,2.139),1.716,2.147,1.211,
                      2 if name=='brief' else 10 if name=='mission' else 8)
        if name=='mission':
            island_table(r.at(-.106,4.356,pi/2),1,True)
        elif name=='training':
            for s in (-1,1):
                table(r.at(0,4.327+s*.784),2.339,.582,.742,Ash)
                for x in (-.54,.54):guest_seat(r.at(x,4.327+s*.784+.601,pi))
        else:shelf(r.at(0,5.776),3.664,2.145,'book' if name=='lounge' else 'archive')
    elif name in ('radar','radio','shift','equipment','files','draft','quiet','study'):
        # A normally-open door to the back room. Wall returns terminate at
        # the structural stair spine, avoiding both landings.
        opening(r,0,2.254,-2.168,2.168,.766*side,1.373,h=3.609)
        if name in ('radar','radio'):
            island_table(r.at(0,-.132),2 if name=='radar' else 1,True)
            g.box(20,Graphite,(-.602*side,2.115,1.932),(1.986,.121,1.321))
            screen_insert(r.at(-.602*side,2.048),1.922,1.879,1.153,14 if name=='radio' else 10)
            for sign in [-1,1]:
                shelf(r.at(1.728*sign,4.797,-sign*pi/2),2.331,1.948,'archive')
        elif name in ('draft','study'):
            h=worktop(r.at(.0,.587),1.744)
            computer(r.at(.0,.587),h,8 if name=='draft' else 7,name=='draft')
            task_seat(r.at(-.012,-.076).post('drawing' if name=='draft' else 'mouse'),Denim,True)
            shelf(r.at(1.58,.227,-pi/2),2.561,2.12,'book')
            copier(r.at(.0,4.593))
        elif name=='quiet':
            for x in [-.934,.934]:
                table(r.at(x,.227),1.451,.716,.742,Ash)
                guest_seat(r.at(x,-.491).post('read',1))
                book(d,x,.118,.747,Teal)
                tasklight(d,x+.424,.431,.741,Teal)
            shelf(r.at(-1.637,4.738,pi/2),2.685,2.334,'book')
            sofa(r.at(.375,5.663),Clay,2.146)
        elif name=='shift':
            sofa(r.at(-1.38,-.013,pi/2),Denim,2.709)
            table(r.at(-.222,-.14,pi/2),1.362,.736,.387,Ash)
            bed(r.at(-.577,5.224),1.46,Felt)
            cupboard(r.at(1.496,5.043,-pi/2),1.884,.521,2.164,3,Oak)
        else:
            for sign in (-1,1):
                shelf(r.at(1.713*sign,.107,-sign*pi/2),3.064,2.221,'store' if name=='equipment' else 'archive')
            if name=='equipment':copier(r.at(0,4.921))
            else:
                table(r.at(0,4.643),2.575,.787,.771,Oak)
                for x in (-.684,.683):
                    guest_seat(r.at(x,3.874).post('read',1))
                    book(d,x,4.499,.775,Teal)
    elif name in ('tea','diner'):
        dining(r.at(0,.122),name=='diner')
        kitchen(r.at(-.349,5.714))
        if name=='tea':shelf(r.at(1.486,5.687),.833,1.987,'tea')
    else:raise ValueError(name)
    ceiling(d,3.589)
    if name not in ('ward','study','draft','equipment'):
        ceiling(d,3.527,0,4.241)
    return r
