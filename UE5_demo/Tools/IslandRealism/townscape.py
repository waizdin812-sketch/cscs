"""Aerial views of the same blocks as the street meshes.

Read the individual wall matrices. A far roof belongs to a 14 m bay,
not to the rectangle of the whole building. Courts and alleys stay open.
No collision, traffic or query surfaces are in this layer.
"""
from functools import lru_cache
from collections import defaultdict
from math import pi,atan2,hypot
import numpy as np
from region import Local,height,union,crc
from citywork import Mesh,cap,box
from interchange import tint
import envelopes

WINDOW=(.075,.121,.134)
SHALE=(.188,.193,.201)
PLASTER=(.496,.463,.386)
TERRA=(.339,.132,.062)
SHEET=(.138,.207,.232)
ROOFS=(SHALE,TERRA,SHEET,(.214,.127,.083),(.312,.315,.298),(.197,.169,.143),(.25,.29,.26))

def row(g,x,y,z,w,d,h,tone):
    # A single finish allows the distant skyline to batch by neighbourhood.
    # Inset these shells so they never poke through the live facade at
    # the edge of a 32 m stream page.
    cap(g,51,tone,x,y,z,w,d,h)

@lru_cache(maxsize=384)
def mass(w,d,h,k,shape,stories):
    g=Mesh()
    _,wall,spandrel,trim=envelopes.SYSTEMS[k]
    half_w=w*.5;half_d=d*.5
    roof=ROOFS[(k+int(h))%len(ROOFS)] if shape in ('farm','home') else tint(SHALE,.83+.069*(k%5))
    row(g,.0,.0,-.916,w,d,h+.896,tint(wall,.86))
    if shape in ('farm','home'):
        rise=1.548 if shape=='farm' else 1.173
        for a in (-1,1):
            g.face(51,roof,[(-half_w,a*half_d,h),(half_w,a*half_d,h),(half_w,.0,h+rise),(-half_w,.0,h+rise)],
                   normal=(.0,a*.32,1.))
            g.face(51,wall,[(a*half_w,-half_d,h-.03),(a*half_w,half_d,h-.03),(a*half_w,.0,h+rise)],normal=(a,.0,.0))
    else:
        row(g,.0,.0,h-.16,w+.134,d+.134,.241,roof)
        if h>9.:
            row(g,w*.211,d*.203,h,.2*w,.24*d,.571,tint(roof,1.268))
            row(g,-w*.192,-d*.16,h,.27*w,.19*d,.858,tint(roof,1.497))
    # Four bands of glazing per facade. Merge at distance to avoid
    # flickering mullions. Interiors stay out of the far layer.
    for side in (-1,1):
        tone=tint(WINDOW,1.068+.083*k)
        for j in range(stories):
            z0=h*(j+.271)/stories
            z1=h*(j+.738)/stories
            for wx,wy,face in [(w*.439,half_d+.026,0),(d*.439,half_w+.026,1)]:
                if not face:
                    points=[(-wx,side*wy,z0),(wx,side*wy,z0),(wx,side*wy,z1),(-wx,side*wy,z1)]
                    normal=(.0,side,.0)
                else:
                    points=[(side*wy,-wx,z0),(side*wy,wx,z0),(side*wy,wx,z1),(side*wy,-wx,z1)]
                    normal=(side,.0,.0)
                g.face(51,tone,points,normal=normal)
        if stories>2:
            for x in (-.311*w,-.093*w,.093*w,.311*w):
                row(g,x,side*(half_d+.052),.0,.419,.074,h-.3,tint(trim,.718))
                row(g,side*(half_w+.052),x*d/w,.0,.074,.419,h-.3,tint(trim,.718))
    return g

def highrise(p):
    merged=defaultdict(int)
    for mask,layout in ((1,'Union'),(2,'Survey'),(4,'Classic')):
        if mask==1:models,pages=p.models,p.pages
        else:_,models,pages,_,_=union.scene(p.data,layout)
        faces=envelopes.survey(models,pages)
        towers=defaultdict(list)
        for start,r in faces.items():
            tr=np.frombuffer(start,'<f4')
            x,y=tr[[3,11]]+7.*tr[[2,10]]
            key=tuple(np.round(np.array([x,y])*2).astype(int))
            towers[key].append((tr[7],x,y,atan2(-tr[2],tr[10]),r[0]))
        for group in towers.values():
            z,x,y,a,k=min(group)
            levels=round((max(group)[0]-z)/3.8)+1
            merged[(round(x,2),round(y,2),round(z,2),round(a%(pi*.5),4),k,levels)]|=mask
        p.stats['sky_urban_'+layout]=len(towers)
        del models,pages,faces
    for (x,y,z,a,k,levels),mask in merged.items():
        t=Local(p,(x,y,z),a)
        t.put(mass(13.692,13.692,round(levels*3.8-.13,2),k,'flat',levels),22,detail=mask)
    p.stats['sky_urban']=len(merged)

def villages(p):
    # Survey and Classic share the household locations. The visible roof
    # is taken from each actual house, including plots with family shops.
    merged=defaultdict(int)
    for mask,layout in ((1,'Union'),(2,'Survey'),(4,'Classic')):
        with (p.out.parent/(layout+'.tsv')).open(encoding='utf8') as f:
            count=0
            for line in f:
                category,hand,trade,plan,pattern,x,y,z,co,si=line.rstrip().split('\t')
                angle=atan2(float(si),float(co))
                merged[(category,int(pattern)%7,float(x),float(y),float(z),angle)]|=mask
                count+=1
            p.stats['sky_rural_'+layout]=count
    for (typ,k,x,y,z,angle),mask in merged.items():
        home=typ in ('home','farm')
        w=8.521 if typ=='farm' else 7.913 if home else 8.713
        u=Local(p,(x,y,z),angle)
        u.put(mass(w,7.71,3.073 if home else 3.558,k,typ,1),22,detail=mask)
    p.stats['sky_rural']=len(merged)

def skyline(p):
    highrise(p)
    villages(p)
    # In a full build the civic districts carry their own roofs and
    # massing, including their open courts and service yards.
    if p.stats['aerial_records']:
        print('distant buildings',[(key,val)for key,val in p.stats.items()if key.startswith('sky_')])
        return
    for j,block in enumerate(p.blocks):
        h=block[0]*.01
        if h<2.437:continue
        xy=block[1:].reshape(4,2)*.01
        mid=xy.mean(0)
        x,y=mid
        u=xy[1]-xy[0];v=xy[2]-xy[1]
        w,d=np.linalg.norm(u),np.linalg.norm(v)
        if max(w,d)>144. or min(w,d)<4.127:continue
        z=height(p.h,mid[None,:])[0]
        if z<.712:continue
        a=atan2(u[1],u[0])
        t=Local(p,(x,y,z),a)
        k=crc(np.rint(mid*2.).astype('<i4'))%7
        t.put(mass(round(w-.814,1),round(d-.814,1),round(h-.4,1),k,'civic',max(1,round(h/3.883))),22)
        p.stats['sky_civic']+=1
    print('distant buildings',[(key,val)for key,val in p.stats.items()if key.startswith('sky_')])
