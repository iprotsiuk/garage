"""The outer shape of the car: distances from a line inside it, on a grid of directions. build.py takes pos() from here.
Run as a script it makes a first, soft shape from all.npz, the points of the three scans lined up with the car. detail.py and panels.py sharpen it. The scans stay with the owner."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from matplotlib.path import Path
H,Z0,Z1=5.2,-27.,2.4
NU,NF,NT=300,46,121                     # along the axis, in each fan, around (from straight down to straight up)
NTOT=NU+2*NF
def dirs(n=None):
    t=np.linspace(-np.pi/2,np.pi/2,n or NT); u=np.arange(NTOT)
    z=np.interp(u,[NF,NF+NU-1],[Z0,Z1]); phi=np.where(u<NF,-(NF-u)/NF*np.pi/2,np.where(u>=NF+NU,(u-NF-NU+1)/NF*np.pi/2,0))
    return z,phi,t
def pos(R):
    z,phi,t=dirs(R.shape[1]); c=np.cos(phi)[:,None]
    return np.stack([R*c*np.cos(t),H+R*c*np.sin(t),z[:,None]+R*np.sin(phi)[:,None]],-1)
def param(P):
    x,y,z=abs(P[:,0]),P[:,1]-H,P[:,2]; e=np.where(z<Z0,z-Z0,np.where(z>Z1,z-Z1,0)); q=np.hypot(x,y)
    phi=np.arctan2(e,q); u=np.where(e<0,NF+phi/(np.pi/2)*NF,np.where(e>0,NF+NU-1+phi/(np.pi/2)*NF,NF+(z-Z0)/(Z1-Z0)*(NU-1)))
    return u,(np.arctan2(y,x)/np.pi+.5)*(NT-1),np.hypot(q,e)
WS_B=lambda x:(np.interp(x,[0,3,5,6.2,7.1],[-7,-7.15,-7.5,-7.9,-8.5]),np.interp(x,[0,3,5,6.2,7.1],[9.0,8.95,8.85,8.75,8.7]))
WS_T=lambda x:(np.interp(x,[0,3,5,6],[-11.75,-11.8,-11.95,-12.2]),np.interp(x,[0,3,5,6],[12.25,12.15,11.9,11.65]))
RG_T=lambda x:(np.interp(x,[0,3,4.8,5.8],[-19.3,-19.4,-19.8,-20.4]),np.interp(x,[0,3,4.8,5.8],[12.4,12.2,11.75,11.2]))
RG_B=lambda x:(np.interp(x,[0,3,5,6.4,7.2],[-24.75,-24.6,-24.2,-23.4,-21.9]),np.interp(x,[0,3,5,6.4,7.2],[9.5,9.45,9.35,9.2,9.1]))
def good(k,s,P):
    x,y,z=P[:,0],P[:,1],P[:,2]
    ok=(x<9.05)&(y>2.05)&(z<7.9)&(z>-32.4)
    ok&=~((y>8.2)&(z<-9.4)&(z>-12.7)&(x>7.3)); ok&=~((y>7.7)&(z<-9.8)&(z>-11.6)&(x>7.6))            # mirror and its foot
    ok&=~((y>8.75)&(z<-6.6)&(z>-18.3)&(x>5.9)&(y<11.9))                          # side windows
    ok&=~((y<12.9)&(z<-4.4)&(z>-11.9)&(x<7.0)&(y>8.0)&(z<-4.4-.055*x*x*0))       # cowl and windshield
    ok&=~((z<-19.2)&(z>-24.9)&(x<7.3)&(y>8.9)&(z<-19.2-.0*x)&~((x>6.7)&(z>-20.8)))  # rear window
    ok&=~((np.hypot(z+.4,y-3.1)<3.95)&(x>4)&(y<7.1)); ok&=~((np.hypot(z+23.3,y-3.05)<3.85)&(x>4))    # wheels
    ok&=~((z>5.6)&(x<4.7)&(y<5.75)); ok&=~((z>4)&(abs(x-6)<.75)&(abs(y-4)<.8))        # mouth and plate, fog holes
    ok&=~((z>1.)&(x>3.1)&(x<7.35)&(y>5.75)&(y<7.45)&(y<7.45))                   # headlights
    ok&=~((z<-27.6)&(x>3.5)&(x<7.5)&(y>6.1)&(y<8.2)); ok&=~((z<-29)&(x<3.8)&(y>5.75)&(y<7.6))   # taillights, rear plate
    ok&=~((z<-24.4)&(z>-25.8)&(y>8.4)&((abs(x-5.95)<.6)|(x<2.1)))                # covers, third brake light
    ok&=~((y>7.2)&(abs(z+16.2)<1.25)&(y<8.15)&(x>7.5))                           # door handles
    ok&=~((x>5.7)&(x<7.2)&(abs(z+27.3)<1)&(y>8)&(s<0))                           # antenna
    ok&=~((y<3.4)&(z<-28))
    if k=='B': ok&=(y<8.35)&~((s<0)&(z>.8)&(z<4))&~((z>4)&(s>0)&(x>1)&(y>5.6)); ok&=~((z<-29)&(y>5.4))&~((y>8)&(z>-7))
    if k=='G': ok&=(y>5.2)&~((z>-2.5)&(y<7.6)&(z<4.5))&~((z>-5)&(y<6.6)&(z<2.))
    if k=='R': ok&=((s<0)&(y>5.6)&(z>-3)&(x<6.8))|(z<-6)&~((y>8.6)&(z>-17.5))&((s>0)|(z<-14))&~((y>8.7)&(z>-25))
    return ok
if __name__=='__main__':
    d=np.load('all.npz'); keep=[]; w=[]
    for k in 'BGR':
        P=d[k].astype(float); x,y,z=abs(P[:,0]),P[:,1],P[:,2]
        ok=(x<9.05)&(y>1.7)&(z<7.9)&(z>-32.3)
        ok&=~((y>8.25)&(z<-9.6)&(z>-12.6)&(x>7.5))                               # mirrors
        ok&=~((y>8.55)&(z<-7)&(z>-18.1)&(x>5.7)&(y<11.95))                       # side windows and pillars, set below
        ok&=~((y<12.9)&(z<-4.6)&(z>-11.9)&(x<7.35)&(y>1)&(z>-11.6-.0*x)&(z<-7+0*x))   # windshield
        ok&=~((z<-19.6)&(z>-24.6)&(x<7.2*np.sqrt(np.clip(1-((z+22)/2.75)**4,0,1))))   # rear window
        ok&=~((np.hypot(z+.35,(y-3.2))<3.8)&(x>4)&(y<7.0)); ok&=~((np.hypot(z+23.3,y-3.1)<3.75)&(x>4))
        ok&=~((z>6.2)&(x<4.6)&(y>3)&(y<5.6)&(k=='B'))                            # number plate and mouth
        ok&=~((z<-29.7)&(x<3.3)&(y>6)&(y<7.6))                                   # number plate, rear
        ok&=~((y>7.95)&(z<-23.4)&(z>-25.3)&(x>5.2)&(x<6.6)&(y>9.3))              # lid hinges
        if k=='B': ok&=(y<8.3)&~((P[:,0]<0)&(z>1)&(z<4)); ok&=~((z<-29.5)&(y>6))
        if k=='G': ok&=(y>7.3)&~((z>0.)&(x>6.8))&~(z>5.8)
        if k=='R': ok&=((z<-26.5)&(y>5.8))|((y>8.4)&(z<-17.9)&(z>-24)&(x>6))
        ok&=~((y<4.4)&(z<-30.4)&(k!='B'))
        keep.append(np.c_[abs(P[ok,0]),P[ok,1:]]); w.append(np.full(ok.sum(),1.))
    P=np.concatenate(keep); W=np.concatenate(w)
    syn=[]; s=np.linspace(0,1,40)
    for b,t,xb,xt,bul in ((WS_B,WS_T,7.0,5.9,.22),(RG_B,RG_T,7.15,5.7,.35)):
        for a in np.linspace(0,1,60):
            (z0,y0),(z1,y1)=b(a*xb),t(a*xt); L=np.hypot(z1-z0,y1-y0); n=np.array([abs(z1-z0),(y1-y0)*(1 if z0>z1 else -1)])/L
            q=4*bul*s*(1-s); syn.append(np.c_[a*(xb+(xt-xb)*s),y0+(y1-y0)*s+q*n[0],z0+(z1-z0)*s+q*n[1]])
    for z in np.arange(-18.4,-8.3,.09):
        y=np.linspace(8.75,min(12.0,8.75+(-7.9-z)*.78),50) if z<-8.4 else np.zeros(0)
        syn.append(np.c_[7.62-.40*(y-8.75)-.045*(y-8.75)**2-.02*np.clip(z+11,0,9),y,np.full(len(y),z)])
    for z in np.arange(-30.5,6,.1): x=np.linspace(0,6.9,60); syn.append(np.c_[x,np.full(60,1.95),np.full(60,z)])
    for x in np.linspace(0,4.4,40):                                              # nose between the lamps and the lip: no plate
        zf=7.55-.055*x*x*.9; y=np.linspace(3,5.5,25); syn.append(np.c_[np.full(25,x),y,zf-.05*(y-4.3)**2])
    for z in np.arange(-4.2,3.6,.09):                                            # across the wheel arches, from lip to lip
        y=np.linspace(2.,6.9,40); syn.append(np.c_[np.interp(z,[-4.2,-1,1.2,2.5,3.6],[8.55,8.68,8.72,8.55,8.15])-.05*np.clip(4.5-y,0,9)**2-.06*np.clip(y-5.5,0,9)**2,y,np.full(40,z)])
    for z in np.arange(-27.,-19.6,.09):
        y=np.linspace(2.1,6.7,40); syn.append(np.c_[np.interp(z,[-27,-25,-23,-19.6],[8.1,8.55,8.7,8.55])-.05*np.clip(4.5-y,0,9)**2-.05*np.clip(y-5.5,0,9)**2,y,np.full(40,z)])
    syn=np.concatenate(syn); np.save('syn.npy',syn); P=np.r_[P,syn]; isn=np.r_[np.zeros(len(W),bool),np.ones(len(syn),bool)]
    u,t,r=param(P); ui,ti=np.rint(u).astype(int).clip(0,NTOT-1),np.rint(t).astype(int).clip(0,NT-1)
    key=ui*NT+ti; o=np.lexsort((r,key)); key,r,isn=key[o],r[o],isn[o]; st=np.r_[0,np.flatnonzero(np.diff(key))+1]; en=np.r_[st[1:],len(key)]
    D=np.full(NTOT*NT,np.nan); C=np.zeros(NTOT*NT)
    for a,b in zip(st,en):
        q=r[a:b]; top=q[int((b-a)*.93)] if b-a>4 else q[-1]; m=q>top-.3; D[key[a]]=np.median(q[m]); C[key[a]]=min(1,m.sum()/6)
    D=D.reshape(NTOT,NT); 
    # smooth solve, a few rounds that trust outliers less
    N=NTOT*NT; I=np.arange(N).reshape(NTOT,NT); rows=[]; 
    def lap(axis):
        J=np.moveaxis(I,axis,0); n=J.shape[0]; a,b,c=J[:-2].ravel(),J[1:-1].ravel(),J[2:].ravel(); k=len(a); q=np.arange(k)
        return sp.csr_matrix((np.r_[np.ones(k),-2*np.ones(k),np.ones(k)],(np.r_[q,q,q],np.r_[a,b,c])),(k,N))
    Lu,Lt=lap(0),lap(1); m=I[:-1,:-1].ravel(); 
    j=np.arange(NTOT); 
    # up and down edges are symmetric: slope 0 across the middle plane
    e0=sp.csr_matrix((np.r_[np.ones(NTOT),-np.ones(NTOT)],(np.r_[j,j],np.r_[I[:,0],I[:,1]])),(NTOT,N)); e1=sp.csr_matrix((np.r_[np.ones(NTOT),-np.ones(NTOT)],(np.r_[j,j],np.r_[I[:,-1],I[:,-2]])),(NTOT,N))
    pole=[]
    for row in (0,NTOT-1):
        k=NT-1; pole.append(sp.csr_matrix((np.r_[np.ones(k),-np.ones(k)],(np.r_[np.arange(k),np.arange(k)],np.r_[I[row,:-1],I[row,1:]])),(k,N)))
    w0=np.where(np.isnan(D.ravel()),0,C); y=np.nan_to_num(D.ravel()); w=w0.copy()
    ph=dirs()[1]; q=np.tile(np.minimum(1/np.cos(ph).clip(.04),25),NT-2)
    Reg=2.6*(Lu.T@Lu)+2.6*(Lt.T@sp.diags(q)@Lt)+4*(e0.T@e0+e1.T@e1)+20*sum(p.T@p for p in pole)
    for it in range(7):
        x=sl.spsolve((sp.diags(w)+Reg).tocsc(),w*y); e=abs(x-y); w=w0/(1+(e/.09)**2)
    R=x.reshape(NTOT,NT); X=pos(R)
    # calm the hardtop's rear corners, where shiny paint left ripples
    from scipy.ndimage import gaussian_filter
    S=gaussian_filter(R,(5,2.2),mode=('nearest','mirror')); q=(1/(1+np.exp((8.95-X[...,1])/.12)))*(1/(1+np.exp((X[...,2]+17.6)/.3)))*(1/(1+np.exp((-24.0-X[...,2])/.3))); R=R*(1-q)+S*q
    S=gaussian_filter(R,(3,1.2),mode=('nearest','mirror')); q=np.exp(-((X[...,2]+20.2)/2.2)**4)*(X[...,1]>5); R=R*(1-q)+S*q
    # the badge sits where all directions meet: a smooth cap there
    X=pos(R); f=lambda x,y:np.stack([x**(2*a)*(y-5)**b for a in range(3) for b in range(5)],-1)
    r=np.hypot(X[...,0],X[...,1]-H); m=(X[...,2]>5)&(X[...,0]<3.6)&(X[...,1]>3.4)&(X[...,1]<7.3)&(r>.9); c=np.linalg.lstsq(f(X[m][:,0],X[m][:,1]),X[m][:,2],rcond=None)[0]
    z0,phi,t=dirs(); z0,sn=z0[:,None],np.sin(phi)[:,None]
    R0=R; X=pos(R0); r=np.hypot(X[...,0],X[...,1]-H); q=np.where(X[...,2]>5,np.exp(-(r/2.)**4),0)/(1+np.exp((4.1-X[...,1])/.12)); G=R0.copy()
    for _ in range(40): X=pos(G); G=G+np.where(q>.02,np.clip((f(X[...,0],X[...,1])@c-X[...,2])/np.maximum(sn,.5),-.5,.5)*.8,0)
    R=R0*(1-q)+G*q
    X=pos(R); S=gaussian_filter(R,(7,5),mode=('nearest','mirror')); q=1/(1+np.exp((1.5-X[...,2])/.5))/(1+np.exp((5.7-X[...,1])/.2))/(1+np.exp((X[...,0]-6.)/.4)); R=R*(1-q)+S*q
    X=pos(R); S=gaussian_filter(R,(5,3),mode=('nearest','mirror')); q=1/(1+np.exp((-6.4-X[...,2])/.4))/(1+np.exp((7.6-X[...,1])/.2))/(1+np.exp((X[...,0]-5.8)/.4)); R=R*(1-q)+S*q
    def calm(R,su,st,*box):                                                      # box: x, y and z from, to, and how soft its edges are
        X=pos(R); q=1
        for i,(lo,hi,e) in enumerate(box): q=q/(1+np.exp(np.clip((lo-X[...,i])/e,-50,50)))/(1+np.exp(np.clip((X[...,i]-hi)/e,-50,50)))
        return R*(1-q)+gaussian_filter(R,(su,st),mode=('nearest','mirror'))*q
    any_=(-1,99,1)
    for _ in range(2):
        R=calm(R,9,2.2,any_,(2.6,8.35,.15),(-19.4,-4.6,.4))                       # doors
        R=calm(R,10,2,any_,(8.8,11.7,.1),(-17.6,-9.3,.3))                         # side windows
        R=calm(R,7,2,any_,(5.2,8.4,.2),(-5.5,3.4,.4))                             # front fenders
        R=calm(R,7,2,any_,(5.2,9.0,.2),(-29.2,-18.5,.4))                          # rear fenders
        R=calm(R,8,4,(-1,5.7,.4),(8.4,10,.1),(-30.2,-25.2,.2))                    # trunk lid
        R=calm(R,7,4,(-1,5.2,.4),(11.9,13,.1),(-19,-12.6,.3))                     # roof
        R=calm(R,3.5,2.5,any_,(2.4,6,.2),(2.9,9,.3))                              # nose
        R=calm(R,3.5,2.5,any_,(2.6,6.2,.15),(-40,-27,.4))                         # tail
        R=calm(R,2.5,2,any_,(2.2,7,.3),(-31,8,.4))
    # the rear corners by the tail pipes: the scans hold shadows there, the bumper is smooth
    from scipy.ndimage import gaussian_filter1d
    for _ in range(3): R=calm(R,9,6,any_,(2.5,4.7,.2),(-40,-28.6,.3))
    # the smoothing above pinches the point of the nose again: lay the cap on it once more
    X=pos(R); r=np.hypot(X[...,0],X[...,1]-H); m=(X[...,2]>5)&(r>1.0)&(r<2.6)&(X[...,1]>4.1); f=lambda x,y:np.stack([x**(2*a)*(y-5)**b for a in range(3) for b in range(4)],-1)
    c=np.linalg.lstsq(f(X[m][:,0],X[m][:,1]),X[m][:,2],rcond=None)[0]; q=np.where(X[...,2]>5,1/(1+np.exp((r-1.5)/.13)),0); G=R.copy()
    for _ in range(40): X=pos(G); G=G+np.where(q>.01,np.clip((f(X[...,0],X[...,1])@c-X[...,2])/np.maximum(sn,.5),-.5,.5)*.8,0)
    R=R*(1-q)+G*q
    X=pos(R); r=np.hypot(X[...,0],X[...,1]-H); m=(X[...,2]<-28)&(r>.7)&(r<2); c=np.linalg.lstsq(f(X[m][:,0],X[m][:,1]),X[m][:,2],rcond=None)[0]; q=np.where(X[...,2]<-28,1/(1+np.exp((r-1.)/.1)),0); G=R.copy()   # and on the point of the tail
    for _ in range(40): X=pos(G); G=G-np.where(q>.01,np.clip((f(X[...,0],X[...,1])@c-X[...,2])/np.maximum(abs(sn),.5),-.5,.5)*.8,0)
    R=R*(1-q)+G*q; np.save('R.npy',R)
    np.save('R_v2.npy',R); X=pos(R); print(X.reshape(-1,3).min(0).round(2),X.reshape(-1,3).max(0).round(2))
