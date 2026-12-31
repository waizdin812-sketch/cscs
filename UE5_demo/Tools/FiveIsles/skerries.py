"""Wind, fissures and stacks in local along-shelf coordinates."""
import numpy as np

def erode(u,v,noise,index):
    gen=np.random.default_rng(index*17419+2911)
    a,b=gen.uniform(.32,.75),gen.uniform(-.6,.6)
    def cliff(x,y,w,h,p=1.7):
        return 1.-(np.abs(x/w)**p+np.abs(y/h)**p)**(1./p)
    n=index%7
    if n==0: # fan of thin cusps with offshore breaks
        k=cliff(u,v-.92*u*u+.45,.98,.52,1.38)
        k=np.maximum(k,cliff(u+.32,v+.38*u-.49,.44,.2))
    elif n==1:
        k=cliff(u,v,.95,.72,2.95)
        k=np.minimum(k,-cliff(u-.42,v-.51,.32,.68,1.4))
    elif n==2:
        k=cliff(u,v-.19*u-u*u*.52,1.,.33,2.42)
        k=np.maximum(k,cliff(u-.37,v+.58,.43,.17))
    elif n==3:
        k=cliff(u,v,1.,.92)
        k=np.minimum(k,-cliff(u-.31,v-.48,1.,.49,2.11))
    elif n==4:
        k=cliff(u+.38,v-.65*u,.58,.61,2.74)
        k=np.maximum(k,cliff(u-.54,v-.126,.38,.45,1.31))
    elif n==5:
        k=cliff(u,v-.32*np.sin(u*4+.78),1.03,.57,1.83)
    else:
        k=np.maximum(cliff(u-.14,v+.38,1.,.52,2.47),cliff(u+a,v-b,.42,.88,1.55))
    for j in range(1+index%3):
        k=np.maximum(k,cliff(u+gen.uniform(-1.2,1.2),v-gen.uniform(.92,1.48),
                  gen.uniform(.042,.23),gen.uniform(.12,.32),gen.uniform(1.16,2.83)))
    return k+noise(78)*.096+noise(32)*.091+noise(13)*.052
