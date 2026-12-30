"""Space out repeated faces among *unassigned* visitors.

A pair of people who sit on one bench or queue together should use
different actors. Also check the length of a walk, not just its start.
Leave authored staff, residents, uniforms, schedules and clothing intact.
"""
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree

# Ordinary clothes from the installed visitor meshes, without uniforms
# or job-specific equipment. Original residents are cast by the life system.
CLOTHES=(18,4,20,17,3,19)

def arrange(p):
    roles=sorted(getattr(p,'free_cast',()))
    if not roles:return
    allroles=set(roles)
    clips=np.asarray(p.activity,dtype=float)
    ids=clips[:,8].astype('i')
    old=ids.copy()
    samples=[]
    owners=[]
    for i,entry in enumerate(clips):
        if entry[7]>=30:continue
        a,b=entry[:3],entry[3:6]
        n=int(np.ceil(np.linalg.norm(b-a)/1.79))
        samples.append(np.linspace(a,b,n+1))
        owners.extend([i]*(n+1))
    points=np.vstack(samples)
    points[:,2]*=3.
    # Repeated samples on a common path count as one neighbour.
    hits=cKDTree(points).query_pairs(12.,output_type='ndarray')
    if not len(hits):return
    a,b=hits.T
    delta=points[a]-points[b]
    d2=np.einsum('ij,ij->i',delta,delta)
    a,b=np.asarray(owners)[hits].T
    simultaneous=np.minimum(clips[a,10],clips[b,10])-np.maximum(clips[a,9],clips[b,9])
    use=(a!=b)&(simultaneous>0)
    a,b,d2=a[use],b[use],d2[use]
    weights=np.minimum(simultaneous[use]/6.,1.)/(.69+d2)**1.37
    # Prefer a different seated companion and adjacent pair of walkers.
    weights*=np.where(clips[a,7]==clips[b,7],1.46,1.)
    neighbours=defaultdict(dict)
    for u,v,w in zip(a,b,weights):
        if u not in allroles and v not in allroles:continue
        if w>neighbours[u].get(v,.0):neighbours[u][v]=neighbours[v][u]=float(w)
    order=sorted(roles,key=lambda i:(-sum(neighbours[i].values()),i))
    for cycle in range(4):
        for i in (order if cycle%2==0 else reversed(order)):
            penalty=defaultdict(float)
            for v,w in neighbours[i].items():penalty[ids[v]]+=w
            offset=(i*17+i//7+i//11)%len(CLOTHES)
            choices=CLOTHES[offset:]+CLOTHES[:offset]
            pick=min(choices,key=lambda tag:penalty[tag]+(.0 if old[i]==tag else .00051))
            ids[i]=pick
    for i in roles:
        assert p.activity[i][7]<30
        p.activity[i]=(*p.activity[i][:8],int(ids[i]),*p.activity[i][9:])
    def repeats(tags):
        return sum(u<v and w>.1 and tags[u]==tags[v] for u,a in neighbours.items() for v,w in a.items())
    p.stats['visitors_cast']=len(roles)
    p.stats['repeated_faces_before']=int(repeats(old))
    p.stats['repeated_faces_after']=int(repeats(ids))
    print('visitor casting',len(roles),'close repeat pairs',repeats(old),repeats(ids))
