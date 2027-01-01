"""The outer shape as one smooth function on an egg round the car: wide soft bumps fitted to the three scans, and on top of them the flares round the wheels."""
import numpy as np, sys
from skin import good
H,ZM,A,RR=5.2,-12.3,15.,8.                       # the middle of the rays: height, place, how far they spread along the car; the egg's own radius
NU,NT=620,211
ARCH=((-.33,3.1,3.66,3.72),(-23.2,3.05,3.42,3.5))             # traced on the photo from the side
def pt(phi,t,R): c=np.cos(phi); return np.stack([R*c*np.cos(t),H+R*c*np.sin(t),ZM+(A+R)*np.sin(phi)],-1)
def rays(P):
    x,y,z=abs(P[...,0]),P[...,1]-H,P[...,2]-ZM; r=np.hypot(x,y); lo,hi=np.full(r.shape,-np.pi/2),np.full(r.shape,np.pi/2)
    for _ in range(45): m=(lo+hi)/2; f=(z-A*np.sin(m))*np.cos(m)-r*np.sin(m)>0; lo=np.where(f,m,lo); hi=np.where(f,hi,m)
    p=(lo+hi)/2; return p,np.arctan2(y,x),r*np.cos(p)+(z-A*np.sin(p))*np.sin(p)
_p=np.linspace(-np.pi/2,np.pi/2,4001); _r=np.interp(ZM+(A+RR)*np.sin(_p),[-30,-27,2,7],[8.,8.5,8.5,8.]); _w=np.hypot(_r,A*np.cos(_p)*1.); _s=np.r_[0,np.cumsum((_w[1:]+_w[:-1])/2)]
PHI=np.interp(np.linspace(0,_s[-1],NU),_s,_p); PHI[0],PHI[-1]=-np.pi/2+1e-4,np.pi/2-1e-4; TT=np.linspace(-np.pi/2,np.pi/2,NT)
def grid(R): a,b=np.meshgrid(PHI,TT,indexing='ij'); return pt(a,b,R)
def egg(phi,t): return pt(phi,t,np.full(np.shape(phi),RR))
def bumps(q,C,s):
    out=np.zeros((len(q),len(C)))
    for sg in (1,-1):
        d=((q[:,None,0]-sg*C[None,:,0])**2+(q[:,None,1]-C[None,:,1])**2+(q[:,None,2]-C[None,:,2])**2)/s**2; out+=np.exp(-d/2)
    return out
def centers(h):
    n=int(np.pi*8*18*4/h/h); i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i
    # even over the egg
    u=1-2*i/n; zz=np.linspace(-1,1,2001); k=np.sqrt((RR**2*(1-zz**2))*0+(A+RR)**2*(1-zz**2)+RR**2*zz**2)/1.; S=np.r_[0,np.cumsum((k[1:]+k[:-1])/2)]; w=np.interp((1-u)/2*S[-1],S,zz)
    q=np.stack([RR*np.sqrt(1-w*w)*np.cos(th),H+RR*np.sqrt(1-w*w)*np.sin(th),ZM+(A+RR)*w],-1); return q[q[:,0]>-.2]
def cells(P,k,s,h=.22):
    """One point for each small cube: the median of what one side of one scan saw there."""
    key=np.floor(P/h).astype(int)@np.array([1,1000,1000000]); o=np.argsort(key); P=P[o]; key=key[o]; st=np.r_[0,np.flatnonzero(np.diff(key))+1]; en=np.r_[st[1:],len(key)]; m=(en-st)>6
    return np.array([np.median(P[a:b],0) for a,b in zip(st[m],en[m])])
def flare(z,y,i):
    """How far from the edge of the arch, and which way round it (0 at the front, pi at the back)."""
    cz,cy,rz,ry=ARCH[i]; e=np.hypot((z-cz)/rz,(y-cy)/ry); return (e-1)*(rz+ry)/2,np.arctan2((y-cy)/ry,(z-cz)/rz)
sig=lambda v:1/(1+np.exp(-np.clip(v,-40,40)))
def solve(q,r,g,cs,extra=None,lam=(.02,.3),rounds=8,w0=None,off=.02):
    """cs: (spacing) of each layer of bumps. g: which scan each point is from; each scan may be shifted a little."""
    Bs=[bumps(q,C,h*1.25) for C,h in cs]; L=[np.full(B.shape[1],l) for B,l in zip(Bs,lam)]; E=extra if extra is not None else np.zeros((len(q),0))
    Cg=centers(9.); G=bumps(q,Cg,11.); G/=G.sum(1,keepdims=True); gs=np.unique(g[g>=0]); Gs=[G*(g==i)[:,None] for i in gs]
    M=np.concatenate(Bs+[np.ones((len(q),1)),E]+Gs,1); lamv=np.r_[np.concatenate(L),1e-6,np.full(E.shape[1],.4),np.full(len(gs)*len(Cg),off*len(q)/60)]; w0=np.ones(len(q)) if w0 is None else w0; w=w0.copy(); h_=g<0
    for _ in range(rounds):
        x=np.linalg.solve(M.T@(M*w[:,None])+np.diag(lamv),M.T@(w*r)); e=M@x-r; w=np.where(h_,w0,w0/(1+(e/.06)**2))
    k=sum(B.shape[1] for B in Bs); print('points',len(r),'median off',np.median(abs(e[g>=0])).round(3),'90%',np.quantile(abs(e[g>=0]),.9).round(3)); return x[:k],x[k],x[k+1:k+1+E.shape[1]],e
