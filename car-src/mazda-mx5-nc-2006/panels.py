"""The outer shape, panel by panel. Each panel is a smooth height map fitted to the slopes of the scans; then they are blended into one skin."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, sys
from skin import *
from scipy.ndimage import map_coordinates, gaussian_filter as gf, binary_erosion
D_=np.load('all.npz'); h=.1
def fit(name,ax,sg,box,use,lam,base,crease=None,anchor=.004,steep=2.2,mirror=None):
    """ax: the two map axes and the height axis. use(P): which points count. lam: how stiff along each map axis, numbers or maps. base: height map to lean on."""
    a,b,c=ax; x0,x1,y0,y1=box; W,H_=int(round((x1-x0)/h))+1,int(round((y1-y0)/h))+1; A,B=np.meshgrid(x0+h*np.arange(W),y0+h*np.arange(H_)); Z0=base(A,B); L=[]
    for k in 'BGR':
        for s in (1,-1):
            P=D_[k].astype(float); P=P[P[:,0]*s>-.05]; P[:,0]=abs(P[:,0]); P=P[good(k,s,P)&use(P,k,s)]
            if len(P)<2000: continue
            i,j=np.rint((P[:,a]-x0)/h).astype(int),np.rint((P[:,b]-y0)/h).astype(int); q=(i>=0)&(i<W)&(j>=0)&(j<H_); i,j,z=i[q],j[q],P[q,c]*sg
            if len(z)<500: continue
            e=z-Z0[j,i]; q=abs(e)<.8; key=(j*W+i)[q]; e=e[q]
            o=np.lexsort((e,key)); key,e=key[o],e[o]; st=np.r_[0,np.flatnonzero(np.diff(key))+1]; en=np.r_[st[1:],len(key)]; n=en-st; m=np.full(W*H_,np.nan); m[key[st[n>4]]]=e[(st+en)//2][n>4]; m=m.reshape(H_,W); ok=np.isfinite(m); g=gf(ok*1.,1.5)
            v=gf(np.where(ok,m,0),1.5)/np.maximum(g,1e-3); v[~binary_erosion(ok,iterations=2)]=np.nan
            sl_=np.hypot(*np.gradient(np.where(np.isfinite(v),v,0)+Z0,h)); v[sl_>steep]=np.nan; L.append(v)
    V=np.stack(L); 
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore'); g0,g1,md=np.nanmedian(np.diff(V,axis=1),0),np.nanmedian(np.diff(V,axis=2),0),np.nanmedian(V,0)
    n=W*H_; I=np.arange(n).reshape(H_,W)
    def dif(I,ax,c):
        A_=np.moveaxis(I,ax,0); k=A_.shape[0]-len(c)+1; m=A_[0].size*k; q=np.tile(np.arange(m),len(c)); return sp.csr_matrix((np.repeat(np.array(c,float),m),(q,np.concatenate([A_[i:i+k].ravel() for i in range(len(c))]))),(m,n))
    Dy,Dx=dif(I,0,(-1,1)),dif(I,1,(-1,1)); J=np.concatenate([I[:,3:0:-1],I],1) if mirror=='x' else I
    l0,l1=(np.broadcast_to(l,(H_,W)).astype(float) for l in lam)
    T0,T1=dif(I,0,(-1,3,-3,1)),dif(J,1,(-1,3,-3,1)); w0=l0[1:-2].ravel(); w1=l1[:,1:-2].ravel() if mirror!='x' else np.concatenate([l1[:,:3],l1[:,1:-2]],1).ravel()
    tw=dif(I[:,1:],0,(1,-2,1))-dif(I[:,:-1],0,(1,-2,1)); wt=np.minimum(l0,l1)[1:-1,1:].ravel()*.5; tv=dif(I[1:],1,(1,-2,1))-dif(I[:-1],1,(1,-2,1)); wv=np.minimum(l0,l1)[1:,1:-1].ravel()*.5
    z0=Z0.ravel(); vy,vx=np.isfinite(g0).ravel()*1.,np.isfinite(g1).ravel()*1.; an=np.where(np.isfinite(md),anchor,anchor*.15).ravel(); S=T0.T@sp.diags(w0)@T0+T1.T@sp.diags(w1)@T1+tw.T@sp.diags(wt)@tw+tv.T@sp.diags(wv)@tv
    uy,ux=vy,vx
    for it in range(4):
        M=Dy.T@sp.diags(uy)@Dy+Dx.T@sp.diags(ux)@Dx+sp.diags(an)+S; r=Dy.T@(uy*(np.nan_to_num(g0).ravel()+Dy@z0))+Dx.T@(ux*(np.nan_to_num(g1).ravel()+Dx@z0))+an*(np.nan_to_num(md).ravel()+z0); Z=sl.spsolve(M.tocsc(),r)
        uy=vy/(1+((Dy@(Z-z0)-np.nan_to_num(g0).ravel())/.012)**2); ux=vx/(1+((Dx@(Z-z0)-np.nan_to_num(g1).ravel())/.012)**2)
    Z=Z.reshape(H_,W); r=(Z-Z0-md); r=r[np.isfinite(r)]; print(name,Z.shape,'points off by',np.abs(r).mean().round(3),'worst 5%',np.quantile(abs(r),.95).round(3)); return dict(Z=Z,x0=x0,y0=y0,ax=ax,sg=sg)
def at(p,A,B): return map_coordinates(p['Z'],[(B-p['y0'])/h,(A-p['x0'])/h],order=3,mode='nearest')
if __name__=='__main__':
    R=np.load('R1.npy'); N2=R.shape[1]; X=pos(R)
    from scipy.interpolate import griddata
    def base(ax,sg,sel):
        P=X.reshape(-1,3)[sel(X.reshape(-1,3))]
        def f(A,B):
            v=griddata(P[:,ax[:2]] if 0 else np.c_[P[:,ax[0]],P[:,ax[1]]],P[:,ax[2]]*sg,(A,B),method='linear'); n=griddata(np.c_[P[:,ax[0]],P[:,ax[1]]],P[:,ax[2]]*sg,(A,B),method='nearest'); return gf(np.where(np.isfinite(v),v,n),2)
        return f
    Zz=lambda box:np.meshgrid(box[0]+h*np.arange(int(round((box[1]-box[0])/h))+1),box[2]+h*np.arange(int(round((box[3]-box[2])/h))+1))
    out={}
    b=(-30.,5.5,1.9,9.0); z,y=Zz(b); door=1/(1+np.exp((abs(z+11.6)-6.0)/.45))
    out['side']=fit('side',(2,1,0),1,b,lambda P,k,s:P[:,0]>5.,(150+150*door,900+40000*door),base((2,1,0),1,lambda P:(P[:,0]>5.2)&(P[:,1]<9.4)&(P[:,2]<6)&(P[:,2]>-31)))
    b=(0,8.8,-6.9,7.6); out['hood']=fit('hood',(0,2,1),1,b,lambda P,k,s:(P[:,1]>5.2)&(k!='B'),(250,250),base((0,2,1),1,lambda P:(P[:,1]>4.8)&(P[:,2]>-7.2)),mirror='x')
    b=(0,8.8,-31.6,-23.4); out['deck']=fit('deck',(0,2,1),1,b,lambda P,k,s:(P[:,1]>6.4),(60,300),base((0,2,1),1,lambda P:(P[:,1]>6)&(P[:,2]<-23)),mirror='x')
    b=(0,8.4,2.0,8.2); out['nose']=fit('nose',(0,1,2),1,b,lambda P,k,s:P[:,2]>1.5,(250,250),base((0,1,2),1,lambda P:P[:,2]>1.),mirror='x')
    b=(0,8.4,2.2,9.2); out['tail']=fit('tail',(0,1,2),-1,b,lambda P,k,s:P[:,2]<-26,(25,250),base((0,1,2),-1,lambda P:P[:,2]<-26),mirror='x')
    # where each ray from inside the car meets each panel
    zz,phi,t=dirs(N2); c=np.cos(phi)[:,None]; O=np.stack([np.zeros((NTOT,N2)),np.full((NTOT,N2),H),np.repeat(zz[:,None],N2,1)],-1); Dr=np.stack([c*np.cos(t),c*np.sin(t),np.repeat(np.sin(phi)[:,None],N2,1)],-1); Rs={}
    for k,p in out.items():
        a_,b_,c_=p['ax']; r=R.copy(); best=r.copy()
        F=lambda r:(lambda Q:Q[...,c_]*p['sg']-at(p,Q[...,a_],Q[...,b_]))(O+Dr*r[...,None])
        lo,hi=R-.9,R+.9
        for _ in range(30): m=(lo+hi)/2; f=F(m)>0; hi=np.where(f,m,hi); lo=np.where(f,lo,m)
        Rs[k]=(lo+hi)/2
    # weights from the way the old skin faces, and from where it is
    V=X; du=np.gradient(V,axis=0); dv=np.gradient(V,axis=1); n=np.cross(du,dv); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; n*=np.sign((n*Dr).sum(-1,keepdims=True)); n=np.stack([gf(n[...,i],(5,3),mode='nearest') for i in range(3)],-1)
    sg=lambda v,w:1/(1+np.exp(-np.clip(v/w,-40,40))); x,y,z=X[...,0],X[...,1],X[...,2]; P4=lambda v:np.clip(v,0,1)**4
    W=dict(side=P4(n[...,0])*sg(4.2-z,.6)*sg(z+28.6,.5)*sg(8.75-y,.06),hood=P4(n[...,1])*sg(z+6.3,.15)*sg(6.6-z,.4)*sg(y-5.8,.35),deck=P4(n[...,1])*sg(-24.6-z,.12)*sg(y-7.0,.3)*sg(z+30.8,.3),nose=P4(n[...,2])*sg(z-3.0,.5)*sg(y-2.3,.15),tail=P4(-n[...,2])*sg(-28-z,.5)*sg(8.7-y,.12))
    W['old']=np.full(R.shape,.0006)+sg(y-8.78,.05)*(z<-6)*(z>-25.2)*2+sg(2.2-y,.1)*.5
    # a panel says nothing where the ray never met it
    for k in Rs: W[k]=W[k]*np.exp(-(np.clip(abs(Rs[k]-R)-.6,0,9)/.08)**2)
    tot=sum(W.values()); Q=(sum(W[k]*Rs[k] for k in Rs)+W['old']*R)/tot; 
    # ---- the lines that a scan is too soft for, from photos: how far the skin moves out, in units of 10 cm
    X=pos(Q); x,y,z=X[...,0],X[...,1],X[...,2]; E=np.zeros_like(Q); st=lambda v,w:sg(v,w)
    # the power bulge of the hood: round in front, fading into the cowl
    e=np.where(z>-.35,np.hypot(x/1.72,(z+.35)/1.85),x/1.72+.0*z); e=np.where(z<-.35,x/(1.72+.03*(-.35-z)),e); up=st(y-6.5,.2)*(z>-5.5); E+=.085*st(1-e,.045)*up*np.interp(z,[-5.2,-3.6],[.35,1])
    # the lips round the wheels: the last few centimeters turn out
    for cz,cy,rz,ry in ((-.4,3.1,3.5,3.75),(-23.3,3.05,3.42,3.6)):
        rho=(np.hypot((z-cz)/rz,(y-cy)/ry)-1)*(rz+ry)/2; E+=.075*np.exp(-(np.clip(rho,0,9)/.42)**2)*st(x-6,.15)*st(y-2.2,.12)*st(rho+.5,.05)
    # rear: a dish for the number plate, and the edge above it that the lid ends in
    e=np.hypot((z+16.25)/.62,(y-7.68)/.4); E-=.2*st(1-e,.12)*(x>5)                 # the hollow behind the door handle
    e=np.hypot(x-6.05,y-4.02); E-=.1*st(.68-e,.05)*(z>2)                          # the dish of the fog light covers
    print('change',abs(Q-R).max().round(2)); Q=Q+E; 
    # the two points where all rays meet, in the middle of each bumper: the scan pinches there, so one smooth surface through what lies round them
    X=pos(Q); x,y,z=X[...,0],X[...,1]-H,X[...,2]; zz_,ph_,t_=dirs(N2); rho=np.hypot(x,y); mono=lambda x,y:np.stack([x**a*y**b for a in (0,2,4) for b in range(5) if a+b<5],-1)
    for end in (slice(0,40),slice(NTOT-40,NTOT)):
        a,b,c_,r=x[end],y[end],z[end],rho[end]; m=(r>.7)&(r<2.6); k=np.linalg.lstsq(mono(a[m],b[m]),c_[m],rcond=None)[0]
        ph=ph_[end][:,None]; q=Q[end].copy()
        for _ in range(40):
            u,v=q*np.cos(ph)*np.cos(t_),q*np.cos(ph)*np.sin(t_); d=(mono(u,v)@k-zz_[end][:,None])/np.where(abs(np.sin(ph))<.3,.3,np.sin(ph)); q=np.clip(.5*q+.5*np.where(r<2.4,d,q),Q[end]-.4,Q[end]+.4)
        w=1-st(r-1.7,.5); print('pole',abs((q-Q[end])*w).max().round(3)); Q[end]=Q[end]*(1-w)+q*w
    np.save('R2.npy',Q); np.savez('panels.npz',**{k:p['Z'] for k,p in out.items()})
