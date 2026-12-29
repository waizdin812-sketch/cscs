"""Coastal market halls, live/work rows, houses and farm stores."""
import struct,math
from collections import Counter
from mesh import *
from sites import height,cv2
from scipy.spatial import cKDTree

iron=(.102,.133,.143)
zinc=(.34,.38,.39)
cedar=(.42,.245,.118)
stone=(.72,.69,.62)
white=(.89,.865,.795)
slate=(.31,.36,.375)
glass=(.23,.35,.44)
def window(g,f,x,y,z,w,h,material,paint,base,top,along=0):
    # Opening between solid piers. Reveal dimensions include a 70 mm frame rebate.
    def member(mesh,m,c,u,v,b,a,d,t):
        mesh.box(m,c,(x+v,y+u,b) if along else (x+u,y+v,b),
                 (d,a,t) if along else (a,d,t))
    if z>base:member(g,material,paint,0,0,(base+z)/2,w,.31,z-base)
    if z+h<top:member(g,material,paint,0,0,(top+z+h)/2,w,.31,top-z-h)
    # Thin glass is one plane, avoiding coincident double refraction.
    pts=[(x,y+u,b) if along else (x+u,y,b) for u,b in [(-w/2,z),(w/2,z),(w/2,z+h),(-w/2,z+h)]]
    g.face(19,glass,pts)
    for a in (-1,1):
        member(f,20,iron,a*(w/2-.047),0,z+h/2,.094,.15,h)
        member(f,20,iron,0,0,z+h/2+a*(h/2-.042),w-.188,.15,.084)
    for j in range(1,math.ceil(w/1.05)):
        member(f,20,iron,-w/2+j*w/math.ceil(w/1.05),0,z+h/2,.055,.104,h-.168)
    member(f,20,iron,0,0,z+h*.76,w-.16,.086,.056)
    member(f,0,white,0,0,z-.047,w+.26,.53,.094)

def truss(g,f,w,d,eave,rise,mat,tone):
    for s in (-1,1):
        x=s*(w+.64);z=eave-.64*rise/w
        g.beam(5,slate,(x,0,z),(0,0,eave+rise),2*d+1.22,.156)
        f.box(4,cedar,(x,0,z-.105),(.12,2*d+1.22,.225))
        f.rail(9,zinc,[(x+s*.129,-d-.59,z-.11),(x+s*.129,d+.59,z-.11)],
               [(-.091,.046),(-.075,-.052),(0,-.08),(.075,-.052),(.091,.046)])
        for y in (-d-.52,d+.52):
            f.beam(4,cedar,(x,y,z-.11),(0,y,eave+rise-.11),.15,.175)
        for y in (-d,d):
            g.face(mat,tone,[(0,y,eave),(s*w,y,eave),(0,y,eave+rise)],normal=(0,y,0))
    f.box(9,zinc,(0,0,eave+rise+.06),(.24,2*d+1.29,.118))
def bench(f,x,y,z,length):
    for s in (-1,1):
        f.beam(20,iron,(x+s*length*.39,y-.23,z),(x+s*length*.39,y+.26,z+.92),.063,.07,(1,0,0))
        f.beam(20,iron,(x+s*length*.39,y+.22,z),(x+s*length*.39,y-.14,z+.395),.063,.075,(1,0,0))
        f.box(20,iron,(x+s*length*.39,y,z+.383),(.078,.51,.065))
    for k in range(4):
        f.box(6,cedar,(x,y-.18+.12*k,z+.44),(length,.11,.05))
    for k in range(2):
        f.box(6,cedar,(x,y+.14+k*.07,z+.66+k*.13),(length,.055,.115))
def counter(f,x,y,length):
    f.box(0,white,(x,y,1.005),(length,.79,.076))
    f.box(6,cedar,(x,y+.285,.536),(length-.08,.059,.863))
    for a in [-1,1]:
        f.box(6,cedar,(x+a*(length/2-.07),y,.488),(.064,.64,.976))
    f.box(20,iron,(x,y,.065),(length-.17,.5,.13))
    n=math.ceil(length/.64);width=(length-.215)/n
    for j in range(n):
        cx=x+(j-(n-1)/2)*width
        f.box(6,cedar,(cx,y-.308,.54),(width-.012,.042,.835))
        f.box(9,zinc,(cx+.16*width,y-.356,.827),(.195,.047,.029))
def house(style,hand,trade,plan,exterior=None):
    import craft
    import market,domestic
    g=Mesh();f=Mesh();fit=Mesh()
    hall=style=='market';store=style=='shop';farm=style=='farm'
    w=5.55 if hall else 5.1 if store else 4.55 if farm else 4.15
    d=4.;h=3.86 if hall else 3.38 if store else 3.12
    mat=1 if farm or store else 3
    tone=white if hall else (.91,.83,.71) if not farm else (.75,.67,.54)
    g.box(0,stone,(0,0,-.795),(2*w+.14,2*d+.14,1.56))
    floor=7 if hall or store else 0 if farm else 33
    center=0 if hall or farm else hand*.89
    g.box(floor,white if hall or store else (.746,.65,.519),(0,0,-.036),(w*2,d*2,.072),
          omit=(3,) if floor==33 else ())
    if floor==33:g.planks((.85,.758,.615),-w,w,-d,d,0,center,-.12*hand)
    half=2.1 if hall else 1.4 if farm else .86
    for s in (-1,1):
        # Interior wall stops at the return instead of running through the opposite slab.
        for a,b in [(-d+.155,-1.22),(1.22,d-.155)]:
            g.box(mat,tone,(s*(w-.155),(a+b)*.5,h/2),(.31,b-a,h))
        window(g,f,s*(w-.155),0,.92,2.44,1.66,mat,tone,0,h,1)
    g.box(mat,tone,(0,d,h/2),(w*2,.31,h))
    for a,b in [(-w,center-half),(center+half,w)]:
        frame=.39 if store or hall else .44+.05*(plan%5)
        for x in [a+frame/2,b-frame/2]:
            g.box(mat,tone,(x,-d,h/2),(frame,.31,h))
        low=.32 if store or hall else 1.
        window(g,f,(a+b)/2,-d,low,b-a-2*frame,2.67-low,mat,tone,0,h)
    # Open storefront under a structural lintel, with a recessed sliding shutter pocket.
    g.box(mat,tone,(center,-d,h/2+1.31),(2*half,.31,h-2.62))
    f.box(4,cedar,(center,-d,2.54),(half*2,.41,.17))
    for s in (-1,1):
        f.box(4,cedar,(center+s*(half-.058),-d,1.229),(.116,.39,2.458))
    if store:
        # Setback upper room over the shop. Its front edge is a usable rain canopy.
        from shopfront import upper as terraces
        domestic.upper(g,f,fit,w,h,hand)
        terraces(f,w,h,trade,hand)
        if trade!=7:domestic.awning(f,w,trade)
        market.board(f,trade,0,-5.534,h+.127,3.594)
        h2=h+3.05
        for s in (-1,1):
            g.box(3,white,(s*(w-.15),.71,h+1.525),(.3,6.29,3.05))
        g.box(3,white,(0,d,h+1.525),(2*w,.31,3.05))
        for j in range(3):
            x=(j-1)*2*w/3
            for s in (-1,1):
                g.box(3,white,(x+s*(w/6+.49),-2.59,h+1.525),(w/3-.98,.31,3.05))
            if j!=1:window(g,f,x,-2.59,h+.58,1.96,1.95,3,white,h,h2)
            else:
                g.box(3,white,(x,-2.59,h+2.79),(1.96,.31,.52))
                for s in (-1,1):
                    f.box(4,cedar,(x+s*.917,-2.59,h+1.265),(.126,.343,2.53))
                f.box(4,cedar,(0,-2.59,h+2.475),(1.717,.343,.111))
        g.box(0,stone,(0,.6,h2),(2*w+.47,7.31,.243))
        # Roof parapet and balcony with returns.
        for y,z in [(-2.925,h2),(-5.36,h)]:
            f.box(0,stone,(0,y,z+.33),(2*w+.22,.185,.55))
            f.box(9,zinc,(0,y,z+.62),(2*w+.26,.254,.049))
        for s in (-1,1):
            f.box(0,stone,(s*w,-4,h+.35),(.18,2.71,.56))
            f.box(0,stone,(s*w,.6,h2+.33),(.18,6.92,.55))
        for x in np.linspace(-w,w,11):f.box(20,iron,(x,-5.36,h+.834),(.05,.06,.42))
    else:
        rise=(2.95 if trade==3 else 1.9) if hall else 2.87 if farm else 2.24
        if hall:market.hall(g,f,fit,w,d,h,trade)
        elif exterior:exterior.roof(g,f,w,d,h,mat,tone)
        elif trade&2:rise=domestic.hipped(g,f,w,d,h,farm)
        else:rise=craft.roof(g,f,w,d,h,rise,mat,tone,plan)
        if not hall and not exterior:
            domestic.rainline(f,w,d,h,bool(trade&2),farm)
            if not farm:
                g.box(3,white,(0,0,h-.025),(w*2-.3,7.94,.07))
            bx=-hand*(w*.55)
            g.box(1,stone,(bx,2.58,h+rise*.41),(.76,.67,rise*.95))
            f.box(0,white,(bx,2.58,h+rise*.894),(.95,.86,.16))
            f.box(9,iron,(bx,2.58,h+rise*.96),(.44,.39,.29))
        elif hall:
            for y in [-3,0,3]:
                f.box(4,cedar,(0,y,h-.12),(2*w,.22,.28))
                if trade!=2:
                    for a in [-1,1]:
                        f.beam(4,cedar,(a*(w-.12),y,h-.05),(a if trade==1 else 0,y,h+(.965 if trade==1 else rise-.19)),.19,.22)
    # Posts sit on concrete feet clear of the threshold. Cottages get a narrower offset porch.
    radius=w-.38 if store or hall else 1.55+.22*(plan%4)
    at=0 if store or hall else center
    if exterior and not (store or hall):
        exterior.porch(g,f,at,radius,w)
    elif not store:
        g.beam(5,slate,(at,-4.04,3.028),(at,-5.789,2.727),2*radius+.78,.128,(1,0,0))
    ztop=h-.105 if store else 2.754
    f.box(4,cedar,(at,-5.34,ztop-.111),(2*radius+.34,.21,.222))
    for s in (-1,1):
        x=at+s*radius
        g.box(0,stone,(x,-5.34,-.428),(.39,.397,1.48))
        g.box(4,cedar,(x,-5.34,ztop/2+.03),(.192,.192,ztop-.49))
        f.beam(4,cedar,(x,-5.34,ztop-.76),(x-.54*s,-5.34,ztop-.17),.132,.141)
    if hall or store:
        counter(fit,-1,.78,4.87)
        if hall:bench(fit,2.89,2.55,0,2.8)
        else:market.stock(fit,trade)
        for x in (() if trade==2 else (-3.4,-1.8,-.2)):
            for a in (0,.79):fit.box(4,cedar,(x+a,3.421,1.21),(.064,.62,2.42))
            for z in (.15,.71,1.28,1.85,2.39):fit.box(6,cedar,(x+.395,3.421,z),(.74,.613,.051))
    else:
        if farm:counter(fit,hand*1.74,3.325,3.16)
        domestic.homestead(g,f,fit,w,h,hand,farm,bool(trade&1),plan)
    craft.equip(g,f,fit,style,plan,w,h,hand)
    return g,f,fit,w,center,half

def populate(pack,lots):
    lan=pack.data/'Lanwan'
    route=np.fromfile(lan/'Route.bin','u1').reshape(4096,4096)
    roof=np.fromfile(lan/'Navigator/Roof.bin','u1').reshape(route.shape)
    blocks=bytearray((lan/'Relief/Blocks.bin').read_bytes())
    old=struct.unpack_from('<i',blocks)[0]
    assert old==199,'use the pre-expansion navigation layers'
    towns=Counter(row[0] for row in lots)
    seen=Counter()
    clear=np.zeros_like(route)
    from grounds import Parcels
    ground=Parcels(pack,route,roof,clear)
    plans=[]
    import community
    neighbours=[]
    for index,row in enumerate(lots):
        j,x,y,z,c,s,dist,loop,arc,delta,grade=row
        origin=np.array([x,y])
        axis=np.array([c,s]);normal=np.array([-s,c])
        def point(u,v):return origin+u*axis+v*normal
        def polygon(u0,u1,v0,v1):
            return np.array([point(u,v) for u,v in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]])
        # Shop lots face the settlement centre. Grade and depth decide where lighter houses sit.
        rank=seen[j];seen[j]+=1
        style='market' if rank==0 else ('shop' if rank<towns[j]*.36 and delta<.42 else
                                      'farm' if dist>=15 or rank==towns[j]-1 else 'home')
        if towns[j]<=5:
            # Small road-end hamlets have a barn and cottages, not a full civic centre.
            style='farm' if rank==0 or dist>=16 else 'home'
        hand=1 if np.dot(axis,np.array(lots[index-rank][1:3])-origin)>0 else -1
        if style=='market':
            # Airport approach and interurban line, fish quays, forest mills, inland produce.
            trade=(2 if y>1800 and x>1400 else
                   1 if (1100<x<1500 and 800<y<1500) or z<7.05 else
                   3 if y>2200 and x<0 or z>10.7 else 0)
        elif style=='shop':
            trade=4 if rank==1 else 5 if rank==2 else 6 if rank==3 or hand<0 else 7
        else:
            # Hip roofs on the open, low-lying salt-air sites and on exposed ridges.
            trade=int(dist>=13 or delta>.27)+2*int(z<7.75 or z>22.)
        plan=(index*3+rank//3+j)%({'market':1,'farm':4,'home':8,'shop':3}[style])
        key=style,hand,trade,plan
        if (key,'shell') not in pack.cache:
            g,f,fit,w,center,half=house(*key)
            for tag,mesh in [('shell',g),('detail',f),('fit',fit)]:
                if mesh.parts:pack.register((key,tag),mesh)
        w={'market':5.55,'shop':5.1,'home':4.15,'farm':4.55}[style]
        center=hand*.89 if style in ('shop','home') else 0.
        half={'market':2.1,'shop':.86,'home':.86,'farm':1.4}[style]
        pose=transform((x,y,z),math.atan2(s,c))
        import craft
        craft.dress(pack,index,pose,style,w,center,half,plan,key)
        import country
        country.furnish(pack,pose,style,hand,trade,plan)
        community.place(neighbours,index,j,style,trade,hand,plan,pose,center)
        pack.put((key,'shell'),'village_'+style,pose,10,solid=True)
        pack.put((key,'detail'),'porch',pose,1)
        if (key,'fit') in pack.cache:
            pack.put((key,'fit'),'village_interior',pose,13,solid=True)
        rect=polygon(-w-.24,w+.24,-4.23,4.23)
        uv=np.int32(rect+1024)
        cv2.fillConvexPoly(route,uv,0)
        cv2.fillConvexPoly(roof,uv,1)
        cv2.fillConvexPoly(clear,np.int32(polygon(-w-1.45,w+1.45,-6.2,5.5)+1024),1)
        cv2.fillConvexPoly(clear,np.int32(polygon(center-half-1,center+half+1,-dist,-4)+1024),1)
        blocks.extend(struct.pack('<11i6B',7 if style=='shop' else 6,4,6,*np.rint(rect*100).astype(int).ravel(),0,1,2,2,3,0))
        # Stone landing at the threshold. Its side walls meet native terrain; the inclined
        # portion follows terrain before the drain, maintaining a continuous walking surface.
        ramp=Mesh()
        width=half+.26 if style!='market' else w-.7
        samples=np.linspace(5.78,dist,max(5,math.ceil(dist-5.78)+1))
        sill=np.array([center-width,center+width])
        last=None
        ramp.box(0,stone,(center,-4.967,-.643),(2*width,1.63,1.24))
        for v in samples:
            row=[]
            for u in sill:
                pos=point(u,-v)
                actual=height(pack.h,pos[None])[0]-z
                alpha=min(1,(v-5.78)/3.4)
                level=(1-alpha)*(-.023)+alpha*(actual+.048)
                row.append((u,-v,level))
            if last:
                ramp.face(7,stone,[last[0],last[1],row[1],row[0]],normal=(0,0,1))
                for side in (0,1):
                    a,b=last[side],row[side]
                    ramp.face(0,stone,[a,b,(*b[:2],b[2]-.96),(*a[:2],a[2]-.96)],normal=(side*2-1,0,0))
            last=row
        pack.register(('approach',index),ramp)
        pack.put(('approach',index),'approach',pose,10,solid=True)
        pack.portals.append((*point(center,-4.),z,s,-c))
        if style=='shop':
            pack.landings.append((index,*point(4.035,3.2),z+3.495,*point(4.035,-3.414),z))
        ground.add(index,pose,style,hand,center,w,dist,point,polygon)
        plans.append([j,style,x,y,z,c,s,dist,center,half,w])
    ground.finish()
    community.bake(pack.out,neighbours,len(plans))
    struct.pack_into('<i',blocks,0,old+len(lots))
    for p,(k,_,_,r) in enumerate(pack.pages):
        plants=np.flatnonzero(r.view('<i4')[:,0]<0)
        if not len(plants):continue
        X,Y=(r[plants][:,[9,17]]+1024).astype(int).clip(0,4095).T
        for s in plants[clear[Y,X]>0]:
            pack.cull.append((p,s,int(r[s].view('<i4')[0])))
    (pack.out/'Blocks.bin').write_bytes(blocks)
    route.tofile(pack.out/'Route.bin')
    roof.tofile(pack.out/'Roof.bin')
    with (pack.out/'parcels.tsv').open('w') as f:
        print('town type x y z c s setback door half_width half_front'.replace(' ','\t'),file=f)
        for r in plans:print(*r,sep='\t',file=f)
    print(len(towns),'settlements',len(plans),'lots',Counter(v[1] for v in plans))
