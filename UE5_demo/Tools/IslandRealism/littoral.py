"""Rebuild the playable coast, footways, chart relief and contour lines
from the same centimetre survey. Keep all stock traffic checksums intact.
The overlay is shared by the three street layouts and is transparent over
the rest of the original maps.
"""
import struct
import numpy as np
import cv2
from region import crc,smooth,height,sample

def measured(p):return p.orig+np.rint((p.h-p.orig)*100.)*.01

def grid(block):
    # Match the world sample of the centre of a one-metre navigation cell.
    v=(np.arange(4096,dtype='f')+.5)*.5
    return cv2.remap(block,np.broadcast_to(v,(4096,4096)),np.broadcast_to(v[:,None],(4096,4096)),cv2.INTER_LINEAR)

def islands(h):
    count,labels,areas,_=cv2.connectedComponentsWithStats(np.uint8(h),connectivity=4)
    largest=int(np.argmax(areas[1:,cv2.CC_STAT_AREA])+1)
    return labels,largest,int(areas[largest,cv2.CC_STAT_AREA])

def exposed(p):
    """Only dry, uncovered ground with a walkable slope can acquire a new
    generic path. Explicit paved roads, gates, fences and water surfaces win.
    """
    h=measured(p)
    grade=np.hypot(*np.gradient(h,2.))
    natural=grid(np.uint8((h>.82)&(grade<.49)&(h>p.orig+.45))*255)>225
    natural&=(p.cost==0)&(p.nav==255)&(p.clear==0)&(p.roof==0)&(p.roofs!=1)&(p.felling==0)
    # Remove isolated slivers between rocks, and retain enough room for a
    # character's shoulders at the edge of each sloping promontory.
    natural=cv2.morphologyEx(natural.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'))
    natural=cv2.erode(natural,np.ones((3,3),'u1'))
    p.nav[natural!=0]=4
    p.stats['walkable_banks']=int(np.count_nonzero(natural))

def verify(p):
    h=measured(p)
    shores,main,size=islands(h>.42)
    p.stats['mainland_m2']=4*size
    # Test both route files. Survey and Classic use the same Route.bin.
    log=[]
    for variant in ('Lanwan','Classic'):
        base=p.cost if variant=='Lanwan'else np.fromfile(p.data/variant/'Route.bin','u1').reshape(4096,4096)
        _,old,area=islands(base>0)
        can_go=np.where(p.nav==255,base,p.nav)
        connected,big,total=islands(can_go>0)
        p.stats['connected_walk_cells.'+variant]=total
        for j,(name,s) in enumerate(p.sites[:6]):
            x,y,z=s.origin
            ix,iy=np.floor(s.origin[:2]+1024.).astype(int)
            r=392
            a,b=max(0,ix-r),max(0,iy-r)
            v,u=np.where(base[b:iy+r,a:ix+r]>0)
            before=float(np.min(np.hypot(u+a-1023.5-x,v+b-1023.5-y)))
            cell=connected[iy,ix]
            u,v=np.rint((s.origin[:2]+1024.)*.5).astype(int)
            at=float(height(h,[[x,y]])[0])
            assert shores[v,u]==main and abs(at-z)<.26,(variant,j,'land',at,z)
            assert cell==big and can_go[iy,ix],(variant,j,'route',cell,big)
            circle=connected[iy-2:iy+2,ix-2:ix+2]==big
            v,u=np.where(circle)
            nearest=float(np.min(np.hypot(u+ix-1025.5-x,v+iy-1025.5-y)))
            assert nearest<=.71,(variant,j,nearest)
            log.append([variant,2380+j,name,round(before,3),round(nearest,3),
                        round(at,3),round(z,3),total,size*4])
        p.stats['landmark_checks']+=6
    for key in ('airport_bridge','rail_bridge','packetrd','fastlink','base_road'):
        for suffix in ('','_walk'):
            pts=p.harbour_paths[key+suffix].reshape(-1,3)
            d=np.diff(pts,axis=0)
            track=(pts[:-1,None,:]+d[:,None,:]*np.arange(0.,1.,.125)[None,:,None]).reshape(-1,3)
            z=height(h,track[:,:2])
            diff=track[:,2]-z
            assert float(np.min(z))>.52,(key,suffix,'sea',z.min())
            gap=sample(connected,track[:,:2])!=big
            assert not np.any(gap),(key,suffix,'break',track[gap][:8])
            print('coast path',key+suffix,'land min',round(float(z.min()),3),
                  'max depth',round(float(diff.max()),3),'surface above',round(float(-diff.min()),3))
            p.stats['dry_route_samples']+=len(diff)
    with (p.out.parent/'WalkConnections.tsv').open('w',encoding='utf-8')as f:
        print('layout','id','place','before_m','now_m','land_z','door_z','walk_set','mainland_m2',sep='\t',file=f)
        for row in log:print(*row,sep='\t',file=f)

def streets(p):
    exposed(p)
    verify(p)

def contours(h):
    # Kind 2 is the original road network. It is retained by the viewer.
    lines=[]
    for level in [-8.,.04]+list(range(10,int(h.max())+1,10)):
        coast=level<2.
        kind=1 if level<0 else 0 if coast else 3 if level%50 else 4
        contours,_=cv2.findContours((h>=level).astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
        for poly in contours:
            if cv2.arcLength(poly,True)<(11. if coast else 41.):continue
            loop=cv2.approxPolyDP(poly,.73 if coast else 1.01,True).reshape(-1,2)
            if len(loop)<3:continue
            # The line lies between the last dry sample and the next one.
            x,y=loop.T
            z=h[y,x]
            dx=(h[y,(x+1).clip(max=2048)]-h[y,(x-1).clip(min=0)])*.5
            dy=(h[(y+1).clip(max=2048),x]-h[(y-1).clip(min=0),x])*.5
            a=np.minimum((z-level)/(dx*dx+dy*dy+.0001),.98/np.maximum(np.hypot(dx,dy),.01))
            pts=loop-np.stack([dx*a,dy*a],axis=1)
            points=np.rint(np.vstack([pts,pts[:1]])*8.).clip(0,16384).astype('<u2')
            assert len(points)<32768
            lines.append(struct.pack('<ii',kind,len(points))+points.tobytes())
    assert 0<len(lines)<8192
    return struct.pack('<i',len(lines))+b''.join(lines)

def chart(p,key):
    h=measured(p)
    # Blend only surveyed differences with the chosen original chart.
    shade=grid(h)
    new=(np.abs(shade-grid(p.orig))>1.7)
    a=grid(np.uint8(np.abs(p.orig-h)>1.2)*255)
    alpha=cv2.GaussianBlur(cv2.dilate(a,np.ones((7,7),'u1')),(0,0),1.6)
    dy,dx=np.gradient(h,2.)
    brightness=grid(np.clip(.88+.36*dx+.41*dy,.57,1.27))
    bright=brightness*np.clip(1.+.0047*shade,.94,1.45)
    overlay=np.zeros((4096,4096,4),'u1')
    # BGRA. The deep ocean tone matches the stock hydrographic chart.
    for j,v in enumerate([72,94,71]):
        overlay[:,:,j]=np.uint8(v*bright)
    overlay[shade<.03,:3]=(68,62,32)
    overlay[shade< -6.,:3]=(52,44,22)
    overlay[:,:,3]=np.where(new,255,alpha)
    overlay[(p.nav==1)]=(138,164,169,255)
    overlay[(p.nav==2)]=(119,126,125,238)
    overlay[(p.nav==3)]=(147,157,137,205)
    overlay[(p.roofs==1)&(p.clear!=0)]=(140,166,168,231)
    for j,i in getattr(p,'freshwater',[]):
        open_water=p.nav[j,i]==0
        overlay[j[open_water],i[open_water]]=(132,106,54,255)
    for block in p.blocks:
        pts=np.rint(block[1:].reshape(-1,2)*.01+1024.).astype(np.int32)
        cv2.fillConvexPoly(overlay,pts,(149,164,169,240),cv2.LINE_AA)
    # Airfield markings follow the real 1,200 m strip and three taxiways.
    # These are chart ink, independent of the route costs on the runway.
    s=p.sites[2][1]
    def patch(u,v,w,d,c):
        pts=np.int32([np.rint(s.xy(u+x*w*.5,v+y*d*.5)+1024.) for x,y in
                     ((-1,-1),(1,-1),(1,1),(-1,1))])
        cv2.fillConvexPoly(overlay,pts,(*c,255),cv2.LINE_AA)
    for x in (-137.,.0,137.):patch(x,179.,19.,68.,(131,161,175))
    patch(.0,233.,1200.,46.,(151,158,154))
    for y in (211.,255.):patch(.0,y,1200.,2.,(181,207,215))
    for x in (-567.,567.):
        for y in (217.,223.,229.,237.,243.,249.):patch(x,y,25.,3.,(202,223,229))
    for j in range(22):patch(-525.+j*50.,233.,24.,3.,(202,223,229))
    if hasattr(p,'flights'):
        from flightpath import bases,TAXI
        s=bases(p)[1]
        patch(TAXI[1],-61.,24.,91.,(131,161,175))
        patch(.0,.0,748.,37.6,(151,158,154))
        for y in (-18.,18.):patch(.0,y,748.,1.7,(181,207,215))
        for x in (-357.,357.):
            for y in (-14.,-9.,-4.,4.,9.,14.):patch(x,y,23.,2.2,(202,223,229))
        for x in range(-306,307,34):patch(float(x),.0,17.,2.,(202,223,229))
    overlay[overlay[:,:,3]==0]=0
    ok,png=cv2.imencode('.png',overlay,[cv2.IMWRITE_PNG_COMPRESSION,5])
    assert ok
    data=contours(h)
    (p.out/'Coast.png').write_bytes(png.tobytes())
    (p.out/'Coast.rdg').write_bytes(struct.pack('<iIII',16001,key,crc(png),crc(data))+data)
    p.stats['coastlines']=struct.unpack_from('<i',data)[0]
