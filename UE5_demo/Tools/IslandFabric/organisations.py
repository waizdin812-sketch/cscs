"""Translate a building's users into room schedules and sizes.

Addresses determine the activity of a lot, never a coordinate in the kit.
The high-rise plan is resolved in the entrance frame. On compact wings it is
resolved in the existing pair of fire-separated suites. Floors can step back.
"""
import numpy as np

# The terminal is staffed upstairs only. The trade atrium has a public podium.
typology={
    '设计中心':'architecture','云顶大厦':'architecture','南埠中心':'shipping',
    '创新园中庭':'incubator','太平洋中心':'exchange','汇通楼':'broker',
    '海港中心':'dispatch','市民大厦':'municipal','极光西塔':'network',
    '极光东塔':'research','三角洲西塔':'printworks','三角洲东塔':'publisher',
    '水星大厦':'consulting','云架大厦':'engineering','擎峰大厦':'planning',
    '航站':'dispatch','事务所':'consulting','行政':'municipal','银行':'broker',
    '研发':'research','电信':'network','工业':'engineering','档案':'publisher',
}
# Anchor tenant, then shared departments between staff floors. Two adjoining
# towers serving the same business have different sides of the operation.
offices={
    'architecture':('drawing','bench','associates','division','assembly','records','project_team'),
    'shipping':('cargo','operations','records','division','team','cargo','communications'),
    'incubator':('project_team','team','briefing','associates','bench','operations'),
    'exchange':('audit','trading','operations','records','briefing','communications'),
    'broker':('accounts','audit','division','trading','records','associates'),
    'dispatch':('radio','communications','cargo','operations','briefing','team'),
    'municipal':('registry','permits','records','training_hall','division','assembly'),
    'network':('radio','operations','communications','bench','project_team','briefing'),
    'research':('instrument','bench','division','records','project_team','training_hall'),
    'printworks':('print','prepress','drawing','division','assembly','records'),
    'publisher':('editorial','records','prepress','associates','team','briefing'),
    'consulting':('client_team','associates','briefing','team','accounts','assembly'),
    'engineering':('instrument','project_team','bench','communications','associates','division'),
    'planning':('survey','permits','associates','records','team','assembly'),
    'practice':('client_team','team','division','briefing','records','associates'),
}
# Public presentation, review, protected production area and controlled archive.
# Each type has a reason for either an indirect entry or an open frontage.
requests={
 'project_team':('cad','training','project','engineering','files'),
 'cargo':('reception','session','pods','files','printer'),
 'audit':('screened','files','conference','desk','bookcase'),
 'trading':('pods','session','engineering','server','files'),
 'accounts':('reception','screened','files','pods','huddle'),
 'radio':('server','engineering','conference','pods','bookcase'),
 'registry':('reception','parlour','files','desk','printer'),
 'permits':('screened','scale_model','files','session','desk'),
 'training_hall':('training','parlour','training','screened','printer'),
 'instrument':('engineering','scale_model','server','project','desk'),
 'prepress':('printer','cad','files','project','pair'),
 'editorial':('library','session','desk','files','screened'),
 'client_team':('session','reception','screened','desk','printer'),
 'survey':('scale_model','cad','project','conference','printer'),
 'orientation':('reception','library','training','huddle','printer'),
 'consultation':('session','parlour','screened','conference','reception'),
 'crisis':('server','huddle','conference','training','desk'),
 'proof':('scale_model','conference','session','project','files'),
 'partners':('screened','session','conference','parlour','files'),
 'planning_board':('scale_model','parlour','screened','session','project'),
 'managers':('files','screened','conference','reception','sofa'),
 'executive':('reception','training','screened','library','huddle'),
 'press_room':('reception','gallery','session','library','printer'),
 'visitors':('reception','parlour','screened','gallery','sofa'),
 'lobby_help':('reception','library','screened','parlour','files'),
 'control_desk':('reception','sofa','server','parlour','desk'),
 'sample_hall':('gallery','reception','scale_model','session','printer'),
 'index':('bookcase','parlour','library','files','sofa'),
 'pantry':('cafe','kitchen','library','parlour','files'),
 'staff_cafe':('cafe','parlour','kitchen','session','bookcase')
}
group={
 'architecture':'project','printworks':'project','planning':'project','engineering':'project',
 'shipping':'operations','dispatch':'operations','network':'operations',
 'research':'production','incubator':'production','publisher':'production',
 'broker':'clients','exchange':'clients','consulting':'clients',
 'municipal':'public','practice':'public'
}
# Different lobby, meeting and top-floor requirements. Production facilities
# need a sample area; public services need assisted filing and private interviews.
shared={
 'project':('sample_hall',('proof','assembly','seminar'),('winter_garden','index','pantry'),'planning_board'),
 'operations':('control_desk',('crisis','seminar','boardroom'),('canteen','pantry','staff_cafe'),'managers'),
 'production':('press_room',('assembly','proof','orientation'),('index','staff_cafe','canteen'),'executive'),
 'clients':('visitors',('consultation','boardroom','assembly'),('winter_garden','pantry','library_floor'),'partners'),
 'public':('lobby_help',('orientation','consultation','seminar'),('library_floor','canteen','index'),'director')}
roles=('office','studio','conference','dispatch')
def catalogue(p,floors):
    affected={f.door for f in floors if f.programme in roles}
    for f in floors:
        name=p.names[f.door-1]
        f.office=f.door in affected and f.programme in (*roles,'foyer','lounge')
        f.trade=next((v for k,v in typology.items() if k in name),'practice') if f.office else None
        f.wings=wing_plan(name,f.level) if f.office and f.block=='core' else None
        if f.office and f.block=='civic' and '航站大道' in name:
            f.trade='shipping' if name.endswith('西楼') else 'network' if name.endswith('东楼') else 'dispatch'
        if f.office and '海关楼' in name:f.trade='shipping'
        if f.office and f.programme=='dispatch':f.trade='dispatch'
        f.posts=[]
        f.walls=[]
        f.layout={}
        f.entry_lane={}
        f.open_corner=set()
        f.partitions=set()
        f.links=[]
    # Matched landings of the plaza, Aurora and Delta bridges. Recover the
    # bridge axis from the peer, even when the towers are rotated or mirrored.
    for f in floors:
        if not f.office or f.block!='tower':continue
        title=p.names[f.door-1]
        if not (('极光' in title and f.level==19) or
                ('三角洲' in title and f.level in (8,12,16,20,25,28,31)) or
                ('黄莺大道' in title and f.level==5)):continue
        for other in floors:
            if other is f or other.block!='tower' or f.level!=other.level:continue
            x,y,z=f.local(other.world((0,0,0)))
            if abs(z)>.2 or max(abs(x),abs(y))>70:continue
            if abs(x)>abs(y)*4:f.links.append(('side',1 if x>0 else -1))
            if abs(y)>abs(x)*4:f.links.append(('end',1 if y>0 else -1))

def occupier(f,count):
    if not getattr(f,'trade',None) or f.block=='core':return None
    schedule=offices[f.trade]
    entry,meet,rest,upper=shared[group[f.trade]]
    level=f.level
    if f.programme=='foyer':
        return 'reception' if f.trade=='architecture' else entry
    if f.programme=='conference':return meet[(level//6-1)%len(meet)]
    if f.programme=='lounge':return rest[((level-5)//4)%len(rest)]
    if f.programme=='studio':return schedule[0]
    if count>3 and level==count:return upper
    # Lower production floors are closer to visitors and the freight lobby.
    order=[i for i in range(2,level+1) if i%6 and i%4!=1]
    index=len(order)-1
    if f.block in ('hall','civic'):index=level-1
    return schedule[index%len(schedule)]

def zones(f,plan,tenant,occurrence):
    """Shape the protected core and the building perimeter before packing.
    Compress small stores, allow a larger turning area in front of public
    rooms, keep uninterrupted drawing and training bays. The main entrance
    and the two cross-aisles are fixed by the stair geometry.
    """
    if not getattr(f,'office',False) or f.block=='core':return
    if f.programme=='foyer' and f.block=='tower':
        # Ground-floor plates need a visually obvious lobby with public desks.
        # Only the two back bays may be enclosed.
        f.open_corner={(-1,-1),(1,-1)}
    if f.programme=='lounge':
        f.open_corner.update(((1,-1),(-1,-1)))
    q=[(-1,-1),(1,-1),(-1,1),(1,1)]
    front_to_core=group[f.trade] in ('operations','clients')
    light=f.world((1,0,0))[1]-f.world((0,0,0))[1]
    sunny=1 if light<0 else -1
    visiting=group[f.trade] in ('clients','public')
    for (s,b),room in zip(q,plan):
        wide=room in ('conference','training','cad','desk','session','engineering','project','pods')
        protected=room in ('printer','files','server','screened','library')
        showcase=room in ('scale_model','parlour','gallery','reception')
        # A meeting registration area opens to the side corridor, while the
        # public waiting area may merge with the lift lobby on this floor.
        if showcase and room in ('parlour','gallery','scale_model') and b<0 and len(f.open_corner)<1:
            f.open_corner.add((s,b))
        corridor=2.035
        cross=5.028 if b<0 else 5.531
        if protected:
            # A secure room is smaller and set back to create an alcove
            # for the waiting line, cabinets and the return of a sliding leaf.
            corridor+=min(max(f.w-8.931,0.),2.38 if room in ('server','files') else 1.47)
            cross+=min(max(f.d-cross-6.16,0.),1.31 if room in ('printer','screened') else .59)
        elif showcase:
            corridor+=min(max(f.w-9.43,0.),1.91 if visiting else 1.12)
        elif wide:
            target=7.67 if room in ('training','engineering','conference','project') else 6.75
            if front_to_core and s!=sunny:
                corridor+=min(max(f.w-target-corridor,0.),1.36)
            if (b>0 and not front_to_core) or (s==sunny and visiting):
                cross+=min(max(f.d-cross-target,0.),1.968)
        else:
            corridor+=min(max(f.w-8.71,0.),.79)
            cross+=min(max(f.d-cross-5.6,0.),1.46)
        if f.trade=='publisher' and b>0:
            # Editorial has a shared reference collection along the rear
            # spine. The print shop next door needs the full production bay.
            corridor+=min(1.795,max(0.,f.w-corridor-6.347))
        if f.trade=='consulting' and s<0:
            # Public interview desks face a waiting area at the side of the core.
            cross+=min(1.394,max(0.,f.d-cross-5.798))
        if f.trade=='research' and s>0:
            corridor+=min(1.358,max(0.,f.w-corridor-6.322))
        if occurrence and s==sunny and room not in ('training','conference') and f.w>11.33:
            # Small annexes share a wider route to the lifts.
            corridor+=min(1.08,max(0.,f.w-corridor-7.04))
        f.layout[s,b]=(corridor,cross)
        f.entry_lane[s,b]=('spine' if protected or (front_to_core and b>0) else
                            'cross' if visiting or room in ('training','conference','reception') else
                            'spine' if s!=sunny else 'cross')
        if f.trade=='publisher' and b>0:f.entry_lane[s,b]='cross'
        if f.d<10.25:
            f.layout[s,b]=(2.192 if protected else 1.992,4.971 if b<0 else 5.46)
            f.entry_lane[s,b]='cross'
        if f.block=='hall' and f.level>1:
            # The centre of the design hall is a two-storey void. Reserve
            # a 1.55 m inner gallery between the balustrade and the studios.
            f.layout[s,b]=(7.594,5.648 if b<0 else 6.47)
            f.entry_lane[s,b]='spine'
            f.open_corner.discard((s,b))

# Seven customs houses share the same entrance and risers. The service sequence
# runs along the quay: declarations, cargo documents, clearance, exchanges,
# examination, dispatch and retained records. No new staff take a sentry's job.
customs=[
 (('client','brief'),('studio','files'),('draft','quiet')),
 (('files','client'),('brief','draft'),('quiet','radio')),
 (('client','draft'),('quiet','studio'),('brief','files')),
 (('studio','client'),('draft','brief'),('files','quiet')),
 (('client','equipment'),('study','files'),('radio','brief')),
 (('radio','client'),('files','studio'),('brief','study')),
 (('brief','client'),('files','draft'),('study','quiet'))]
uniformed=[
 (('security','client'),('brief','equipment'),('files','radio'),('training','shift')),
 (('security','brief'),('radio','shift'),('training','equipment'),('files','mission'),('radio','radar')),
 (('client','security'),('equipment','training'),('shift','files'),('mission','brief')),
 (('security','radar'),('equipment','radio'),('shift','brief')),
 (('radar','security'),('radio','equipment'),('brief','shift'),('study','radar'),('mission','radio'))]
def wing_plan(name,level):
    import re
    found=re.search(r'(\d+)号',name)
    street=int(found.group(1)) if found else 1
    if '海关楼' in name:
        return customs[(street-1)%len(customs)][(level-1)%3]
    if '安平街' in name or '望哨路' in name:
        team=uniformed[min(street-1,2) if '安平街' in name else 3+min(street-1,1)]
        return team[(level-1)%len(team)]
    if '剧院' in name:return ('brief','studio') if level==5 else ('quiet','draft')
    if '铸坊街' in name:
        return {1:('client','studio'),5:('draft','client'),11:('studio','brief'),15:('files','study')}.get(street)
    return None

def suite_wall(f,label,s):
    if label in ('client','security','studio'):
        if label=='studio' and s>0:return 'board'
        return 'office' if s<0 else 'waiting'
    if label in ('brief','training','mission'):return 'brief'
    return 'archive'
def room_line(side,form):
    from apartments import opening,partition
    from fittings import Room,pi
    r=Room()
    # Hinge side aligns to the existing landing. The end of the rear flight
    # and the exterior stair window remain unobstructed.
    opening(r.at(-2.338*side,0,pi*.5),0,0,-5.17,6.627,-3.57,1.626,h=3.769)
    if form in ('office','waiting','board'):
        depth={'office':2.017,'waiting':2.587,'board':2.142}[form]
        entry={'office':1.241,'waiting':-1.03,'board':.819}[form]
        opening(r,0,depth,-2.291,2.291,entry,1.358,h=3.756)
    return r
