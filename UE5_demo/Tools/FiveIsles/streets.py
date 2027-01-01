"""Second addresses on the outer shores, in the same catalogue as landmarks.

Open measured ground parcels before generating any fixtures. The house number,
signed shop, customer entrance, clerk post and delivery stop all refer to the
same stable front. Courtyard elevations are local to each settlement.
"""
import re,sys
from pathlib import Path
from civic import *
from houses import spa
from neighbourhoods import QUARTERS
from wardplots import loadplan
from dwellings import furnish,awake
import streetdress

def front_walk(p,deed,w,material,colour):
    # The cross street has a higher sill than the alleys. Ease the last
    # 1.3 m up to the actual sidewalk in roads.pad_lanes or lanes.passage.
    # Keep the same elevation at the house and at the porch stair.
    edge=.0965 if deed.lane else (.122 if deed.axis%2 else .116)
    low=.079
    reach=deed.reach
    apron=1.304
    walk(p,reach-apron-.176,w,material,colour,lift=low-.053)
    def dropped():
        m=Shape()
        for metal,c,x,span,h,dy in ((material,colour,.0,1.,.0,.265),
                (-material,tone(colour,.77),.462,.074,.006,.011),
                (-90,tone(BRASS,.78),.394,.009,.009,.013)):
            for side in ((1,-1) if x else (1,)):
                a=(x*side,.0,low+h-.5*dy)
                b=(x*side,-apron-.015,edge-.002+h-.5*dy)
                m.strut(metal,c,a,b,span,dy)
        return m
    p.model(('apron',material,colour,edge),dropped,.0,-reach+apron,k=10,size=(w,1.,1.))
    p.parcel(.0,-reach+apron*.5,w,apron+.021,1)
    return edge

def envelope(center,p):
    listing=QUARTERS[p.key]
    retail=p.person<2
    spot=center.shift(p.x,p.y,theta=p.axis*pi*.5)
    h=1.025 if p.skin in ('stilt','pier') and p.reach>=6.3 and not retail else .097
    top=p.plan=='lantern'
    deck=-1
    if p.floors>1 and not retail and p.plan!='pair':
        if p.plan in ('lantern','terrace','studio') or p.skin in ('tropic','pier','shell') or p.bias%3==1:
            deck=p.floors-1
    facing=bool(COATS[p.skin].pitch and (p.bias%5<2 or p.plan=='glen'))
    b=Shell(spot,p.code,p.skin,p.width,p.depth,p.floors,elevation=h,entry=0.,
            roof=top,shop=retail,inner=(85 if top else 81 if p.plan=='yard' else 112),
            terrace=deck,gable=facing,awnings=False)
    if retail:
        from marketstalls import fit_shop,MARKETS
        shop=(listing.main,listing.other)[p.person]
        label=MARKETS[p.plan][0]
        details=label+' '+DIST[p.key].street
        if p.floors>1:details+=' 楼上住宅'
        b.build('shop',p.title,extra=details,hours=(shop.opens,shop.closes))
        fit_shop(b,p)
        for i in range(1,b.levels):awake(b,p,i,False)
        streetdress.shop_sign(b,p)
    else:
        use={'glen':'独立小屋','pair':'双户公寓','lantern':'顶层泳池公寓','yard':'修配仓房',
             'mill':'手工作坊住宅','farm':'农家院','pine':'山地住宅','loft':'工场楼房',
             'studio':'工作室公寓','terrace':'露台公寓'}[p.plan]
        kind='utility' if p.plan=='yard' else 'home'
        b.build(kind,p.title,extra=use+' '+str(p.floors)+'层')
        furnish(b,p)
        if b.roof:spa(b)
        if b.terrace!=1:streetdress.canopy(b.front,b,p)
        digits=re.search(r'(\d+)号$',p.title)
        assert digits,p.title
        streetdress.cartouche(b.front,b,p,int(digits[1]))
    streetdress.elevations(b,p)
    streetdress.roofline(b,p)
    # A raised plank landing drains into the gravel strip. Paving extends
    # to the public right of way even if the house sits on a short alley.
    timber=p.skin in ('stilt','hut','pier','rust','palapa')
    width=min(p.width-1.08,6.66 if retail else 3.42 if timber else 3.806)
    c=(ASH if timber else (GREY,MARBLE,CREAM,SLATE,SAND)[p.bias%5])
    lip=front_walk(spot,p,width,88 if timber else 82,c)
    start=2.618+.384*math.ceil((h+.06)/.16)
    if start+.13<p.reach:
        spot.checkpath(b.label+'path',[(.0,-start,.079),(.0,-p.reach+.097,lip),
                                      (.0,-p.reach-.714,lip)],step=.39)
    code=str(p.code)
    spot.shot(code+'_street',-p.width*.41,-p.reach-3.083,.04,64,min(16,3*(p.floors-1)),hour=15.16)
    b.front.shot(code+'_entry',.0,1.297,.0,90,-9,hour=12.3)
    if b.levels>1:
        b.floor(b.levels-1).shot(code+'_upper',.0,b.depth-8.17,.0,-90,-6,hour=10.35)
    return b

def district(out,proof,plots,mode,beg,end):
    book={'residential':'Dwellings','commerce':'Boutiques','outside':'Sidewalks'}[mode]
    plans=Plans(out,proof,book)
    seq=0
    if mode=='outside':
        import lanes
        beds=lanes.Nursery()
    floors=0
    for k in range(beg,end):
        plots_at_k,streets=loadplan(plots,k)
        center=island_plots(plans,k)
        if mode=='outside':
            lanes.outside(center,k,plots_at_k,streets,beds)
            floors+=len(plots_at_k)
        else:
            for deed in plots_at_k:
                if (deed.person<2)!=(mode=='commerce'):continue
                try:
                    b=envelope(center,deed)
                except Exception:
                    print('rejected',deed,flush=True)
                    raise
                floors+=b.levels+int(b.roof)
        print(book,k,len(plans.ids),len(plans.tests),plans.leaves,flush=True)
        if floors>392 and k+1<end:
            seq+=1
            plans.pack(f'{seq:02d}')
            floors=0
    plans.end()
    if mode=='outside':beds.save(out,proof)

if __name__=='__main__':
    district(*sys.argv[1:5],*(list(map(int,sys.argv[5:7])) or [15,65]))
