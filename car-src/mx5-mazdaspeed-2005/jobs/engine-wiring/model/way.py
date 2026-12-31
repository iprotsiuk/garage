"""Looks for a free way for a bundle of wires between two points of the car, so that no way is written down by hand.
car() = every finished part of the car as {name: (points, triangles)}: work/*.blend after ./check_all.sh, and the jobs."""
import glob,os,re,numpy as np,bpy
from scipy.ndimage import label,distance_transform_edt as edt
from skimage.graph import MCP_Geometric
ROOT=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..')
def car(skip='rollbar|jacking|bleed|spare|undertray|x_mods|exterior|engine-wiring'):
    NB={}
    for f in glob.glob(ROOT+'/work/s*.blend')+glob.glob(ROOT+'/jobs/*/x_*.blend'):
        if re.search(skip,f):continue
        with bpy.data.libraries.load(f) as (a,b):b.objects=a.objects
        for o in b.objects:
            if o is None or o.type!='MESH' or not len(o.data.vertices):continue
            M=np.array(o.matrix_basis);v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);o.data.calc_loop_triangles();t=np.empty(len(o.data.loop_triangles)*3,int);o.data.loop_triangles.foreach_get('vertices',t)
            NB[o.name.split('.')[0]]=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3],t.reshape(-1,3))
    return NB
def thin(P,tol):
    """few points that keep a line within tol"""
    K={0,len(P)-1};st=[(0,len(P)-1)]
    while st:
        a,b=st.pop()
        if b-a<2:continue
        d=P[b]-P[a];q=P[a+1:b]-P[a];u=np.clip(q@d/max(d@d,1e-9),0,1);e=np.linalg.norm(q-u[:,None]*d,axis=1);j=int(e.argmax())
        if e[j]>tol:K.add(a+1+j);st+=[(a,a+1+j),(a+1+j,b)]
    return P[sorted(K)]
class Space:
    """the free space in a box of the car, in cells of h cm. D = distance to the nearest part"""
    def __init__(s,NB,lo,hi,h,exc=None):
        s.lo=np.array(lo,float);hi=np.array(hi,float);s.h=h;s.N=np.ceil((hi-s.lo)/h).astype(int);s.w=np.zeros(s.N,bool);S=np.array([1,2,3,4,6,8,12,16,24,32,48,64,96,128,192,256])
        for n,(v,t) in NB.items():
            if exc and re.search(exc,n) or (v.max(0)<s.lo).any() or (v.min(0)>hi).any():continue
            T=v[t];T=T[((T.max(1)>s.lo)&(T.min(1)<hi)).all(1)]
            if not len(T):continue
            K=S[np.searchsorted(S,np.ceil(np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1)/h*1.25).clip(1,256))]
            for k in np.unique(K):
                q=T[K==k]
                for a in range(k+1):
                    b=np.arange(k+1-a)/k;s.mark((q[:,None,0]+(q[:,None,1]-q[:,None,0])*(a/k)+(q[:,None,2]-q[:,None,0])*b[None,:,None]).reshape(-1,3))
        s.D=edt(~s.w)*h
    def mark(s,p):c=np.floor((p-s.lo)/s.h).astype(int);c=c[((c>=0)&(c<s.N)).all(1)];s.w[c[:,0],c[:,1],c[:,2]]=True
    def block(s,P,r):
        """a bundle of radius r along P is in the way of the next one"""
        P=np.concatenate([np.linspace(a,b,max(2,int(np.linalg.norm(b-a)/s.h*2))) for a,b in zip(P,P[1:])]);g=np.arange(-r,r+.01,s.h);g=np.array([(x,y,z) for x in g for y in g for z in g if x*x+y*y+z*z<=r*r+.01]);s.mark((P[:,None]+g[None]).reshape(-1,3));s.D=edt(~s.w)*s.h
    def i(s,p):return tuple(np.floor((np.asarray(p,float)-s.lo)/s.h).astype(int))
    def way(s,pts,rs,tol=.35,hug=.15,name=''):
        """through all pts, with the largest distance of rs that is free. It keeps near the parts, where clips can reach"""
        g=np.meshgrid(*[np.arange(n) for n in s.N],indexing='ij',sparse=True);out=[];dd=lambda P:np.sqrt(sum((x-p)**2 for x,p in zip(g,P)))*s.h
        for a,b in zip(pts,pts[1:]):
            A,B=s.i(a),s.i(b);n=np.minimum(dd(A),dd(B))
            for r in rs:
                ok=s.D>=np.minimum(r,np.maximum(.12,n*.6));ok[A]=ok[B]=True;l=label(ok,np.ones((3,3,3)))[0]
                if l[A]==l[B]:break
            else:raise SystemExit(f'NO WAY {name} {a} {b}')
            m=MCP_Geometric(np.where(ok,1+hug*np.clip(s.D-r-.3,0,8),-1),fully_connected=True);m.find_costs([A],[B]);P=np.array(m.traceback(B))*s.h+s.lo+s.h/2;P[0],P[-1]=a,b;out.append(thin(P,tol)[1 if out else 0:]);print(f'way {name}: {r} cm free, {len(out[-1])} points')
        return np.concatenate(out)
