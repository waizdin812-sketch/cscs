"""Keep residents on the upper side of the cut at the Fangcao forecourt."""
import numpy as np

def reroute(paths,out):
    changed=set()
    for j in (320,328):
        n,motor,start,end,pts=paths[j]
        assert (motor,start,end)==(0,153,154) and n>=14
        # Original samples are centimetres. Stay on the flat entrance
        # terrace until clear of the lip, then merge into the old walk.
        y=pts[:14,1]*.01
        assert np.all(np.diff(y)<0) and 619<y[0]<621 and 606<y[-1]<609
        xy=pts.copy()
        offset=.45 if j==328 else 0.
        xy[1:13,0]=np.interp(y[1:13],
            [y[-1],610.5,613.5,616.5,y[0]],
            [pts[13,0]*.01,400.8-offset,401.7-offset,402.6-offset,pts[0,0]*.01])*100.
        paths[j][4]=xy
        changed.add(j)
        print('meadow_terrace_%d'%j,*np.round(xy[:14].ravel()*.01,4),sep='\t',file=out)
    return changed
