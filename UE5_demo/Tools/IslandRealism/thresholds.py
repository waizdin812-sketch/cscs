"""Bridge the actual joint between the front walk and the terminal tile."""
from interchange import *
from porttown import trace

def apron(p):
    s=p.sites[2][1]
    g,b=Mesh(),Mesh()
    # Walkway ends at -69 mm, z=109. Hall begins at 0, z=37.
    # Landing width includes the capsule tangent on both sides of the
    # surveyed point. Dark ribbed indoor half and a brushed edge strip.
    for k,x in enumerate((-38.,0.,38.)):
        def band(mesh,m,c,l,r,y1,y2,z1,z2):
            mesh.face(m,c,[(x+l,y1,z1),(x+r,y1,z1),(x+r,y2,z2),(x+l,y2,z2)],normal=(0.,0.,1.))
        for a,h,u,v in [(-.471,.105,-.196,.119),(-.196,.119,.371,.119),(.371,.119,1.569,.034)]:
            band(g,8,COAL,-2.393,2.393,a,u,h,v)
            for sign in (-1,1):
                i=sign*2.393
                g.face(68,BRUSH,[(x+i,a,.006),(x+i,u,.006),(x+i,u,v),(x+i,a,h)],normal=(sign,.0,.0))
        for j in range(15):
            y=-.18+j*.113
            z=lambda q:.125-min(.081,max(.0,(q-.371)*.071))
            band(b,68,BRUSH if j in (0,5,14)else IRON,-2.379,2.379,y,y+.029,z(y),z(y+.029))
        for m in (-.68,.0,.68):
            trace(s,'terminal_sill_%d_%s'%(k,round(m*100)),[(x+m,-1.074,.112),(x+m,.0,.122),(x+m,2.,.039)])
    s.put(g,10,True);s.put(b,1)
