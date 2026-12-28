"""Metal flat files and upright drawing bins for studios. Dimensions in metres."""
from workrooms import *
from ergonomics import Powder,Graphite,Alloy,tube

def flatfile(r):
    """The eight A1 drawers have separate faces and inset drawer pulls.
    Only the partly open one exposes a metal tray and a stack of vellum."""
    g,d=r.fixed,r.close
    g.box(20,Graphite,(-.291,0,.068),(1.337,.644,.136),omit=(-3,3))
    g.box(20,Alloy,(-.291,.043,.522),(1.429,.667,.804),omit=(-3,3))
    for x in (-.997,.415):g.box(20,Powder,(x,.008,.513),(.022,.741,.819))
    for k in range(8):
        z=.174+.099*k
        recess=.165 if k==6 else .0
        front=-.357-recess
        g.box(20,Powder,(-.291,front,z),(1.373,.036,.089))
        for x in (-.724,.142):
            d.box(20,Graphite,(x,front-.019,z),(.189,.008,.054))
            d.box(9,Alloy,(x,front-.029,z+.015),(.181,.025,.011))
        d.box(9,Alloy,(-.291,front-.024,z),(.168,.017,.048))
        d.box(22,Paper,(-.291,front-.034,z),(.143,.004,.035))
        if recess:
            g.box(20,Alloy,(-.291,(front-.254)*.5,z-.028),(1.345,.292,.028))
            g.box(22,Bone,(-.292,front+.295,z+.005),(1.199,.526,.039))
            for x in (-.963,.381):d.box(9,Alloy,(x,front+.115,z),(.012,.232,.078))
    g.box(6,Ash,(-.291,.013,.936),(1.449,.769,.039))
    d.box(22,Paper,(-.424,.01,.962),(.753,.52,.012))
    for x,y in ((-.126,.234),(.241,.241)):
        tube(d,4,Canvas,(x-.168,y,.995),(x+.167,y,.995),.032,10,False)
        tube(d,22,Paper,(x-.141,y,.995),(x+.149,y,.995),.043,10)
    g.box(20,Graphite,(.754,0,.043),(.53,.62,.082))
    for s in (-1,1):
        g.box(20,Powder,(.754+s*.257,0,.342),(.019,.614,.58))
        g.box(20,Powder,(.754,s*.302,.342),(.509,.015,.58))
    for i in range(3):d.box(20,Alloy,(.754,(i-1)*.151,.627),(.508,.014,.077))
    for i in range(9):
        x=.58+(i%3)*.163
        y=-.219+(i//3)*.151
        h=(1.027,1.283,.907,1.247,.964)[i%5]
        body=Canvas if i in (1,4,6) else Paper
        lathe(d,22,body,(x,y,.471),[(.056,0),(.056,h-.471),(.041,h-.471),(.041,h-.677)],10)
        lathe(d,23,Teal if i<4 else Clay,(x,y,h-.124),[(.058,0),(.058,.037)],10)
    r.at(-.236,-.884).post('file',1)
    ceiling(d,3.581,span=1.683)
