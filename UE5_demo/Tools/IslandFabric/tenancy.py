"""Vertical use and adjacency schedules.
Place symbols are resolved against the stair, daylight axis, door and individual
slab. Front means the approach from the street. Coordinates are not world axes.
"""
from math import pi
import numpy as np
import organisations

# Each row: front left, front right, rear left, rear right, side service bay.
# A closed suite must always present its door to the main corridor.
bays={
    'reception':('reception','sofa','parlour','gallery','parlour'),
    'lobby_court':('gallery','reception','cafe','parlour','bookcase'),
    'trade_hall':('reception','parlour','gallery','scale_model','sofa'),
    'drawing':('cad','scale_model','project','files','printer'),
    'print':('printer','pair','project','cad','scale_model'),
    'briefing':('session','screened','training','printer','sofa'),
    'division':('files','desk','conference','pods','printer'),
    'team':('desk','session','project','screened','files'),
    'operations':('pods','engineering','server','huddle','printer'),
    'bench':('cad','printer','files','engineering','huddle'),
    'records':('library','files','desk','printer','bookcase'),
    'director':('parlour','reception','screened','conference','library'),
    'associates':('session','project','cad','scale_model','printer'),
    'communications':('engineering','server','pods','screened','sofa'),
    'assembly':('project','screened','conference','session','printer'),
    'boardroom':('parlour','session','conference','kitchen','sofa'),
    'seminar':('training','files','parlour','conference','bookcase'),
    'library_floor':('library','bookcase','parlour','cafe','sofa'),
    'canteen':('kitchen','cafe','cafe','parlour','bookcase'),
    'winter_garden':('parlour','gallery','library','parlour','kitchen'),
    'arrival':('parlour','reception','hotel','hotel','sofa'),
    'business':('screened','dorm','hotel','suite','vanity'),
    'double':('hotel','hotel','suite','dorm','sofa'),
    'annex':('suite','hotel','hotel','library','vanity'),
    'penthouse':('session','library','suite','kitchen','parlour'),
    'combined':('kitchen','parlour','suite','suite','vanity'),
    'maison':('parlour','suite','library','suite','kitchen'),
    'corner':('suite','kitchen','dorm','parlour','bookcase'),
    'extended':('library','parlour','suite','dorm','vanity'),
    'panorama':('parlour','parlour','kitchen','suite','gallery'),
    'archives':('bookcase','files','library','library','gallery'),
    'retrospective':('gallery','parlour','gallery','bookcase','scale_model'),
    'maquette':('scale_model','gallery','library','gallery','sofa'),
    'show':('gallery','scale_model','gallery','session','parlour'),
    'viewing':('sofa','gallery','scale_model','library','parlour'),
    'deli':('cafe','cafe','kitchen','cafe','sofa'),
    'restaurant':('kitchen','reception','cafe','session','cafe'),
    'tea_room':('library','cafe','parlour','kitchen','bookcase'),
    'bistro':('cafe','kitchen','cafe','parlour','sofa'),
    'emporium':('reception','shop','shop','shop','bookcase'),
    'showroom':('shop','gallery','scale_model','shop','sofa'),
    'lobby_sales':('shop','shop','reception','bookcase','parlour')
}
bays.update({
    'change':('lockers','lockers','vanity','vanity','lockers'),
    'steam':('vanity','parlour','lockers','lockers','vanity'),
    'linen':('lockers','vanity','vanity','boxroom','bench'),
    'rest':('reception','parlour','cafe','library','vanity'),
    'checkin':('bench','reception','bench','bench','bench'),
    'gates':('cafe','bench','bench','shop','bench')
})
roles={
    'conference':('boardroom','seminar','assembly'),
    'lounge':('library_floor','canteen','winter_garden'),
    'hotel':('arrival','double','annex','business'),
    'high_flat':('maison','combined','extended','corner','panorama'),
    'exhibit':('retrospective','maquette','show','viewing'),
    'books':('archives','library_floor'),
    'retail':('emporium','showroom','lobby_sales'),
    'food':('restaurant','deli','bistro','tea_room'),
}
bays.update(organisations.requests)

def tenancy(f,count):
    """Allocate purpose first, then fit tenants starting at the window with the best daylight."""
    if f.block not in ('tower','civic','hall'):return f.programme
    actual=organisations.occupier(f,count)
    if actual:return actual
    from mesh import axes
    m=axes(f.pose)
    # Main entrance faces south, west, east or north, with lower row number
    # corresponding to an occupier nearer the ground.
    sun=m[1,0]<0
    deep=f.d>1.058*f.w
    end=f.level==count and count>2
    rank=(f.level-1)//6
    if f.programme=='foyer':
        return 'trade_hall' if f.w>13.64 else 'lobby_court' if f.d>16. else 'reception'
    if f.programme=='studio':return 'drawing' if deep or sun else 'print'
    if f.programme=='spa':return ('change','steam','linen','rest')[min(f.level-2,3)]
    if f.programme=='departures':return 'checkin' if f.level==1 else 'gates'
    if f.programme=='office':
        # Lower floors support public contact and technical work. Private,
        # meeting and executive spaces occupy the setbacks above.
        if end:return 'director'
        schedule=('team','division','briefing','operations','records','bench','associates','communications')
        shift=int(sun)*2+int(deep)*3
        return schedule[(f.level-3+rank+shift)%len(schedule)]
    if f.programme in roles:
        if f.programme in ('hotel','high_flat') and end:return 'penthouse'
        opts=roles[f.programme]
        tick=(f.level//6 if f.programme=='conference' else f.level//4 if f.programme=='lounge' else f.level)
        return opts[(tick+int(sun)+int(deep))%len(opts)]
    return f.programme

def design(f,count,fallback,occurrence=0):
    name=tenancy(f,count)
    corners=bays.get(name)
    if corners is None:return fallback,None,name
    result=list(corners[:4])
    # Each repeated tenant can have a pair of public rooms along the front,
    # a private wing along one wall, or a shared room on the best corner.
    # Keep the service strip on the core. Never rotate reception to the rear.
    if occurrence:
        plans=((0,1,2,3),(0,2,3,1),(1,0,3,2),(2,0,1,3),(1,3,0,2),(3,2,0,1))
        order=plans[occurrence%len(plans)]
        result=[result[i] for i in order]
        if 'reception' in result[2:]:
            i=result.index('reception')
            result[i-2],result[i]=result[i],result[i-2]
    # Put the trade entrance or waiting area on the approach side, and the
    # integrated screen room on the side with less direct sunlight.
    if f.world((1.,0.,0.))[1]>f.world((0.,0.,0.))[1] and f.programme!='studio':
        result[0],result[1]=result[1],result[0]
        result[2],result[3]=result[3],result[2]
    annex=corners[4]
    if f.trade=='publisher':
        annex='library' if f.programme in ('conference','lounge','foyer') else 'bookcase'
    elif f.trade=='consulting':
        annex='huddle' if f.programme in ('office','conference') else 'reception' if f.programme=='foyer' else 'screened'
    elif f.trade=='research':
        annex='files' if f.programme in ('lounge','conference') else 'printer'
    return result,annex,name

def direction(f,occupier,label,side,back,default):
    if label in ('training','conference','project','suite','hotel','server','files','pods','printer','library','bookcase','kitchen','vanity','screened'):
        if f.d<f.w*.837 and label not in ('suite','hotel','kitchen'):
            return -side*pi/2
        return pi if back<0 else 0
    if label in ('desk','pair','engineering','cad','scale_model'):
        if f.d>f.w*1.05 and occupier not in ('drawing','team') or occupier in ('associates','bench'):
            return -side*pi/2
    if label=='parlour' and f.w>=12.25:return -side*pi/2
    return default

# Reserve the existing sanitary stack and entrance, vary the bedroom door, study
# screen, dining and service furniture on the same landing. Each physical stack
# has a sequence of standard, corner, shared and live/work flat plans.
def dwelling(f,side,sun,gallery,top):
    if f.level==1:return 3 if sun else 0
    # One wet riser and independent plans across the stair. Pair live/work
    # units with either dining flats or a second bedroom.
    if top:return 4 if sun else 3
    row=(f.level-2)%12
    pairs=((2,3),(1,0),(4,5),(5,2),(3,1),(2,4),(0,5),(4,1),(5,0),(1,2),(0,4),(3,5))
    if gallery:
        pairs=((2,3),(3,4),(5,0),(0,5),(1,2),(4,1),(0,2),(2,4),(3,1),(4,0),(5,3),(1,4))
    return pairs[row][int(not sun)]

def wing(f,side,count):
    """Functions of the two rooms on a compact public floor, seen from the stair."""
    u=f.programme
    if getattr(f,'wings',None):return f.wings[int(side>0)]
    plans={
        'dispatch':[('security','brief'),('radar','shift'),('training','equipment'),('files','mission'),('radio','radar')],
        'clinic':[('clinic','clinic'),('pharmacy','ward'),('nurse','triage'),('triage','ward'),
                  ('ward','nurse'),('consult','supply'),('physio','consult'),('supply','ward'),
                  ('consult','nurse'),('ward','physio')],
        'studio':[('client','brief'),('studio','studio'),('draft','quiet'),('brief','files'),('radar','draft')],
        'store':[('store','store'),('files','store'),('quiet','client')],
        'exhibit':[('exhibit','exhibit'),('lounge','exhibit'),('exhibit','files'),('catalogue','lounge')],
        'books':[('books','books'),('quiet','files'),('study','quiet')],
        'food':[('food','food'),('diner','lounge'),('tea','diner')],
        'workshop':[('workshop','workshop'),('files','workshop'),('equipment','draft')],
        'salon':[('salon','salon'),('client','salon')],
    }
    if u not in plans:return u
    if u=='studio' and f.level==count and count>2:return 'quiet' if side<0 else 'brief'
    seq=plans[u]
    return seq[(f.level-1)%len(seq)][int(side>0)]
