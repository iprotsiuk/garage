"""Puts the lines of the car back on the smooth skin: follows the slopes of the three scans, not their places, so that small shifts between scans leave no steps."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, sys
from skin import *
from scipy.ndimage import zoom, map_coordinates, binary_erosion, gaussian_filter as gf, median_filter
R=np.load('R_v2.npy'); N2=241; tt=np.linspace(0,NT-1,N2); uu=np.arange(NTOT)
R0=map_coordinates(R,np.meshgrid(uu,tt,indexing='ij'),order=3,mode='nearest'); NU2=NTOT
d=np.load('all.npz'); L=[]
for k in 'BGR':
    for s in (1,-1):
        P=d[k].astype(float); P=P[P[:,0]*s>-.05]; P[:,0]=abs(P[:,0]); P=P[good(k,s,P)]; u,t,r=param(P); t=t/(NT-1)*(N2-1)
        ui,ti=np.rint(u).astype(int).clip(0,NTOT-1),np.rint(t).astype(int).clip(0,N2-1); e=r-R0[ui,ti]; q=abs(e)<.75; key=(ui*N2+ti)[q]; e=e[q]
        o=np.lexsort((e,key)); key,e=key[o],e[o]; st=np.r_[0,np.flatnonzero(np.diff(key))+1]; en=np.r_[st[1:],len(key)]; m=np.full(R0.size,np.nan)
        md=e[(st+en)//2]; c=en-st; m[key[st[c>2]]]=md[c>2]; m=m.reshape(R0.shape); w=binary_erosion(~np.isnan(m),iterations=2)
        a=np.where(np.isnan(m),0,m); W=gf((~np.isnan(m)).astype(float),(1.3,1.3)); a=gf(a,(1.3,1.3))/np.maximum(W,1e-3); a[~w]=np.nan; L.append(a); print(k,s,w.mean().round(3))
A=np.stack(L); gu=np.nanmedian(np.diff(A,axis=1),0); gt=np.nanmedian(np.diff(A,axis=2),0); md=np.nanmedian(A,0)
gu=np.clip(gu,-.35,.35); gt=np.clip(gt,-.35,.35)
LAM=float(sys.argv[1]) if len(sys.argv)>1 else 300.
n=R0.size; I=np.arange(n).reshape(R0.shape)
def D(a,b): k=len(a); q=np.arange(k); return sp.csr_matrix((np.r_[-np.ones(k),np.ones(k)],(np.r_[q,q],np.r_[a,b])),(k,n))
Du,Dt=D(I[:-1].ravel(),I[1:].ravel()),D(I[:,:-1].ravel(),I[:,1:].ravel())
wu,wt=np.isfinite(gu).ravel()*1.,np.isfinite(gt).ravel()*1.
J=np.concatenate([I[:,3:0:-1],I,I[:,-2:-5:-1]],1)                                # mirrored past the middle plane
def dif(A,ax,c):
    A=np.moveaxis(A,ax,0); k=A.shape[0]-len(c)+1; m=A[0].size*k; q=np.tile(np.arange(m),len(c)); return sp.csr_matrix((np.repeat(np.array(c,float),m),(q,np.concatenate([A[i:i+k].ravel() for i in range(len(c))]))),(m,n))
c3=(-1,3,-3,1); phi=dirs()[1]; uu=np.arange(NTOT)
T3=dif(J,1,c3); U3=dif(I,0,c3); W3=np.tile(np.minimum(1/np.cos(phi).clip(.05),12)**2,J.shape[1]-3)
UT=dif(np.diff(I,axis=1)*0+I[:,:-1],0,(1,-2,1)); UT=UT-dif(I[:,1:],0,(1,-2,1))        # twist: bends along must agree with their neighbors
pull=np.where(np.isfinite(md),.01,.004).ravel(); y0=np.nan_to_num(md).ravel(); r0=R0.ravel()
def solve(extra=None,wtu=1.):
    M=Du.T@sp.diags(wu)@Du+Dt.T@sp.diags(wt)@Dt+sp.diags(pull); rhs=Du.T@(wu*(np.nan_to_num(gu).ravel()+Du@r0))+Dt.T@(wt*(np.nan_to_num(gt).ravel()+Dt@r0))+pull*(y0+r0)
    M=M+LAM*(U3.T@U3)+LAM*.35*(T3.T@sp.diags(W3)@T3)+LAM*.12*(UT.T@UT)
    for row in (0,NTOT-1): q=D(I[row,:-1],I[row,1:]); M=M+50*(q.T@q)
    return sl.spsolve(M.tocsc(),rhs).reshape(R0.shape)
for it in range(3):                                                              # places that don't fit count less
    Q=solve(); e=np.abs(Du@(Q.ravel()-r0)-np.nan_to_num(gu).ravel()); wu=np.isfinite(gu).ravel()/(1+(e/.03)**2); e=np.abs(Dt@(Q.ravel()-r0)-np.nan_to_num(gt).ravel()); wt=np.isfinite(gt).ravel()/(1+(e/.03)**2)
print('change',np.abs(Q-R0).max().round(2)); np.save('R1.npy',Q)
