"""Daily life at the village counter, table and front walk.

Coordinates are metres in the very same frame as the open porch. Positions
are tied to equipment and a plot index, never a city address or a quest ID.
"""
import csv,struct,math
from collections import Counter

# The clear patch is between the last product tray and the card reader.
# Work heights are shared with the fitted standing animation.
TILL=(.504,.998,1.043)
BENCH=(1.766,3.126,1.043)
KITCHEN=(1.024,3.121,1.04)
def register(r,key):
    """Open receipt book, bound edge, carbon copy and a weighted ticket clip."""
    from fittings import Paper,Teal,Ink,Steel,Oak
    from ergonomics import tube
    x,y,z=key
    sign=-1. if key==TILL else 1.
    place=r.at(x,y,0. if sign>0 else math.pi,z=z)
    b=place.close
    b.box(4,Teal,(0,0,.004),(.327,.232,.007),omit=(-3,))
    for s in (-1,1):
        b.box(22,Paper,(s*.079,0,.011),(.154,.222,.008),omit=(-3,))
        b.box(22,(.643,.762,.814),(s*.079,.076,.016),(.134,.019,.002),omit=(-3,))
        for j in range(5):
            b.box(23,Ink,(s*.079,.041-j*.019,.016),(.129-.023*(j%3),.0012,.001),omit=(-3,))
    tube(b,9,Steel,(-.077,.089,.019),(-.077,.119,.019),.004,6)
    tube(b,4,Oak,(.171,-.081,.005),(.183,.062,.005),.0048,6)
    tube(b,20,Ink,(.183,.062,.005),(.184,.078,.005),.003,6)
    b.box(9,Steel,(0,0,.017),(.006,.224,.006),omit=(-3,))

def place(people,index,town,style,trade,hand,plan,pose,front):
    x,y,z=map(float,pose[[3,11,7]])
    c,s=map(float,pose[[0,8]])
    def at(u,v):
        return x+u*c-v*s,y+u*s+v*c
    def add(role,assignment,activity,kind,cut,shift,u,v,du,dv):
        a,b=at(u,v)
        aa,bb=at(u+du,v+dv)
        facing=math.degrees(math.atan2(bb-b,aa-a))
        assert math.hypot(u-front,v+4.)>1.84
        people.append((index,town,assignment,activity,kind,cut,shift,role,a,b,z,aa,bb,facing,*at(front,-4.)))
    # Different jobs start and finish at different hours. A hall has
    # someone accepting deliveries in the morning, a tea room stays open late.
    model=(town+plan+(1 if hand>0 else 0))%3
    if style in ('market','shop'):
        shift=1 if trade in (0,1,2,4) else 3 if trade in (5,6) else 0
        add(2 if trade in (0,1,4,6) else 1 if trade==2 else 5,
            trade,14,model,2 if trade in (1,3,4,6,7) else 1,shift,TILL[0],TILL[1]+.469,0.,-.31)
        # The inquiring visitor approaches on the product side, leaving the
        # right stair and the route across the shop unobstructed.
        add(1,8,-1,(model+1)%3,1 if model else 0,0,-2.741,-.226,1.373,0.)
        if style=='market' and trade not in (2,3):
            add(1,9,-1,(model+2)%3,1,1,3.456,-1.713,0.,2.683)
    elif style=='farm':
        add(1,10,14,model,2,0,hand*BENCH[0],BENCH[1]-.469,0.,.32)
    else:
        add(1,11,15,model,1 if plan%2 else 2,4,hand*KITCHEN[0],KITCHEN[1]-.469,0.,.29)

def bake(out,people,count):
    with (out/'Neighbours.bin').open('wb') as f:
        f.write(struct.pack('<3i',13245,count,len(people)))
        for row in people:
            i,town,assignment,activity,model,cut,shift,role,*v=row
            f.write(struct.pack('<8i8f',i,town,assignment,activity,model,cut,shift,role,*(100*k if j!=5 else k for j,k in enumerate(v))))
    with (out/'neighbours.tsv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter='\t')
        w.writerow('plot village work clip model outfit shift role x y z to_x to_y heading sill_x sill_y'.split())
        w.writerows(people)
    print('market and home posts',len(people),'lots',len(set(k[0] for k in people)),Counter(k[2] for k in people))
    assert set(k[0] for k in people)==set(range(count))

def prepare(r):
    """Washing and sorting at the back bench. Leave a clear patch below the hands."""
    from fittings import Clay,Oak,Bone,Teal,lathe,Steel
    from ergonomics import tube
    x,y,z=KITCHEN
    b=r.close
    b.box(6,Oak,(x,y,z+.015),(.443,.313,.03),omit=(-3,))
    lathe(b,22,Bone,(x+.352,y+.054,z),[(.068,0),(.084,.012),(.135,.088),(.131,.092),(.084,.04),(0,.041)],14)
    lathe(b,22,Clay,(x-.369,y+.053,z),[(.075,0),(.112,.048),(.142,.115),(.137,.122),(.121,.113),(.072,.044),(0,.038)],14)
    for i in range(6):
        stem=x-.12+.013*i
        tube(b,23,(.236,.338,.114),(stem,y-.054+i*.018,z+.038),(stem+.153,y-.076+i*.023,z+.043),.007,6)
    tube(b,9,Steel,(x+.182,y-.103,z+.036),(x+.168,y+.063,z+.036),.006,6)
    lathe(b,22,Teal,(x-.348,y+.047,z+.044),[(.071,0),(.104,.077),(0,.068)],10)
