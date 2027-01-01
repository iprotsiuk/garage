from form import *
from skin import WS_B,WS_T,RG_B,RG_T
d=np.load('all.npz'); rng=np.random.default_rng(0); PB,GB,PG,GG=[],[],[],[]; g=0
for k in 'BGR':
    for s in (1,-1):
        P=d[k].astype(float); P=P[P[:,0]*s>-.02]; P[:,0]=abs(P[:,0]); P=P[good(k,s,P)]; x,y,z=P.T
        gl=(y>9.0)&(z<-7)&(z>-24.6)&(x<7.6); near=(y>8.45)&(z<-6.6)&(z>-25.)&(x<7.9)
        body=~near; body&=~((y<2.4)&(x<7)); 
        for i in (0,1):
            rho,_=flare(z,y,i); body&=~((rho<.12)&(x>4))
        c=cells(P[body],k,s); PB.append(c); GB.append(np.full(len(c),g)); q=P[gl&(y>9.15)]; 
        if len(q)>500: c=cells(q,k,s); PG.append(c); GG.append(np.full(len(c),g))
        print(k,s,len(PB[-1])); g+=1
np.savez('cells.npz',PB=np.concatenate(PB),GB=np.concatenate(GB),PG=np.concatenate(PG),GG=np.concatenate(GG))
