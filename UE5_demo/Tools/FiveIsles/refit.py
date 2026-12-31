"""Replan the centre around its fixed circulation cores and occupied furniture.

Input is occupancy.py's survey for each installed edition. Every placement is
measured in its floor's entrance frame. No view or screenshot IDs are inputs.
"""
from pathlib import Path
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace
from functools import lru_cache
import sys,csv
import cv2
import numpy as np
from atlas import Batch,DATA
from centre_fittings import SIZES,fit,threshold
from floorplans import Floor
from survey_rooms import fingerprint,read_desks

cv2.setNumThreads(1)
C=.08
# Main furniture, associated working group and a third use away from the lift.
CORES={
'architecture':('plot studio gallery','weave bench station','hands fold stack'),
'planning':('gallery plot hands','bench glass bank','returns winter stack'),
'engineering':('fold plot bench','studio hands radio','glass station screen'),
'shipping':('console crates glass','fold bank locker','radio hands coffee'),
'dispatch':('console radio screen','bench glass locker','returns radio hands'),
'network':('phone fold console','glass radio studio','locker glass hands'),
'incubator':('pod studio hands','weave drums fold','chaise station screen'),
'research':('bench phone glass','studio console bench','fold locker radio'),
'printworks':('loom studio phone','returns crates bench','gallery screen plot'),
'publisher':('stack hands studio','stack alcove coffee','pod weave gallery'),
'broker':('bank glass returns','pod weave hands','stack phone salon'),
'exchange':('glass console bank','studio phone glass','returns console radio'),
'consulting':('alcove pod stack','glass hands fold','weave station salon'),
'municipal':('returns glass alcove','stack bank locker','hands screen gallery'),
'practice':('station glass pod','bench returns hands','stack weave phone')}
PROGRAM={
'retail':'bank loom crates gallery screen locker',
'food':'pantry drums alcove hands coffee weave',
'salon':'weave chaise gallery bench landing',
'store':'locker crates stack bank loom',
'cloister':'gallery bench weave winter pots',
'workshop':'bench crates station loom locker',
'transit':'locker gallery bank chaise landing',
'clinic':'glass station locker screen chaise',
'flat':'pantry screen stack drums coffee',
'screens':'studio console radio phone',
'lodge':'alcove pantry gallery locker winter',
'vacant':'crates screen loom',
'high_flat':'weave winter pantry alcove hands',
'entry':'landing weave gallery winter stack',
'departures':'bank screen bench radio glass',
'foyer':'returns screen winter bank gallery',
'hotel':'salon screen winter loom phone',
'books':'stack screen hands gallery coffee',
'exhibit':'plot glass gallery lens winter',
'spa':'weave locker winter chaise pots'}
FAMILY=[
 ('weave winter landing','salon hands stack','pantry fold pots'),
 ('landing gallery stack','studio pantry bench','drums glass alcove'),
 ('glass coffee alcove','weave bench loom','station stack winter'),
 ('screen chaise winter','pantry hands gallery','stack phone drums')]
def locate(r):
    seed=(r.door*337+r.level*19+r.variant*907)
    rng=np.random.default_rng(seed)
    r.palette=(r.door+3*(r.level//3))%6
    program=PROGRAM.get(r.use,PROGRAM['entry'])
    primary=CORES.get(r.trade)
    if r.use=='high_flat':
        sections=FAMILY[r.door%4]
    elif primary:
        sections=primary
        if r.use=='foyer':
            sections=(primary[0],('gallery returns weave','bank winter glass','alcove plot glass')[r.door%3],primary[-1])
        elif r.use=='conference':
            sections=(primary[0],'hands glass studio','pod returns stack')
        elif r.use=='lounge':
            sections=(primary[0],'salon winter pantry' if r.door%2 else 'alcove hands drums',primary[1])
    else:
        u=program.split()
        sections=tuple(' '.join((u[i:]+u[:i])[:3]) for i in (r.door%len(u),2,0))
    flank=-1 if (r.door+int(r.door/4))%2 else 1
    deck=0 if r.use=='foyer' else (r.level+seed//67)%3
    order=tuple(s.split() for s in sections)
    # Offer a deliberately different foreground and aspect from the neighbouring tower.
    if r.door==5 and r.level==9:
        order=(['alcove','glass','bank'],['hands','pod','stack'],['station','winter','pantry'])
        r.palette=0
    if r.door==15 and r.level==13:
        order=(['plot','studio','fold'],['bench','gallery','weave'],['radio','hands','console'])
        r.palette=1
    u,v=r.hw,r.hd
    bands=[
      [(.23,-.55,0),(.66,-.23,1),(-.53,-.42,-1),(-.64,.27,0),(.4,.57,2),(-.45,.7,2)],
      [(.22,-.63,1),(-.47,-.51,0),(.61,-.64,0),(.53,.41,0),(-.72,.01,1),(-.46,.64,1)],
      [(-.26,-.58,0),(.39,-.34,0),(-.63,-.71,-1),(-.55,.26,1),(.74,.08,1),(.55,.68,0)]][(r.door+seed//18)%3]
    if r.block=='core':
        # Families can use the outside bays as a breakfast nook, a study,
        # or a book wall. Ground-floor businesses face their own approaches.
        schemes=[
          [(.54,-.38,-1),(-.56,.04,1),(.56,.62,2),(-.57,.55,0),(-.54,-.41,0),(.55,.11,1)],
          [(-.46,.51,2),(.63,-.05,1),(-.67,-.29,1),(.57,.55,2),(.69,-.54,0),(-.48,.16,1)],
          [(.66,.58,2),(-.72,-.35,1),(.61,-.54,0),(-.47,.55,1),(-.48,.20,2),(.66,.02,1)],
          [(-.57,-.49,0),(-.62,.21,1),(.51,.19,1),(.62,-.38,0),(-.65,.63,2),(.47,.73,2)]]
        bands=schemes[(r.door+r.level//3+r.variant)%len(schemes)]
        if r.use=='flat':
            order=tuple(t.split() for t in (
                ('coffee pantry drums','screen stack landing','weave winter pots'),
                ('station stack loom','weave pantry screen','drums landing bench'),
                ('loom screen coffee','stack winter pantry','station weave gallery'),
                ('stack drums winter','landing glass weave','pantry coffee loom'),
                ('winter weave pots','drums station screen','stack loom landing'))[(seed//4+r.level)%5])
    # Distance to daylight and grouping around a near or far bay vary by tenant.
    bands=[(np.clip(x+rng.uniform(-.19,.19),-.83,.83),np.clip(y+rng.uniform(-.24,.24),-.81,.81),t)
           for x,y,t in bands]
    if r.variant:
        idx=(seed//3)%len(bands)
        bands=bands[idx:]+bands[:idx]
        order=tuple(list(rng.permutation(s)) for s in order)
    for k in range(3):
        for idx,(x,y,t) in enumerate(bands):
            types=order[idx%3]
            if k>=len(types):continue
            typ=types[(k+(deck if idx>1 else 0))%len(types)]
            yield typ,(x*flank*u+(.8 if k==1 else -.34 if k else 0.),
                      y*v+(.8 if k==1 else -.47 if k else 0.),(t if flank>0 else -t)%4)
    for k,name in enumerate(('station','glass','stack','screen','landing','coffee','pots','lens')):
        yield name,((.58 if k%2 else -.53)*u,v*(.28 if k%3 else -.41),(k+seed)%4)

def open_zone(m):
    hit=((m>=1)&(m<=4))|(m>=6)
    return ~cv2.dilate(hit.astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))).astype(bool)

def components(m):
    n,q,s,_=cv2.connectedComponentsWithStats(open_zone(m).astype('u1'),connectivity=8)
    return q,s[:,4]
def reachable(before,after,check):
    # Preserve each previously connected walkable area at 80 cm capsule
    # diameter. Reject splits into two viable spaces even at the back door.
    labels,sizes=before
    q,counts=components(after)
    for j in np.flatnonzero(counts[1:]>50)+1:
        roots=labels[q==j]
        if not roots.size:continue
        key=roots[0]
        if not key:continue
        if key in check:return False
        check.add(key)
    return all(k in check for k in np.flatnonzero(sizes[1:]>142)+1)

def options(r,bed,unit,goal):
    xy=r.origin
    height,width=bed.shape
    x,y,t=goal
    cache=cv2.integral(np.uint8(bed>0))
    dims=SIZES[unit]
    candidates=[]
    for turns in (t,(t+1)%4):
        ix,iy=[int(np.ceil((a*.5+.145)/C)) for a in (dims if turns%2==0 else dims[::-1])]
        xp=np.arange(ix+2,width-ix-1,3)
        yp=np.arange(iy+2,height-iy-1,3)
        l=xp-ix;h=xp+ix+1
        top=(yp-iy)[:,None];bottom=(yp+iy+1)[:,None]
        hit=cache[bottom,h]-cache[bottom,l]-cache[top,h]+cache[top,l]
        j,i=np.nonzero(hit==0)
        if not j.size:continue
        ax=xp[i];ay=yp[j]
        dx=(ax-xy[0])*C-x;dy=(ay-xy[1])*C-y
        score=dx**2+dy**2+(1.97 if turns!=t else 0.)
        # Working and serving faces must open onto the lobby.
        side=(turns+(2 if turns==0 and y<0 else 0))%4
        pick=np.argsort(score)[:28]
        for z in pick:
            if score[z]>(r.hw*.92+2.)**2:break
            cx,cy=int(ax[z]),int(ay[z])
            # Orient soft seating and stations toward usable approaches.
            best=None
            for angle in (side,(side+2)%4):
                tx,ty=[(0,-1),(1,0),(0,1),(-1,0)][angle]
                front=(cx+tx*(ix+4),cy+ty*(iy+4))
                fx,fy=front
                if fx<4 or fy<4 or fx>=width-4 or fy>=height-4:continue
                if unit in ('returns','studio','console','phone','pod','hands','station','bench','pantry','stack','bank'):
                    if cache[fy+5,fx+5]-cache[fy+5,fx-4]-cache[fy-4,fx+5]+cache[fy-4,fx-4]>5:continue
                bonus=.74 if (fx-xy[0])**2+(fy-xy[1])**2<(cx-xy[0])**2+(cy-xy[1])**2 else 0.
                item=(score[z]-bonus,cx,cy,ix,iy,angle)
                if best is None or best>item:best=item
            if best:candidates.append(best)
    candidates.sort()
    return candidates

def design(args,variant=0):
    version,line,masks,repeat=args
    name,address,block,use,trade,department,modules,empty,_=line
    door,level=map(int,name.split('_'))
    origin=np.asarray(masks.shape[::-1])//2
    r=SimpleNamespace(door=door,level=level,origin=origin,hw=origin[0]*C,hd=origin[1]*C,
                      block=block,use=use,trade=trade,variant=variant)
    compact=block=='core'
    area=float(empty)
    quota=(3 if area>55 else 2) if compact else (6 if area>260 else 4)
    if trade!='-' and block=='tower':quota=9
    if version=='Classic' and area>80:quota+=2
    if repeat:quota+=2 if compact else 3
    if use=='vacant':quota=1
    if variant and compact and area>31:quota+=variant%3
    if not repeat and use in ('flat','store','entry') and int(modules)>=8:quota=1
    bed=masks.copy()
    network=components(bed)
    placed=[]
    for unit,target in locate(r):
        if len(placed)>=quota:break
        if any(old[0]==unit for old in placed) and not (quota>8 and unit in ('glass','studio','stack','weave','screen')):continue
        found=options(r,bed,unit,target)
        seen=[]
        for _,x,y,ix,iy,t in found:
            if any(abs(x-i)+abs(y-j)<9 for i,j in seen):continue
            seen.append((x,y))
            if len(seen)>4:break
            blockmask=bed.copy()
            blockmask[y-iy+1:y+iy,x-ix+1:x+ix]=6
            if not reachable(network,blockmask,set()):continue
            bed=blockmask
            placed.append((unit,round((x-origin[0])*C,3),round((y-origin[1])*C,3),t,r.palette))
            # Non-solid breathing space between separate pieces.
            bed[max(0,y-iy-5):y+iy+6,max(0,x-ix-5):x+ix+6]=np.where(
              bed[max(0,y-iy-5):y+iy+6,max(0,x-ix-5):x+ix+6]==0,5,
              bed[max(0,y-iy-5):y+iy+6,max(0,x-ix-5):x+ix+6])
            break
    return placed

def raster(original,placed):
    out=original.copy()
    cy,cx=np.array(out.shape)//2
    for i,(item,x,y,t,style) in enumerate(placed):
        dx,dy=np.array(SIZES[item][::1 if t%2==0 else -1])*.5
        u0,u1=[round(cx+k/C) for k in (x-dx,x+dx)]
        v0,v1=[round(cy+k/C) for k in (y-dy,y+dy)]
        patch=out[v0:v1+1,u0:u1+1]
        assert not patch.any(),(item,x,y,t)
        patch[:]=6+i%3
    return out

def pairs(dest,seq):
    # The eight-centimetre plans stay in the drawing's true metre scale.
    colors=np.array([[240,244,247],[44,56,60],[156,165,174],[85,69,55],[158,138,122],[176,208,217],[177,112,42],[139,70,40],[53,114,87]],'u1')
    for j in range(0,len(seq),12):
        canvas=np.full((4*372,3*598,3),252,'u1')
        for k,(name,original,revised) in enumerate(seq[j:j+12]):
            x=k%3*598;y=(k//3)*372
            for m,ox in [(original,6),(revised,300)]:
                factor=min(286/m.shape[1],302/m.shape[0])
                img=cv2.resize(colors[m],None,fx=factor,fy=factor,interpolation=cv2.INTER_NEAREST)
                oy=y+41+(303-img.shape[0])//2;xx=x+ox+(286-img.shape[1])//2
                canvas[oy:oy+img.shape[0],xx:xx+img.shape[1]]=img
            cv2.putText(canvas,name+'   before / after',(x+14,y+26),cv2.FONT_HERSHEY_SIMPLEX,.6,(69,65,52),1,cv2.LINE_AA)
        cv2.imwrite(str(dest/f'plate-{j//12+1}.png'),canvas)
def compose(cache,survey,report,dest,work):
    dest.mkdir(exist_ok=True,parents=True);work.mkdir(exist_ok=True,parents=True)
    for version in ('Union','Classic'):
        ab=work/version
        ab.mkdir(exist_ok=True)
        groups=[]
        for ext in ('sets','occupied'):
            groups.extend([line.replace('/','_').split() for line in (report/f'{version}.{ext}').read_text().splitlines()])
        required=set(sum(groups,[]))
        lines=list(csv.reader((survey/f'{version}.tsv').open(encoding='utf8'),delimiter='\t'))
        frames=np.load(cache/f'{version}.npz',allow_pickle=False)
        B=Batch()
        same=defaultdict(list);before=defaultdict(list);proof=[]
        count,modules=0,Counter()
        desks=read_desks(DATA)
        with (ab/'renovation.tsv').open('w',encoding='utf-8') as table,(ab/'layout.tsv').open('w',encoding='utf-8') as layout,ProcessPoolExecutor(max_workers=7) as pool:
            jobs=[(version,row,frames['m'+row[0]],row[0] in required) for row in lines]
            for job,placed in zip(jobs,pool.map(design,jobs,chunksize=6)):
                ver,row,mask,rep=job
                name,address,block,use,trade,department,n,empty,_=row
                door,level=map(int,name.split('_'))
                pose=frames['p'+name]
                floor=Floor(0,0,pose,door,level,0,0,block,use)
                old=frames['a'+name]
                def overlaps(plan):
                    pts=list(old)+[(x,y) for _,x,y,_,_ in plan]
                    if len(pts)<3:return False
                    matches=same.get(fingerprint(pts),[])
                    return any(q.split('_')[0]!=str(door) for q in matches)
                for revision in range(1,21):
                    if not overlaps(placed):break
                    other=design(job,revision)
                    if len(other)+len(old)>=3 and not overlaps(other):
                        placed=other
                        break
                result=raster(mask,placed)
                if rep:proof.append((name,mask,result))
                if placed:count+=1
                if len(old)>=3:before[fingerprint(old)].append(name)
                anchors=list(old)
                if block=='tower':
                    cy,cx=np.array(mask.shape)//2
                    # Fit only above the actual solid floor. Do not hang a
                    # pendant in atria, penthouses or ground level foyers.
                    lighted=1<level<max(int(t[0].split('_')[1]) for t in lines if t[0].startswith(str(door)+'_'))
                    finish=door%6
                    cut=door%4 if door not in (5,15) else (1 if door==5 else 0)
                    for y in range(51,min(cy-74,121),4):
                        start=result[y-18:y+19,cx-14:cx+15]
                        if np.all((start==0)|(start==5)):
                            threshold_key=('vestibule',finish,cut,lighted)
                            part=B.family(threshold_key,lambda:threshold(finish,cut,lighted))
                            B.put(part,pose=floor.affine(0,(y-cy)*C),kind=17,solid=False,exposure=0.)
                            print(name,'vestibule',0,(y-cy)*C,cut,finish,lighted,sep='\t',file=layout)
                            break
                for unit,x,y,t,style in placed:
                    angle=t*np.pi*.5
                    matrix=floor.affine(x,y,angle)
                    obj=B.family((unit,style),lambda:fit(unit,style))
                    B.put(obj,pose=matrix,kind=18,exposure=0.)
                    modules[unit]+=1
                    anchors.append((x,y))
                    print(name,unit,x,y,t,style,*np.round(matrix[[3,11,7]],3),sep='\t',file=layout)
                if len(anchors)>=3:same[fingerprint(anchors)].append(name)
                print(name,address,block,use,trade,len(old),len(placed),','.join(u[0] for u in placed),sep='\t',file=table)
                if rep and not placed:print('review',version,name,address,empty)
        def duplicate(d):return [ids for key,ids in d.items() if len({n.split('_')[0] for n in ids})>1]
        leftovers=duplicate(same)
        print('edition',version,'refitted',count,'before',len(duplicate(before)),'remaining',len(leftovers),'placements',sum(modules.values()))
        print('modules',modules)
        with (ab/'remaining.tsv').open('w') as f:
            for ids in leftovers:print(*ids,sep='\t',file=f)
        pairs(ab,proof)
        B.write(dest/('Rooms'+version+'.rdg'))
if __name__=='__main__':compose(*map(Path,sys.argv[1:]))
