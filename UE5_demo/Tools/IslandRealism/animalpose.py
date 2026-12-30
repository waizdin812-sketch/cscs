"""Local joint frames for neck and head movement in the smallholding."""
import numpy as np

def move_to_joint(model,pivot):
    # Recorder axes are X, Z, Y. Keep texture coordinates and normals in
    # the animal's frame, so a surface mark can't slide as the head turns.
    x,y,z=pivot
    for vertices,_ in model.parts.values():
        vertices[:]=[(a-x,c-z,b-y,*attr) for a,c,b,*attr in vertices]
    return model

def recolour(model,slot,first,paint):
    # Sample the coat at a shared point, not once per polygon. Adjacent
    # parts of the same shoulder retain a continuous irregular marking.
    vertices=model.parts[slot][0]
    for i in range(first,len(vertices)):
        x,z,y,nx,nz,ny,r,g,b,u,v=vertices[i]
        vertices[i]=(x,z,y,nx,nz,ny,*paint(x,y,z),u,v)

def mount(t,body,detail,head,pivot,model,speed,mode,phase):
    import machinery
    # The head and the fixed body share a streaming cell as well as a
    # pivot. Quantise once before snap-to-cell, like IslandRegion.inl.
    from region import Local
    joint=t.sub(*pivot)
    xyz=np.rint(joint.origin*100.)
    # Python and UE break exact half-cell ties differently. Nudge a
    # joint on a boundary one centimetre, moving all three parts.
    xyz[:2]+=(xyz[:2]%3200==1600)
    joint=Local(t.scene,xyz*.01,joint.angle)
    reach=422 if model<28 else 169
    joint.put(body,10 if model<28 else 1,model<28)
    if detail is not None:joint.put(detail,1)
    machinery.spin(joint,model,lambda:head,speed,mode,1.,reach,phase)
    t.scene.stats['animal_motion']+=1
