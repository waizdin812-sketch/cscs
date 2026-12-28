"""Compile the player-visible workday assets and the matching contact audit."""
from skeleton import *
import motion,tailor,sys,json
from collections import defaultdict

def run(folder,out):
    out.mkdir(exist_ok=True)
    anchors=pivots(folder)
    hands=[]
    tests=[]
    audit={}
    for i,p in enumerate(anchors):
        for lod in (0,1):
            orig=read_skin(folder,i,lod)
            include=visible(orig,p,i)
            dest=out/('Wardrobe%d_%d.bin'%(i,lod))
            with dest.open('wb') as stream:
                stream.write(struct.pack('<4i',13244,len(include),i,lod))
                stream.write(include.astype('u1').tobytes())
                for style in range(3):
                    mesh=tailor.fit(p,i,style,lod)
                    stream.write(struct.pack('<2i',len(mesh[0]),mesh[-1].size))
                    for a in mesh:stream.write(np.ascontiguousarray(a).tobytes())
                    if not lod and style==0:tests.append(mesh)
                    print('tailored',i,lod,style,len(mesh[0]),len(mesh[-1]))
            if lod==0:
                hands.append({})
                v=orig[0][:,:3]
                for s,h in [(-1,8),(1,14)]:
                    idx=include & (s*v[:,0]>30) & (((v-p[h])@unit(p[h]-p[h-1]))>3.7)
                    assert idx.sum()>60
                    hands[-1][s]=[a[idx] for a in orig[:3]]
    paths=(73,83,79,86,94,71,97,102,119,91,82,96,61,65,119,91)
    report=defaultdict(list)
    with (out/'OfficeMotion.bin').open('wb') as stream:
        stream.write(struct.pack('<ii',13243,len(paths)))
        for job,n in enumerate(paths):
            dest=np.empty((n,4,64,3,4),dtype='<f4')
            for m,p in enumerate(anchors):
                pads=[]
                soles=[]
                for i in range(n):
                    frame=motion.pose(m,p,job,i/n,hands[m])
                    dest[i,m]=frame
                    if job<=2:
                        for side in (-1,1):
                            pts=skin_points(hands[m][side],frame)
                            gaps,active=motion.pad_distance(pts,job>0 and side>0)
                            assert active.any(),('hand missed device',job,m,side,i)
                            pads.append(gaps[active].min())
                    elif job in (14,15):
                        for side in (-1,1):
                            pts=skin_points(hands[m][side],frame)
                            allowed=(105.99 if job==14 else 108.62)
                            assert pts[:,2].min()>allowed-.04,(m,job,side,i,pts[:,2].min())
                    if i%11==0:
                        pts=skin_points(tests[m],frame)
                        soles.append(pts[:,2].min())
                        if job in (0,1,2,3):
                            shoes=pts[(pts[:,2]<11)]
                            assert np.min(np.linalg.norm(shoes[:,:2],axis=1))>31,(m,job,'caster')
                        assert np.isfinite(pts).all()
                        for j in [3,4,5,7,8,9,10,11,13,14]:
                            assert norm(apply(frame[j],p[j])-apply(frame[parents()[j]],p[j]))<.001
                assert max(abs(np.array(soles)))<.02,(job,m,soles)
                report['sole_cm'].append([m,job,min(soles),max(soles)])
                if pads:
                    stats=np.round(np.percentile(pads,[0,5,50,95,100]),3).tolist()
                    print('contact_cm',m,job,stats)
                    report['key_and_mouse_gap_cm'].append([m,job,stats])
                final=motion.pose(m,p,job,1.,hands[m])
                assert np.max(abs(final-dest[0,m]))<.002
            # No employee is allowed to use the armed officer model. Retain
            # the palette stride for the stock resident animation reader.
            dest[:,3]=dest[:,0]
            assert np.isfinite(dest).all()
            stream.write(struct.pack('<i',n))
            stream.write(dest.tobytes())
    report['clip_frames']=paths
    (out/'motion.json').write_text(json.dumps(report,indent=1))
    print('workday',len(paths),'clips',sum(paths),'frames')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
