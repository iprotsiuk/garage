from form import *
from skin import WS_B,WS_T,RG_B,RG_T
D=np.load('cells.npz'); PB,GB,PG,GG=D['PB'],D['GB'],D['PG'],D['GG']
# ---- the body below the windows; under the cabin a calm lid, so the bumps have something to follow there
lid=np.array([(x,8.95-.012*x*x,z) for x in np.arange(0,6.6,.6) for z in np.arange(-24,-7.6,.6)]); low=np.array([(x,2.0+.0*x,z) for x in np.arange(0,6.6,.7) for z in np.arange(-29.,4.5,.8)])
from skin import pos
from scipy.spatial import cKDTree
O=pos(np.load('R2.npy')); O=O[::3,::4].reshape(-1,3); tr=cKDTree(O); 
from scipy.interpolate import griddata
m=tr.query(PB)[0]<.62; PB,GB=PB[m],GB[m]                                        # what lies deep inside is not the outside
arch=lambda z,y:np.minimum(flare(z,y,0)[0],flare(z,y,1)[0])
syn=[]                                                                          # across the wheels: from lip to lip
for z in np.arange(-4.4,3.7,.45):
    y=np.arange(2.2,6.7,.45); syn.append(np.c_[np.interp(z,[-4.4,-1,1.2,2.5,3.7],[8.45,8.46,8.42,8.25,7.9])-.05*np.clip(4.5-y,0,9)**2,y,np.full(len(y),z)])
for z in np.arange(-27.1,-19.4,.45):
    y=np.arange(2.2,6.5,.45); syn.append(np.c_[np.interp(z,[-27.1,-25,-23,-19.4],[7.9,8.35,8.45,8.42])-.05*np.clip(4.5-y,0,9)**2,y,np.full(len(y),z)])
syn=np.concatenate(syn); syn=syn[arch(syn[:,2],syn[:,1])<-.3]
far=cKDTree(PB).query(O)[0]>.5; X_=O[far]; X_=X_[~((X_[:,1]>8.6)&(X_[:,2]<-6.9)&(X_[:,2]>-24.6))]; X_=X_[~((arch(X_[:,2],X_[:,1])<.3)&(X_[:,0]>5.5))]
from scipy.interpolate import RegularGridInterpolator as RG, PchipInterpolator as PC, CubicSpline
# the nose, read off the scans by hand where number plate and shadows confuse them
nx,ny=np.array([0,2,3.6,5,6.4]),np.array([2.,2.6,3.3,4.,4.7,5.3]); NZ=RG((nx,ny),np.array([[6.45,6.72,7.0,7.22,7.35,7.34],[6.35,6.62,6.9,7.12,7.26,7.22],[6.05,6.3,6.6,6.85,7.05,7.05],[5.55,5.78,6.02,6.28,6.52,6.58],[4.7,4.92,5.2,5.45,5.68,5.75]]),method='cubic')
g_=np.array([(x,y) for x in np.arange(0,6.41,.4) for y in np.arange(2.,5.31,.3)]); NP=np.c_[g_,NZ(g_)]
# the lid and the sides go on past the tail; the tail itself is cut from them below
ex=[(x,8.72-.012*x*x-.0009*x**4-.42*k-.1*k*k,-30.4-.115*0*x-k) for x in np.arange(0,6,.5) for k in (.3,.8,1.3,1.8,2.4)]
sdx=PC([-34,-31.6,-30.6,-29.6,-28.6,-27.4],[5.2,6.55,6.95,7.2,7.5,7.98]); ex+=[(float(sdx(z)-.02*(y-5)**2),y,z) for z in np.arange(-33.5,-28.4,.5) for y in np.arange(3,7.4,.5)]; EX=np.array(ex)
m=~((PB[:,2]>4.9)&(PB[:,1]<5.4))&~((PB[:,2]<-28.6)&(PB[:,1]<8.75-.02*PB[:,0]**2-.12*0)&(PB[:,0]<9)); PB,GB=PB[m],GB[m]; X_=X_[(X_[:,2]>-28)&~((X_[:,2]>4.6)&(X_[:,1]<5.6)&(X_[:,1]>1.9))]
HP=np.r_[lid,syn,X_,NP,EX]; P=np.r_[PB,HP]; g=np.r_[GB,np.full(len(HP),-1)]; w=np.r_[np.ones(len(PB)),np.full(len(lid),.15),np.full(len(syn),3.),np.full(len(X_),.3),np.full(len(NP),3.),np.full(len(EX),2.)]
ph,t,r=rays(P); q=egg(ph,t)
# flares: a band of its own width round each arch, held out from the body
WID=(lambda a:np.interp(a,[0,.6,1.57,2.3,2.8],[1.0,1.05,1.08,1.0,.8]),lambda a:np.interp(a,[0,.6,1.57,2.3,3.1],[1.0,1.15,1.18,1.3,1.05]))
OUT=(lambda a:np.interp(a,[-.3,.3,.9,1.57,2.3,2.8,3.3],[.02,.18,.36,.46,.42,.24,.08]),lambda a:np.interp(a,[-.2,.3,.9,1.57,2.3,2.9,3.3],[.02,.18,.34,.42,.42,.32,.16]))
def flares(z,y):
    out=0
    for i in (0,1):
        rho,a=flare(z,y,i); a=np.where(a<-1.6,a+2*np.pi,a); w=WID[i](a); v=np.clip(rho,-.2,None)/w
        out=out+OUT[i](a)*(.85*sig((1-v)/.05)+.15*np.clip(1-v,0,1.1))
    return out
FL=lambda P:flares(P[...,2],P[...,1])*sig((P[...,0]-5.6)/.25)
CS=[(centers(4.2),4.2),(centers(2.2),2.2),(centers(1.5),1.5)]
def surf(CS,c,c0): return RR+c0+sum(np.concatenate([bumps(Q[i:i+2000],C,h*1.25) for i in range(0,len(Q),2000)])@cc for (C,h),cc in zip(CS,np.split(c,np.cumsum([len(C) for C,_ in CS])[:-1]))).reshape(NU,NT)
a,b=np.meshgrid(PHI,TT,indexing='ij'); Q=egg(a,b).reshape(-1,3)
c,c0,_,e=solve(q,r-RR-FL(P)*np.where(g<0,0,1),g,CS,None,lam=(.02,.15,2.),w0=w)
Rb=surf(CS,c,c0)
# ---- the part above the belt
O2=pos(np.load('R2.npy'))[::2,::3].reshape(-1,3); O2=O2[(O2[:,1]>9.05)&(O2[:,2]<-7.2)&(O2[:,2]>-24.6)]; m=cKDTree(O2).query(PG)[0]<.3; PG,GG=PG[m],GG[m]
low=np.array([(x,5.,z) for x in np.arange(0,8,.8) for z in np.arange(-23,-9,.8)])
P2=np.r_[PG,O2]; g2=np.r_[GG,np.full(len(O2),-1)]; w2=np.r_[np.ones(len(PG)),np.full(len(O2),.35)]; ph,t,r=rays(P2); CG=[(centers(4.2),4.2),(centers(2.2),2.2),(centers(1.5),1.5)]
cg,cg0,_,_=solve(egg(ph,t),r-RR,g2,CG,None,lam=(.05,.2,1.5),w0=w2); Rg=surf(CG,cg,cg0); 
def sidein(X): X=X.copy(); X[...,0]-=.22*sig((X[...,0]-7.6)/.33); return X         # the scans draw the car a little too wide: 1720 mm between the flares
Xb=grid(Rb); Rb=Rb+FL(Xb)
# the tail: a steep lid face under a small lip, a shelf, and the bumper that stands out below it
ZB_=PC([0,2,3.6,5,6.4,6.85,7.5,8.05,9],[-32.1,-32.02,-31.8,-31.4,-30.5,-30.,-28.6,-27.4,-25.]); ZL_=PC([0,2,3.6,5,6.4,7.,7.6,8.1,9],[-30.82,-30.8,-30.66,-30.2,-29.35,-28.7,-27.8,-26.8,-24.5])
LP=PC([5,6.4,7.,7.7,8.2,8.5,8.7,9.5],[-.12,-.07,-.03,.0,0.,-.02,-.03,-.03]); BP=PC([1,2.,2.7,3.0,3.4,3.8,4.3,5,5.9,7],[4.5,3.2,1.75,1.15,.58,.27,.08,0,.03,.12]); 
def ZT(x,y): c_=np.interp(x,[0,3,5,6.4,7.5],[6.08,6.1,6.2,6.35,6.5]); wd=np.interp(x,[0,2.8,5,6.4,7.5],[.05,.06,.1,.14,.2]); q=sig((y-c_)/wd); return (ZL_(x)+LP(y))*q+(ZB_(x)+BP(y))*(1-q)
lo,hi=np.full(Rb.shape,2.),np.full(Rb.shape,30.); 
for _ in range(40): mid=(lo+hi)/2; p_=grid(mid); f_=p_[...,2]-ZT(np.clip(p_[...,0],0,9),np.clip(p_[...,1],1,9.5))>0; lo=np.where(f_,mid,lo); hi=np.where(f_,hi,mid)
Rt=np.where(PHI[:,None]<-.35,(lo+hi)/2,99); kk=np.interp(grid(Rb)[...,1],[6.5,7.6,8.4],[.25,.5,.62]); h_=np.clip(.5+.5*(Rt-Rb)/kk,0,1); Rb=Rt*(1-h_)+Rb*h_-kk*h_*(1-h_)
Xb=grid(Rb); Xg=grid(Rg); up=(Xg[...,1]>8.3)&(Xg[...,2]>-25.6)&(Xg[...,2]<-6.2)
d_=np.where(up,Rg-Rb,-9); R=np.where(up,Rb+np.where(d_>0,d_,0),0)+np.where(up,0,Rb); X=grid(R); X=np.where((d_>0)[...,None],X,Xb); X=sidein(X)
# ---- smaller shapes that a scan is too soft for, traced on the photos: how far the skin moves out
def out_(X,E):
    n=np.cross(np.gradient(X,axis=0),np.gradient(X,axis=1)); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; n*=np.sign((n*(X-[0,5,0]-X*[0,0,1])).sum(-1,keepdims=True)+1e-9); return X+n*E[...,None]
x,y,z=X[...,0],X[...,1],X[...,2]; E=np.zeros(x.shape)
w=1.72+.03*np.clip(-.35-z,0,9); e=np.where(z>-.35,np.hypot(x/1.72,(z+.35)/1.68),x/w); E+=.1*sig((1-e)/.05)*sig((y-6.8)/.1)*(z>-6)*np.interp(z,[-5.,-2.],[.15,1])   # the bulge of the hood
E-=.13*sig((.7-np.hypot(x-5.76,y-4.2))/.035)*(z>3)                              # the dish round the fog light covers
rr=lambda x,y,x0,y0,y1,r:np.hypot(np.clip(x-x0+r,0,9),np.clip(abs(y-(y0+y1)/2)-(y1-y0)/2+r,0,9))+np.minimum(np.maximum(x-x0+r,abs(y-(y0+y1)/2)-(y1-y0)/2+r),0)-r
X=out_(X,E); X[:,0,0]=X[:,-1,0]=0
cr=[]                                                                           # the belt: where the roof meets the body, for each place along the car
for zz in np.arange(-24.5,-7.4,.25): m=(np.abs(Xg[...,2]-zz)<.2)&(np.abs(d_)<.12)&(Xg[...,0]>5)&(d_>-5); cr.append((zz,np.median(X[m][:,1]) if m.sum()>1 else np.nan))
cr=np.array(cr); cr=cr[np.isfinite(cr[:,1])]; cr[:,1]=np.polyval(np.polyfit(cr[:,0]+16,cr[:,1],4),cr[:,0]+16); np.save('belt.npy',cr); print(cr[::6].round(2).tolist())
np.savez('fit.npz',Rb=Rb,Rg=Rg,X=X); np.save('Xb.npy',X); print(X.reshape(-1,3).min(0),X.reshape(-1,3).max(0))
