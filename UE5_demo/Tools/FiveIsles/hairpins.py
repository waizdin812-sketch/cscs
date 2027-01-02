"""Public turnaround at a surveyed village forecourt or ferry parking apron.

Only for passenger routing beyond the last drop-off. An owner entering a
drive has their own pull-out track, and a driver on a through road uses
the junction on the other side of the district.
"""
from pathlib import Path
import sys
import numpy as np
from motorgraph import chain,unit,cross,eased,check,sample,axis,heading

def returning(inward,outward,radius,back,shift):
    """Return to the opposite lane in a continuous arc, in metres."""
    p=inward.xyz[-1]
    q=outward.xyz[0]
    forward=unit((inward.last-outward.first)[:2])
    right=cross(forward)
    centre=(p+q)*.5
    bend=centre[:2]+forward*back+right*shift
    halves=[]
    n=41
    for first,sign in ((p,1.),(q,-1.)):
        v=first[:2]-bend
        t=np.linspace(.0,1.,n)
        xy=bend+np.outer((v@forward)*(1.-t),forward)+np.outer((v@right)*(1.-eased(t))+sign*radius*eased(t),right)
        z=first[2]+(centre[2]-first[2])*eased(t)
        halves.append(np.c_[xy,z])
    turn=np.linspace(.0,np.pi,49)[1:-1]
    end=bend+np.outer(np.sin(turn)*radius,forward)+np.outer(np.cos(turn)*radius,right)
    return np.vstack((halves[0],np.c_[end,np.full(len(end),centre[2])],halves[1][::-1]))

def catalogue(arms,lanes,out):
    from feeders import ALL,setback
    with (out/'arcs.views').open('w') as f,(out/'trials.tsv').open('w') as g:
        print('qa183\twheel\t0\t0\t0\t0\t12\t0',file=f)
        for name in sorted(ALL-{'cutoff'}):
            street=arms[name]
            ja=lanes[name+'+']
            jb=lanes[name+'-']
            k=0
            for back in (9.42,10.82,8.71,7.72,12.61,13.66):
                for radius in (3.09,3.38,3.71,4.15):
                    for shift in (.0,-.72,.72,-1.38,1.38):
                        raw=returning(ja,jb,radius,back,shift)
                        length=chain(raw)
                        angle=np.unwrap(np.radians(heading(axis(raw))))
                        yaw=(np.interp(length+1.42,length,angle)-np.interp(length-1.42,length,angle))/2.84
                        peak=float(np.max(abs(yaw)))
                        if peak>.344:continue
                        code=name+'#'+str(k)
                        k+=1
                        print(code,name,radius,back,shift,round(peak,4),*raw[0].round(3),*raw[len(raw)//2].round(3),
                              round(street.half,3),file=g,sep='\t')
                        check(f,code,raw,.488)
            print(name,k,'aprons',*ja.xyz[-1].round(3),street.half)
if __name__=='__main__':
    from feeders import motorways,extended,ALL
    arms,roads=motorways(Path(sys.argv[1]))
    catalogue(arms,extended(arms,roads,ALL),Path(sys.argv[2]))
