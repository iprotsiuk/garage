"""Gauge cluster hood, steering column, covers, wheel, stalks -> work/cl_column.blend + work/cl_column_joints.json
Hood: written in offsets (u right for the driver, y rearward, z up) from the cluster middle's nominal frame, carried by CL.
Column: r right, t up, a toward the driver along the column, hub at 0, carried by CO."""
from base import *
import csg
from csg import union,cut,rod,loft,M,paint,cs
import manifold3d as m3
from place import CL,CO
from mathutils import Matrix
MY=WORK+'/cl_column';os.makedirs(MY,exist_ok=True)
# ------------------------------------------------------------------ textures (drawn here)
def nmap(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1)[...,None];return ((n*.5+.5)*255+.5).astype('uint8')
def textures():
    from PIL import Image
    from scipy.ndimage import gaussian_filter as G
    from scipy.spatial import cKDTree
    rng=np.random.default_rng(5);N=512
    # leather grain: soft pebbles (distance to cell borders), stretched one way and warped
    p=rng.random((1500,2))*N;q=np.concatenate([p+(i*N,j*N) for i in(-1,0,1) for j in(-1,0,1)])
    yy,xx=np.mgrid[:N,:N].astype(float)
    wa=G(rng.standard_normal((N,N)),9,mode='wrap')*90;wb=G(rng.standard_normal((N,N)),9,mode='wrap')*90
    d,_=cKDTree(q).query(np.stack([xx+wa,yy+wb],-1).reshape(-1,2),k=2);e=(d[:,1]-d[:,0]).reshape(N,N)
    h=1-np.exp(-(e/3.2)**1.4);h=G(h,1.1,mode='wrap')+.5*G(rng.standard_normal((N,N)),5,mode='wrap')*5
    Image.fromarray(nmap(h,1.5)).save(MY+'/cl_hoodgrain.png')
    # perforated leather: rows of small holes, offset every second row
    N=256;h=np.ones((N,N));c=np.ones((N,N));yy,xx=np.mgrid[:N,:N].astype(float)
    for r in range(8):
        for k in range(4):
            cx=(k+.5*(r%2)+.25)*64;cy=(r+.5)*32
            dd=np.hypot((xx-cx+N/2)%N-N/2,(yy-cy+N/2)%N-N/2);h-=np.exp(-(dd/6.5)**4);c-=.85*np.exp(-(dd/5.5)**4)
    h=h+G(rng.standard_normal((N,N)),2.2,mode='wrap')*.55
    Image.fromarray(nmap(h,1.6)).save(MY+'/cl_perf.png')
    b=(np.clip(c,0,1)[...,None]*np.array([40,39,40])+np.array([6,6,6])*(1-np.clip(c,0,1))[...,None]).astype('uint8');Image.fromarray(b).save(MY+'/cl_perf_c.png')
textures();TT='../../work/cl_column/'
mat('clhood',(35,36,38),.52,0,TT+'cl_hoodgrain',.42,uvs=.2);mat('clcover',(33,34,36),.55,0,TT+'cl_hoodgrain',.28,uvs=.26)
mat('clleather',(30,30,32),.42,0,TT+'cl_hoodgrain',.28,uvs=.4);mat('clperf',(40,39,40),.5,0,TT+'cl_perf',.7,tex=MY+'/cl_perf_c.png',uvs=.4)
mat('clcast',(118,119,121),.5,.55,'cast',.12,uvs=.5);mat('clinner',(27,28,30),.62);mat('clknob',(24,25,27),.4);mat('clmark',(226,228,226),.55);mat('clyellow',(226,176,24),.45);mat('clthread',(22,22,24),.6)
C=lib.col
def mk(n,g,mt,X=None,ang=36):
    o=csg.make(n,g,mt,C,MATS,ang)
    if X is not None:o.data.transform(X)
    return o
def origin(o,p):
    p=V(p);o.data.transform(Matrix.Translation(-p));o.location=p;return o
def xf(X,p):return X@V([float(c) for c in p])
def dv(X,d):return (X.to_3x3()@V([float(c) for c in d])).normalized()
JT={}
def joint(n,X,p,d,size,a,b,**k):JT[n]={'p':[round(c,3) for c in xf(X,p)],'d':[round(c,4) for c in dv(X,d)],'size':size,'a':a,'b':b,**k}
# ================================================================== HOOD
u0=V((-1,0,0));n0=V((0,.94,.3412)).normalized();N0=Matrix.Identity(4)
for i,c in enumerate((u0,n0.cross(u0),n0,V((0,88,4)))):
    for k in range(3):N0[k][i]=c[k]
# (x offset, y, z) -> car. U puts u on -x, so hood solids are built as (-u, y, z)
HM=CL@N0.inverted()
def cr(ps,n=12):return csg.spline([(a,b,0) for a,b in ps],n)[:,:2]
def resample(p,n):
    p=np.asarray(p,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];s=np.linspace(0,L[-1],n+1);return np.stack([np.interp(s,L,p[:,0]),np.interp(s,L,p[:,1])],1)
def arc(c,r,a0,a1,n=6):return [(c[0]+r*math.cos(math.radians(a0+(a1-a0)*i/n)),c[1]+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
# cluster outline, right half, read from ref/02.jpg in (u,v); front glass leans towards the driver at the top
OUTL=[(0,7.18),(3.25,6.85),(5.9,6.1),(8.6,4.85),(11.2,2.9),(13.9,-.13),(15.1,-2.6),(15.5,-4.3),(15.45,-5.4),(14.9,-6.5),(14.0,-7.0)]
def Nf(v):return 1.6+3.2*(v+7.2)/14.4
def seen(u,v,o=.4):     # outline seen along the car's y axis, z in car offset
    return u,4+.94*v+.3412*Nf(v)
def op_half():
    p=cr([(-3.25,6.85)]+OUTL,8);p=p[8:];q=np.array([seen(a,b) for a,b in p]);t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nn=np.stack([-t[:,1],t[:,0]],1)
    nn*=np.sign((nn*(q-np.array([0,3]))).sum(1))[:,None];return q-nn*(.3+.35*np.clip((1-q[:,1])/4,0,1)+.5*np.exp(-((q[:,1]-6.5)/2.6)**2))[:,None]       # a little smaller than the lens, so its edge and the white brackets stay out of sight
OH=op_half();zb=OH[-1][1]
ZL,ZB,UL=-7.0,-4.6,8.0        # leg bottom, bar bottom, inner edge of the legs
arch=cr([(-4,13.15),(0,13.4),(4,13.15),(8,12.2),(11.9,10.2),(15.1,7.1),(17.1,3.7),(18.1,0),(18.7,-4),(18.95,ZL+.8)],10)[10:]
E=np.concatenate([resample(arch,60),resample(arc((18.15,ZL+.8),.8,0,-90),6)[1:],resample([(18.15,ZL),(UL+.8,ZL)],12)[1:],resample(arc((UL+.8,ZL+.8),.8,-90,-180),6)[1:],
    resample([(UL,ZL+.8),(UL,ZB-.8)],3)[1:],resample(arc((UL-.8,ZB-.8),.8,0,90),6)[1:],resample([(UL-.8,ZB),(0,ZB)],10)[1:]])
O=np.concatenate([resample(OH,60),resample([OH[-1],(13.4,zb)],6)[1:],resample([(13.4,zb),(9.6,zb)],12)[1:],resample([(9.6,zb),(7.2,zb)],15)[1:],resample([(7.2,zb),(0,zb)],10)[1:]])
E=np.concatenate([E,(E*[-1,1])[-2:0:-1]]);O=np.concatenate([O,(O*[-1,1])[-2:0:-1]]);K=len(E)
hs=np.minimum(np.arange(K),K-np.arange(K));arcw=np.clip((66-hs)/10,0,1);arcw=arcw*arcw*(3-2*arcw)       # 1 on the arch, 0 on the leg bottoms and the bar
w=np.linalg.norm(O-E,axis=1);wo=np.minimum(.56*w,.7+.95*arcw);wi=np.minimum(.4*w,.8+.25*arcw);do=.75+1.15*arcw;di=.75+.35*arcw
yr=lambda z:94.5+(z+6)*.1
RY=[(97,13.4),(93,13.3),(85,13.0),(75,12.6),(68,12.0),(64.5,11.3),(60,9.5)]          # top of the hood along y: level, as in the scan
def hz(y):return np.interp(y,[a for a,_ in RY[::-1]],[(b+7)/20.4 for _,b in RY[::-1]])
def ws(y):return np.interp(y,[60,97],[.97,1.0])
dirr=(E-O)/w[:,None]
def ring(xin=None,xout=None,dy=0,yabs=None):
    p=O+dirr*np.reshape(xin,(-1,1)) if xin is not None else E-dirr*np.reshape(xout,(-1,1))
    y=yr(p[:,1])-dy if yabs is None else np.full(K,float(yabs))
    if yabs is not None or xout is not None:p=np.stack([p[:,0]*ws(y),-7+(p[:,1]+7)*hz(np.minimum(y,97))/hz(97.)],1)
    return np.stack([-p[:,0],y,p[:,1]],1)
R=[ring(xin=0*w,dy=di+1.5+.8*arcw),ring(xin=0*w,dy=di+.1+.4*arcw)]
for f in np.linspace(0,90,7):f=math.radians(f);R.append(ring(xin=wi*(1-math.cos(f)),dy=di*(1-math.sin(f))))
for f in np.linspace(0,90,8):f=math.radians(f);R.append(ring(xout=wo*(1-math.sin(f)),dy=do*(1-math.cos(f))))
for y in(91.5,88.5,85.5,82.5,80.5,78.5,76.5,75,73.5,72,70.5,69,67.5,66,64.5):R.append(ring(xout=0*w,yabs=y))
R=np.array(R)
PAD=None
if os.path.exists(ROOT+'/spec/dash_upper.npz'):        # the front of the hood comes down onto the dashboard pad: along the rear edge of the pad the two surfaces are flush
    _d=np.load(ROOT+'/spec/dash_upper.npz');_v=_d['v']-(36,9.5,1);PAD=(_v,_d['f']);_t=_v[_d['f']]
    _sm=np.array(json.load(open(ROOT+'/spec/dash_interface.json'))['cluster_hood']['seam_on_pad'])-(36,9.5,1);_x=np.arange(-12.5,12.6,.5)          # rear edge of the pad
    _k=np.ones(5)/5;_pd=np.arange(-13.5,13.6,.5);SE=np.stack([_x]+[np.convolve(np.interp(_pd,_sm[:,0],_sm[:,c]),_k,'valid') for c in(1,2)],1)
    def top0(x,y):c=R[-15:];z=[np.interp(-x,-r[:61,0],r[:61,2]) if x<=0 else np.interp(x,-r[:61,0],r[:61,2]) for r in c];return np.interp(y,[r[0,1] for r in c][::-1],z[::-1])
    _dl=np.array([top0(x,y)-z for x,y,z in SE]);print('seam',[tuple(q.round(1)) for q in SE[::8]],'drop',_dl[::6].round(2))
    def drop(p):
        x,y,z=p.T;X=np.clip(x,-12.5,12.5);ys=np.interp(X,_x,SE[:,1]);d=np.interp(x,_x,_dl)*np.clip((16.5-abs(x))/4,0,1);t=np.clip((ys+15-y)/15,0,1);return np.stack([x,y,z-d*t*t*(3-2*t)*(z>3)],1)
    R=np.array([r if k<16 else drop(r) for k,r in enumerate(R)])
# second skin 0.3 inside
du=np.roll(R,-1,1)-np.roll(R,1,1);dv_=np.gradient(R,axis=0);nn=np.cross(du,dv_);nn/=np.linalg.norm(nn,axis=2)[:,:,None]
if nn[12,0,2]>0:nn=-nn          # pointing inside: at the crest the outside looks up
IN=R+nn*.3
def torus(P):                    # rings closed both ways
    n,k,_=P.shape;v=P.reshape(-1,3);f=[]
    for i in range(n):
        for j in range(k):
            a,b=i*k+j,i*k+(j+1)%k;c,d=((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k;f+=[(a,b,d),(a,d,c)]
    f=np.array(f)
    if np.einsum('ij,ij->i',np.cross(v[f[:,0]],v[f[:,1]]),v[f[:,2]]).sum()<0:f=f[:,::-1]
    g=M(m3.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return g
shell=torus(np.concatenate([R,IN[::-1]]))
def bx(a,b):a,b=np.minimum(a,b),np.maximum(a,b);return M.cube(tuple(float(x) for x in b-a)).translate(tuple(float(x) for x in a))
def plan(pts,z0,z1):return cs(pts).extrude(z1-z0).translate((0,0,z0))
def extr(pts,x0,x1):             # polygon in (y,z) stretched along x
    g=cs(pts).extrude(x1-x0);return g.transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
FL=lambda y:19*ws(y)*1.0-.33
yb=92.7
floorcut=plan([(-FL(yb)+.25,yb),(FL(yb)-.25,yb),(FL(75),75),(FL(60),60),(-FL(60),60),(-FL(75),75)],-8,ZL+.34)
mid=bx((-UL-1.0,55,-8),(UL+1.0,yb,ZB+.75))
dash=extr([(40,8.7),(64,8.7),(66.5,8.4),(76.5,6.7),(81.5,5.2),(86.5,2.4),(90,-.2),(92.6,-3),(93.3,-5),(93.3,-30),(40,-30)],-30,30)   # 1.3 below the skin of the dashboard: the hood's skirt ends there
# clips: point p where the clip sits on the dash skin, all pushed in straight forward
F=(0,-1,0)
CLIPS=[('1',(.75,69.6,6.2)),('2',(-10.9,73.9,4.1)),('3',(10.9,71.7,4.1)),('4',(-16.3,86,-4.2)),('5',(-11.6,86,-4.8)),('6',(11.6,86,-4.8)),('7',(16.3,86,-4.2))]
PIN=(-.95,69.6,6.2)
def roof(u,y):                   # height of the inner skin over (u,y)
    c=R[-14:];z=[np.interp(u,-c[i][:61,0],c[i][:61,2]) if u>=0 else np.interp(-u,-c[i][:61,0],c[i][:61,2]) for i in range(len(c))];return float(np.interp(y,[r[0,1] for r in c][::-1],z[::-1]))
def b3(u0_,u1,y0,y1,z0,z1):return bx((-u0_,y0,z0),(-u1,y1,z1))
def blade(p):                    # the tongue the clip rides on, with the notch its prongs bite into
    u,y,z=p;g=csg.hull(b3(u-.33,u+.33,y-.7,y+.1,z-.13,z+.13),b3(u-.22,u+.22,y-.86,y,z-.05,z+.05));return g-b3(u-.14,u+.14,y-.62,y-.42,z-.3,z+.3)
add=[];S=lambda y0,y1,z:0
inside=[]
c,yc,zc=0,69.6,6.2
# middle post: two long ribs under the roof, cross plate between them, foot that carries clip and pin
for u in(-1.75,1.75):add.append(extr([(69.85,zc-.55),(69.85,15),(83,15),(83,11.6),(73.6,zc-.55)],-u-.13,-u+.13))
add+=[extr([(69.85,zc-.55),(69.85,15),(70.15,15),(70.15,zc-.25),(73.0,zc-.25),(73.35,zc-.55)],-1.8,1.8),b3(.35,1.15,69.70,70.6,zc-.4,zc+.4),b3(-.62,-1.28,69.70,70.6,zc-.33,zc+.33)]
pin=csg.cut(union([csg.hull(rod((-PIN[0],70.00,zc),(-PIN[0],69.05,zc),.2,16),rod((-PIN[0],70.00,zc),(-PIN[0],68.65,zc),.09,16))]+[b3(PIN[0]-.045,PIN[0]+.045,69.1,70.00,zc-.27,zc+.27),b3(PIN[0]-.27,PIN[0]+.27,69.1,70.00,zc-.045,zc+.045)]),[])
add.append(pin)
for s in(-1,1):                  # side posts: tapered block with a gusset back along the roof
    u=s*10.9;y,z=(73.9 if s<0 else 71.7),4.1          # the driver's side one sits further back, behind the flange of the cowl
    h=1.0 if s<0 else .25        # on the left the leg goes up behind the defroster duct
    add+=[extr([(y+.25,z-.45),(y+.25,z-.2),(y+h,z-.2),(y+h,15),(y+h+.25,15),(y+h+.25,z-.2),(y+1.6,z-.2),(y+1.9,z-.45)],-u-.62,-u+.62)]
    for k in(-.62,.5):add.append(extr([(y+.25,z-.45),(y+.25,z+.4),(y+h,z+.4),(y+h,15),(84,15),(82,9.6),(y+1.9,z-.45)],-u+k,-u+k+.12))
    add.append(b3(u-.4,u+.4,y+.1,y+.5,z-.35,z+.35))
for s in(-1,1):                  # leg posts: crosses rooted in the front of the leg, tied to each other by a web
    for uu in(11.6,16.3):
        u=s*uu;y,z=86,-4.2 if uu>14 else -4.8
        add+=[b3(u-.6,u+.6,y+.25,95.5,z-.09,z+.09),b3(u-.09,u+.09,y+.25,95.5,z-.55,z+.55),b3(u-.6,u+.6,y+.1,y+.4,z-.42,z+.42),b3(u-.42,u-.3,y+.25,95.5,z-.4,z+.4),b3(u+.3,u+.42,y+.25,95.5,z-.4,z+.4)]
    add.append(b3(s*11.6,s*16.3,90.2,95.5,-4.59,-4.41));add.append(b3(s*13.9,s*14.02,90.2,95.5,-6.6,-4.2))
def solid_rings(P):return loft(P)
full=loft(R[8:])                 # everything inside the outer skin (opening closed): trims the ribs
full=loft([r for r in (IN[8:]-nn[8:]*.12)])
ribs=union(add);free=pin
ribs=M.batch_boolean([ribs,full],m3.OpType.Intersect)
# keep the opening clear: nothing of the ribs may show inside the opening tunnel
front=[]
if PAD:                          # over the top the skin comes down to the pad itself and ends .12 inside its edge
    dash=dash-bx((-13.2,30,2),(13.2,90,20));_c=_sm[abs(_sm[:,0])<13.6][:,:2];_t2=np.gradient(_c,axis=0);_t2/=np.linalg.norm(_t2,axis=1)[:,None];_c=_c+np.stack([-_t2[:,1],_t2[:,0]],1)*.12
    front=[plan([tuple(p) for p in _c]+[(_c[-1][0],40),(_c[0][0],40)],1.5,20)]+[bx((s*13.2,40,1.0),(s*25,77.8,20)) for s in(-1,1)]          # further down the sides the skirt goes on under the pad
ho=union([cut(shell,[floorcut,mid,dash]+front),ribs])
tun=np.array([ring(xin=-.02+0*w,dy=-3),ring(xin=-.02+0*w,dy=3.9)]);ho=ho-loft(tun)
if PAD:                          # front edge follows the pad, with .06 of air. The cut runs on toward the front, so the hood pulls straight out
    _v,_i,_j=np.unique(np.round(PAD[0],4),axis=0,return_index=True,return_inverse=True);_f=_j.reshape(-1)[PAD[1]];_f=_f[(_f[:,0]!=_f[:,1])&(_f[:,1]!=_f[:,2])&(_f[:,0]!=_f[:,2])]
    _g=M(m3.Mesh64(_v,_f.astype('uint64')));side_=union([bx((s*12.0,60,-10),(s*30,97,12)) for s in(-1,1)])
    ho=ho-union([M.batch_boolean([_g.translate((0,0,q)),union([bx((s*9,60,4.4),(s*13.2,83,14)) for s in(-1,1)])],m3.OpType.Intersect) for q in np.arange(-.06,3,.25)])          # the side legs stay below the pad
    ho=ho-M.batch_boolean([_g.translate((0,.03,.03)),bx((-13,60,4.4),(13,78,14))],m3.OpType.Intersect)-M.batch_boolean([_g,bx((-13,60,4.4),(13,78,14))],m3.OpType.Intersect)          # room for the ledge under the front edge
    ho=ho-union([M.batch_boolean([_g.translate((0,.06-.25*k,q)),side_],m3.OpType.Intersect) for k in range(9) for q in(0,.06,.15,.3)])
ho=union([ho,M.batch_boolean([pin,bx((-30,60,-10),(30,71,30))],m3.OpType.Intersect)]+[blade(p) if False else union([bx((-p[0]-.31,p[1]-.7,p[2]-.13),(-p[0]+.31,p[1]+.3,p[2]+.13))-b3(p[0]-.14,p[0]+.14,p[1]-.62,p[1]-.42,p[2]-.3,p[2]+.3)]) for _,p in CLIPS])
pcs=sorted(ho.decompose(),key=lambda g:-g.volume());print('hood pieces',[round(p.volume(),3) for p in pcs][:8]);ho=pcs[0].simplify(.012)
def hoodmat(o):                  # smooth inside, grain outside
    o.data.materials.append(MATS['clinner'])
hood=mk('cluster_hood',ho,'clhood',None,34)
from scipy.spatial import cKDTree
me=hood.data;me.materials.append(MATS['clinner'])
from mathutils.bvhtree import BVHTree
def grid_bvh(P):
    n,k,_=P.shape;return BVHTree.FromPolygons([tuple(q) for q in P.reshape(-1,3)],[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)])
BO=grid_bvh(R)
for f in me.polygons:
    f.material_index=0 if BO.find_nearest(f.center)[3]<.04 and abs(BO.find_nearest(f.center)[1].dot(f.normal))>.6 else 1
# grain follows the arch instead of jumping between flat projections: along the loop, across the profile
su=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[R[15],R[15][:1]],axis=0),axis=1))];sv=np.r_[np.zeros((1,K)),np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=2),axis=0)]
uvl=me.uv_layers[0].data;ks_=MATS['clhood']['uvs'];from mathutils.interpolate import poly_3d_calc
kd=cKDTree(R.reshape(-1,3));vc=np.array([v.co for v in me.vertices]);uvv=np.zeros((len(vc),2));jj=np.zeros(len(vc),int)
for n_,v in enumerate(vc):
    q,_,fi,_=BO.find_nearest(V(v));i,j=divmod(fi,K);j1=(j+1)%K;w_=poly_3d_calc([V(R[i,j]),V(R[i,j1]),V(R[i+1,j1]),V(R[i+1,j])],q)
    uvv[n_]=(su[j]*(w_[0]+w_[3])+su[j+1]*(w_[1]+w_[2]),sv[i,j]*w_[0]+sv[i,j1]*w_[1]+sv[i+1,j1]*w_[2]+sv[i+1,j]*w_[3]);jj[n_]=min(j,K-j)
for f in me.polygons:
    vi=list(f.vertices)
    if f.material_index or max(jj[vi])>57:continue
    a_=uvv[vi].copy()
    if np.ptp(a_[:,0])>su[-1]/2:a_[a_[:,0]>su[-1]/2,0]-=su[-1]
    for li,q in zip(f.loop_indices,a_):uvl[li].uv=q*ks_
hood.data.transform(HM);origin(hood,xf(HM,(-CLIPS[0][1][0],CLIPS[0][1][1],CLIPS[0][1][2])))
# clip: sheet steel folded over the tongue, two barbs
def ribbon(pts,t,wd):            # 2D path (s along the push, h) thickened, wd wide
    p=np.array(pts,float);T=np.gradient(p,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];nn_=np.stack([-T[:,1],T[:,0]],1)*t/2;return cs(np.concatenate([p+nn_,(p-nn_)[::-1]])).extrude(wd).translate((0,0,-wd/2))
def clip(p):
    a=ribbon([(-.055,.27),(-.03,.2),(.04,.175),(.5,.175),(.72,.16),(.9,.07),(.95,0),(.9,-.07),(.72,-.16),(.5,-.175),(.04,-.175),(-.03,-.2),(-.055,-.27)],.055,.62)
    win=[bx((.0,s*.05,-.17),(.62,s*.4,.17)) for s in(-1,1)]
    a=a-union(win);b=[ribbon([(.64,s*.165),(.5,s*.21),(.18,s*.37),(.06,s*.40),(-.0,s*.36)],.05,.3) for s in(-1,1)]
    g=union([a]+b);x=np.array([[0,0,1,-p[0]],[-1,0,0,p[1]],[0,1,0,p[2]]],float);g=g.transform(x);return g
cl_=mk('cluster_hood_clips',union([paint(clip(p),'clamp') for _,p in CLIPS]),'clamp',HM,40);origin(cl_,xf(HM,(-CLIPS[0][1][0],CLIPS[0][1][1],CLIPS[0][1][2])))
for n,p in CLIPS:joint('hood_clip_'+n,HM,(-p[0],p[1],p[2]),F,.8,'cluster_hood','dash',slot=[1.0,.6])
joint('hood_pin',HM,(-PIN[0],PIN[1],PIN[2]),F,.54,'cluster_hood','dash')
# ================================================================== COLUMN COVERS   (r,t,a)
def rrs(a,hw,tp,bt,rad,ins=0,n=7):
    hw-=ins;tp-=ins;bt+=ins;rad=max(.15,rad-ins);o=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(n+1):
            q=math.radians(a0+90*i/n);o.append((sx*(hw-rad)+rad*math.cos(q),((tp if sy>0 else bt)-sy*rad)+rad*math.sin(q),a))
    return o
SEC=[(-26,5.6,4.72,-5.45),(-20,5.95,4.87,-5.65),(-14,6.3,5.02,-5.8),(-9,6.45,5.145,-5.85),(-5,6.35,5.245,-5.8)]
def sec(a):return [np.interp(a,[s[0] for s in SEC],[s[k] for s in SEC]) for k in(1,2,3)]
def body(off=0,front=-26.0):
    L=[(front,0)]+[(a,0) for a in(-23,-20,-17,-14,-11,-9,-7,-6.2)]+[(-5.75,.06),(-5.4,.25),(-5.15,.55),(-5.02,.95),(-5.0,1.4)]
    return loft([rrs(a-(off if i else 0),*sec(a),2.1,ins+off) for i,(a,ins) in enumerate(L)])
W_=.25;CUT_=xf(HM,(0,97.6,0))[1]
shellc=body()-body(W_,-27)
hole=rod((0,-.2,-7),(0,-.2,-4),4.35,56)
def rounded(pts,r,n=6):          # outline with round corners
    c=cs(pts).offset(-r,m3.JoinType.Round,2,n*8).offset(r,m3.JoinType.Round,2,n*8);return c
def side(pts,s,r=.7,r0=4.3,r1=8):# hole through a side wall, outline in (a,t)
    g=rounded(pts,r).extrude(r1-r0);return g.transform(np.array([[0,0,s,s*r0],[0,1,0,0],[1,0,0,0]],float))
STK=[(-8.7,-1.1),(-8.7,3.3),(-10.6,3.7),(-13.9,.6),(-13.9,-1.1)]
stk=[side(STK,s) for s in(-1,1)]
LD=np.array((.76,0,.65));LD/=np.linalg.norm(LD);LP=np.array((6.45,-2.95,-15.2))   # lock face middle and direction
lockhole=rod(LP-LD*5.4,LP+LD*3,1.82,40);collar=cut(csg.hull(rod(LP-LD*1.2,LP+LD*.02,2.1,48),rod(LP-LD*1.2,LP+LD*.12,2.0,48),csg.hull(*[csg.ball((5.0,t,a),1.05,28) for t,a in((-1.9,-20.6),(-4.0,-20.6),(-3.5,-22.6),(-2.4,-22.6),(-1.9,-15.0),(-4.0,-15.0))])),[body(W_,-27),bx((-9,-.02,-30),(9,9,-2))])
sc=[((-4.9,-1.6,-7.35),1),((4.9,-1.6,-7.35),2),((-1.3,-4.05,-23.4),3)]
wells=[];wcut=[];boss=[]
for (r,t,a),k in sc:
    b=sec(a)[2];wells.append(rod((r,b+.1,a),(r,t+.28,a),.98,32));wcut+=[rod((r,b-1,a),(r,t,a),.72,32),rod((r,b-.02,a),(r,b+.16,a),.88,32,.72),rod((r,t-.1,a),(r,t+1,a),.24 if k<3 else .3,18)]
    if k<3:
        s=np.sign(r);boss+=[rod((r,t+.32,a),(r,4.9,a),.62,24),bx((r,t+2.1,a-.08),(s*6.25,4.9,a+.08)),bx((r-.08,t+3.0,a),(r+.08,5.0,a-.9))]
keep=body(.1)                    # nothing may stand out of the covers
AX=lambda t0,t1:bx((-9,t0,-30),(9,t1,-2))
inter=lambda *g:M.batch_boolean(list(g),m3.OpType.Intersect)
up=inter(shellc,AX(.02,9))
tab=[bx((3.3,1.6,-25.95),(4.7,4.6,-25.7)),bx((3.92,2.6,-25.8),(4.08,4.6,-24.6)),bx((-4.7,1.6,-25.95),(-3.3,4.6,-25.7)),bx((-4.08,2.6,-25.8),(-3.92,4.6,-24.6))]
ribu=[bx((-5.6,4.2,a-.06),(5.6,5.2,a+.06)) for a in(-12.5,-17,-21.5)]+[bx((q-.06,4.3,-24.8),(q+.06,5.2,-9.4)) for q in(-2.2,2.2)]
up=union([up,inter(union(tab+ribu+boss),keep)])
slope=np.array((0,1,-.025));slope/=np.linalg.norm(slope)
pan=rrect(11.6,7.6,1.1,8)
def topat(a):return sec(a)[1]
pc=np.array((0,topat(-15.6),-15.6))
rec=csg.prism(pan,1,pc-slope*.09,slope,(0,0,1));rec2=csg.hull_pair(cs(pan),cs(pan).offset(-.12,m3.JoinType.Round,2,0),0.12,.12,0)
rec=place_=csg.union([csg.place(union([csg.hull_pair(cs(pan),cs(pan).offset(-.1,m3.JoinType.Round,2,0),.1,.1,0),cs(pan).extrude(1).translate((0,0,.1))]),pc-slope*.1,slope,(0,0,1))])
upc=stk+[hole,rec]+[rod((r,t-1,a),(r,t+1.75,a),.15,14) for (r,t,a),k in sc[:2]]
up=cut(up,upc)
up=up-bx((-40,-60,-60),(120,CUT_,60)).transform(np.array(CO.inverted())[:3])          # ends just behind the hood
lo=inter(shellc,AX(-9,-.02))
tong=union([inter(body(.2)-body(.4,-27),AX(-.8,-.02)),inter(body(.31)-body(.44,-27),AX(-.3,.38))])
tong=cut(tong,[AX(-1,1)^bx((-9,-2,-6.6),(9,2,-2)) , ]+[rod((r,-2,a),(r,2,a),1.0,24) for (r,t,a),k in sc[:2]])
ribl=[bx((-5.6,-5.9,a-.06),(5.6,-5.0,a+.06)) for a in(-11.5,-17.5,-21)]
lo=union([lo,tong,inter(union(wells+[collar]+ribl),union([keep,collar]))])
lo=cut(lo,[side([(x-(.0),y) for x,y in STK],s) for s in(-1,1)]+[hole,lockhole]+wcut)
def big(g,n):
    p=sorted(g.decompose(),key=lambda q:-q.volume());print(n,'pieces',[round(q.volume(),3) for q in p][:6]);return p[0]
o=mk('cluster_cover_upper',big(up,'upper').simplify(.002),'clcover',CO);origin(o,xf(CO,(0,0,-15.6)));
o=mk('cluster_cover_lower',big(lo,'lower').simplify(.002),'clcover',CO);origin(o,xf(CO,sc[2][0]))
# ------------------------------------------------------------------ cover screws
def phillips(p,d,rh,h,mt):
    q=lambda x:np.array(p,float)+np.array(d,float)*x;head=csg.rev([(0,0),(rh,0),(rh,h*.35),(rh*.86,h*.75),(rh*.55,h),(0,h)],p,d,28);R_=csg.basis(d)
    cr_=[]
    for k in(0,1):
        x=R_[:,k]*rh*.62;y=R_[:,1-k]*rh*.13;cr_.append(csg.hull(*[csg.ball(q(h+.02)+x*i+y*j,.004,4) for i in(-1,1) for j in(-1,1)]+[csg.ball(q(h*.25)+x*i*.35+y*j,.004,4) for i in(-1,1) for j in(-1,1)]))
    return paint(cut(head,cr_),mt)
UPD=(0,1,0)
for (r,t,a),k in sc:
    p=np.array((r,t,a));d=np.array(UPD,float)
    if k<3:
        th=[csg.thread(p+d*.0,p+d*1.45,.195,.2,'zinc',12),paint(rod(p+d*1.4,p+d*1.65,.16,16,.03),'zinc')]
    else:th=[csg.thread(p,p+d*1.35,.25,.12,'steel',14),paint(rod(p+d*1.33,p+d*1.45,.2,16,.14),'steel'),paint(rod(p-d*.07,p,.58,28),'steel')]
    hd=phillips(p-d*(.0 if k<3 else .07),-d,.42 if k<3 else .43,.28,'zinc' if k<3 else 'steel')
    o=mk(f'cluster_cover_screw_{k}',union([hd]+th),'zinc' if k<3 else 'steel',CO);origin(o,xf(CO,p))
    joint(f'cover_screw_{k}',CO,p,-d,.42,f'cluster_cover_screw_{k}','cluster_cover_lower',into='cluster_cover_upper' if k<3 else 'cluster_column',length=1.65 if k<3 else 1.45)
# ================================================================== SWITCH + CLOCK SPRING
cx=lambda a0,a1,r,n=48,r2=-1,t=0:rod((0,t,a0),(0,t,a1),r,n,r2)
def rb(c,s,b=.12):               # box with rounded edges
    c=np.array(c,float);s=np.array(s,float)/2-b;return csg.hull(*[csg.ball(c+s*(i,j,k),b,8) for i in(-1,1) for j in(-1,1) for k in(-1,1)])
P_=lambda g,mn:paint(g,mn)
cs_=csg.rev([(1.75,-8.05),(3.75,-8.05),(3.85,-7.95),(3.85,-7.2),(3.72,-7.1),(3.72,-6.95),(3.85,-6.85),(3.85,-6.35),(3.6,-6.1),(2.6,-6.1),(2.5,-6.2),(2.2,-6.2),(2.1,-6.1),(1.75,-6.1)],(0,0,0),(0,0,1),64)
parts=[cs_]
for q in(35,150,270):
    x,y=math.cos(math.radians(q)),math.sin(math.radians(q));e=csg.hull(rod((x*3.4,y*3.4,-8.0),(x*3.4,y*3.4,-7.7),.6,16),rod((x*4.15,y*4.15,-8.0),(x*4.15,y*4.15,-7.7),.38,16))
    e=e-cx(-9,-5,3.6);parts+=[P_(e,'clinner'),phillips((x*4.15,y*4.15,-7.7),(0,0,1),.3,.18,'zinc'),P_(rod((x*4.15,y*4.15,-8.9),(x*4.15,y*4.15,-7.72),.13,12),'zinc')]
spring=union(parts)
core=csg.rev([(1.75,-12.6),(3.1,-12.6),(3.3,-12.4),(3.3,-8.3),(3.1,-8.1),(1.75,-8.1)],(0,0,0),(0,0,1),48)
bod=[core]
for s in(-1,1):
    bod+=[rb((s*4.0,1.05,-10.55),(3.1,3.9,3.7)),rb((s*4.75,1.05,-8.62),(1.2,2.6,.5),.08),rb((s*3.6,-1.3,-11.0),(1.9,1.6,2.8)),rb((s*5.45,1.0,-10.6),(.5,2.3,2.6),.1)]
    bod+=[rb((s*4.0,3.05,a),(2.6,.24,.22),.06) for a in(-9.4,-10.2,-11.0,-11.8)]
    bod+=[P_(rb((s*4.0,-.0,-12.65),(2.0,1.7,.9),.1),'connector')]
for s in(-1,1):                  # dust shields that close the stalk openings from inside
    g=rounded([(-8.75,-1.6),(-8.75,3.75),(-10.6,4.05),(-14.6,.7),(-14.6,-1.6)],.4).extrude(.16);bod+=[P_(g.transform(np.array([[0,0,s,s*5.4],[0,1,0,0],[1,0,0,0]],float)),'clinner'),bx((s*4.9,-.4,-13.6),(s*5.45,-.25,-11.5)),bx((s*4.0,2.5,-11.4),(s*5.45,3.5,-11.2))]
bod+=[rb((0,3.3,-10.4),(3.2,1.0,3.2)),rb((0,-3.3,-10.4),(3.6,.9,3.2))]
swb=cut(union(bod),[cx(-14,-5,1.72)])
swb=cut(swb,[rod((s*5.35,.75,-10.6),(s*6.2,.95,-10.6),.62,24) for s in(-1,1)])
scr=[]
for r,t in((-2.6,2.75),(2.6,2.75),(0,-3.1)):scr+=[P_(rod((r,t,-8.35),(r,t,-8.05),.42,18),'clinner')]
# yellow air bag lead from the clock spring, taped to the switch loom under the column
yl=P_(csg.pipe([(1.2,-3.0,-7.4),(1.3,-3.95,-7.5),(1.5,-4.35,-8.6),(1.2,-4.5,-11.5),(.5,-4.3,-14.5),(.12,-3.75,-17.5)],.2,12,8),'clyellow')
bt_=P_(rb((1.2,-3.25,-7.35),(1.3,1.1,1.0),.1),'clyellow')
loom=P_(csg.pipe([(3.6,-1.6,-12.2),(3.0,-2.9,-13.2),(1.4,-3.55,-14.4),(.2,-3.62,-16.5),(.1,-3.62,-20.5),(.1,-3.5,-24),(.1,-3.05,-27),(.1,-3.05,-34.2)],.42,14,8),'tapeblk')
lo2=P_(csg.pipe([(-3.6,-1.9,-12.2),(-3.0,-2.9,-13.2),(-1.0,-3.6,-14.6),(-.05,-3.68,-16.6),(.1,-3.64,-18)],.3,12,8),'tapeblk')
sw=union([spring,swb]+scr+[yl,bt_,loom,lo2,P_(rb((.1,-3.1,-35.2),(1.7,1.0,2.4),.1),'connector'),P_(rb((.1,-3.1,-37.0),(1.5,.85,1.5),.1),'clinner')])
o=mk('cluster_switch',sw.simplify(.006),'clinner',CO);origin(o,xf(CO,(0,0,-10.5)));SWG=sw
# ------------------------------------------------------------------ stalks
def stalk(name,s,marks):
    A0=np.array((s*5.2,.7,-10.6));pts=[A0,(s*6.1,.95,-10.6),(s*7.0,1.6,-10.55),(s*7.7,2.9,-10.45),(s*8.4,3.95,-10.35),(s*9.5,4.5,-10.2),(s*10.6,4.7,-10.05)]
    arm=csg.pipe(pts,.43,18,5);K0=np.array(pts[-1],float)-np.array((s*.3,.06,.0));d=np.array((s*.97,.16,-.08));d/=np.linalg.norm(d)
    # knob: cone with a fine groove where the turning end begins
    prof=[(0,0),(.6,0),(.72,.08),(.78,.25),(1.06,3.1),(1.17,4.55),(1.17,4.62),(1.12,4.66),(1.12,4.72),(1.18,4.76),(1.27,6.4),(1.29,7.6),(1.25,7.85),(1.12,8.0),(.6,8.06),(0,8.07)]
    up_=np.array((0,.38,.92));up_-=d*(up_@d);up_/=np.linalg.norm(up_);x=np.cross(up_,d) # text side
    n=40;rg=[]
    for r,h in prof[1:-1]:
        e=[]
        for i in range(n):q=2*math.pi*i/n;e.append(K0+d*h+(x*math.sin(q)*.97+up_*math.cos(q))*r)
        rg.append(e)
    kn=loft(rg);end=[]
    g=union([P_(arm,'clinner'),P_(kn,'clknob'),P_(rod(K0-d*.12,K0+d*.2,.56,24),'clinner')])
    ob=mk(name,g,'clknob')
    rad=lambda h:float(np.interp(h,[p[1] for p in prof],[p[0] for p in prof]))
    # print on the driver's side: h along the knob, k across it (both in cm), laid on the cone
    hdir=1 if s>0 else -1        # reading direction is the driver's right
    ydir=x*s                     # across, up as the driver sees it
    if ydir[1]<0:ydir=-ydir
    def lay(mesh_v,lift):
        out=[]
        for X_,Y_ in mesh_v:
            h=X_ if s>0 else 8.07-X_;r=rad(h)+lift;q=Y_/max(r,.3);out.append(K0+d*h+(up_*math.cos(q)+ydir*math.sin(q)*.97)*r)
        return out
    objs=[ob]
    for kind,*a in marks:
        if kind=='t':
            s_,cx_,cy_,h_=a;t_=text('mk',s_,(cx_,cy_,0),h_,Matrix.Identity(3),'clmark','/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',0)
            bm=bmesh.new();bm.from_mesh(t_.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);vs=[(v.co.x,v.co.y) for v in bm.verts];fs=[[v.index for v in f.verts] for f in bm.faces if f.normal.z>0 or True];bm.free();bpy.data.objects.remove(t_)
            objs.append(('m',vs,fs))
        else:
            c=a[0];tr=c.to_mesh() if False else None;ex=c.extrude(.1).to_mesh64();v=np.array(ex.vert_properties)[:,:3];f=np.array(ex.tri_verts);kf=[t for t in f.tolist() if all(v[i,2]<1e-6 for i in t)];objs.append(('m',[tuple(q[:2]) for q in v],kf))
    res=[ob]
    for q in objs[1:]:
        _,vs,fs=q;P3=lay(vs,.012);used=sorted({i for f in fs for i in f});ix={i:j for j,i in enumerate(used)}
        ff=[]
        for f in fs:
            a_,b_,c_=[np.array(P3[i]) for i in f[:3]];nn_=np.cross(b_-a_,c_-a_);ff.append([ix[i] for i in (f if nn_@up_>0 else f[::-1])])
        res.append(obj('mk',[P3[i] for i in used],ff,'clmark',uv=[(0,0)]*len(used)))
    q=join(name,res);q.data.transform(CO);return origin(q,xf(CO,A0))
def ln(a,b,t=.055):              # stroke, subdivided so that it bends with the cone
    a=np.array(a,float);b=np.array(b,float);L=np.linalg.norm(b-a);n=max(1,int(L/.3));u=(b-a)/L;v=np.array((-u[1],u[0]))*t/2;p=[a+(b-a)*i/n for i in range(n+1)]
    return cs(np.concatenate([[q-v for q in p],[q+v for q in p][::-1]]))
def cu(*c):return m3.CrossSection.batch_boolean(list(c),m3.OpType.Add)
def circ(x,y,r,t=.055):return m3.CrossSection.circle(r,20).translate((x,y))-m3.CrossSection.circle(r-t,20).translate((x,y))
def lamp(x,y,k=1,low=False):     # head lamp sign: D with beams
    D=m3.CrossSection.circle(.17*k,20).translate((x,y));D=(D-m3.CrossSection.circle(.12*k,20).translate((x,y)));D=D^m3.CrossSection.square((1,1)).translate((x,y-.5));D=cu(D,ln((x+.02,y-.17*k),(x+.02,y+.17*k),.05*k))
    return cu(D,*[ln((x-.32*k,y+j*.1*k-(.06 if low else 0)),(x-.06,y+j*.1*k),.04*k) for j in(-1.2,0,1.2)])
def park(x,y):return cu(circ(x-.13,y,.09,.05),circ(x+.13,y,.09,.05),*[ln((x+s*.27,y+j*.07),(x+s*.37,y+j*.16),.035) for s in(-1,1) for j in(-1,0,1)])
def tri(x,y,s,k=.17):return cs([(x+s*k,y),(x-s*k*.5,y+k*.85),(x-s*k*.5,y-k*.85)] if s>0 else [(x+s*k,y),(x-s*k*.5,y-k*.85),(x-s*k*.5,y+k*.85)])
# wiper: open bracket with fanning lines to OFF, INT, I, II as in the photo
wm=[('t','OFF',4.05,.62,.4),('t','INT',4.05,.2,.4),('c',cu(ln((1.75,.30),(1.75,-.62)),ln((1.75,.30),(3.45,.62)),ln((1.95,.02),(3.45,.2)),ln((1.95,-.28),(3.45,-.24)),ln((1.75,-.62),(3.45,-.68)))),('c',ln((4.05,-.1),(4.05,-.4),.06)),('c',cu(ln((3.99,-.52),(3.99,-.84),.06),ln((4.13,-.52),(4.13,-.84),.06)))]
stalk('cluster_stalk_wiper',1,wm)
lm=[('c',park(2.35,.40)),('c',lamp(2.4,-.02)),('t','OFF',2.35,-.46,.3),('c',ln((2.95,.62),(2.95,-.66))),('c',cu(tri(4.45,0,1),tri(3.95,0,-1))),('c',lamp(5.75,.42)),('c',lamp(5.75,-.42,1,True)),('c',cu(ln((5.4,.0),(6.0,.0)),))]
stalk('cluster_stalk_lights',-1,lm)
# ================================================================== COLUMN
st=[]
sh=union([csg.rev([(0,-3.0),(.52,-3.0),(.6,-3.1),(.6,-4.1),(.78,-4.2),(.78,-5.1),(.95,-5.3),(.95,-13),(1.05,-13.1),(1.05,-58.3),(.8,-58.5),(.8,-59.45),(.62,-59.45),(.62,-60.15),(.8,-60.15),(.8,-60.75),(.7,-60.85),(0,-60.85)][::-1],(0,0,0),(0,0,1),32)])
spl=[rod((.8*math.cos(q),.8*math.sin(q),-5.1),(.8*math.cos(q),.8*math.sin(q),-4.15),.075,6) for q in np.arange(24)*2*math.pi/24]
sh=paint(union([sh,csg.thread((0,0,-4.1),(0,0,-3.02),.62,.18,'steel',18)])-union(spl),'steel')
tube_=csg.rev([(1.3,-57.6),(2.2,-57.6),(2.35,-57.4),(2.35,-14.3),(2.25,-14.1),(1.9,-13.3),(1.735,-13.1),(1.735,-10.5),(1.12,-10.5),(1.12,-14.0),(1.3,-14.0)],(0,0,0),(0,0,1),48)
tube_=P_(tube_,'metalblk')
bearing=P_(csg.rev([(1.0,-13.6),(1.7,-13.6),(1.7,-13.02),(1.0,-13.02)],(0,0,0),(0,0,1),32),'steel');low=P_(csg.rev([(1.0,-58.2),(1.9,-58.2),(1.9,-57.5),(1.0,-57.5)],(0,0,0),(0,0,1),32),'steel')
# lock housing: cast clamp round the tube, barrel for the lock, shear bolts on top
LB=LP-LD*.25
clampc=csg.rev([(2.35,-20.6),(3.0,-20.6),(3.12,-20.45),(3.12,-15.4),(3.0,-15.25),(2.35,-15.25)],(0,0,0),(0,0,1),40)
brl=csg.hull(rod(LP-LD*5.0,LP-LD*.55,1.42,32),rod(LP-LD*4.8,LP-LD*.8,1.5,32))
arm=csg.hull(csg.ball((1.8,-1.6,-19.2),1.0),csg.ball((1.8,-1.6,-17.2),1.0),rod(LP-LD*4.4,LP-LD*2.4,1.2,20))
lk=[clampc,brl,arm]+[rb((0,3.15,a),(3.6,.9,1.4),.12) for a in(-16.7,-19.2)]
cast_=P_(cut(union(lk),[cx(-22,-14,2.33)]),'clcast')
cast_=cut(cast_,[rod(LP-LD*.9,LP+LD*2,1.3,32)])
sb=[]
for a in(-16.7,-19.2):
    for r in(-1.2,1.2):sb.append(csg.rev([(0,3.55),(.36,3.55),(.36,3.8),(.2,3.86),(.16,3.95),(0,3.95)],(r,0,a),(0,1,0),20))
sb=[P_(x,'steel') for x in sb]
ld=lambda h:LP+LD*h
bez=P_(csg.rev([(1.18,-.85),(1.58,-.85),(1.66,-.75),(1.66,-.12),(1.55,0),(1.24,0),(1.18,-.06)],LP,LD,40),'clinner')
rot_=csg.rev([(0,-1.4),(1.16,-1.4),(1.16,-.14),(1.08,-.06),(0,-.06)],LP,LD,36)
LU=np.array((0,1,0.));slot=csg.prism([(-.07,-.44),(.07,-.44),(.07,.44),(-.07,.44)],2,LP-LD*.9,LD,LU);dish=csg.rev([(0,-.12),(.62,-.12),(.72,-.05),(.72,.1),(0,.1)],LP,LD,32)
rot_=P_(cut(rot_,[slot,dish]),'steel');slf=P_(csg.prism([(-.12,-.5),(.12,-.5),(.12,.5),(-.12,.5)],.1,LP-LD*.88,LD,LU),'bore')
# the key positions, read off the drawing in the owner's manual 5-2: degrees from the right, as the driver sees them
KEY={'LOCK':180,'ACC':128,'ON':83,'START':34};rem=[]
from cl_unit import word
for w_,a_ in KEY.items():
    n_=len(w_);st_=9.4
    for i,ch in enumerate(w_):
        q_=math.radians(a_+(n_-1-2*i)/2*st_);o_=np.array((math.cos(q_),math.sin(q_)));up_=np.cross(LU,LD)*o_[0]+LU*o_[1]
        rem.append(P_(csg.place(word(ch,.19,'Inter-Bold.otf',1.4,0,1).translate((-1.4,0)).rotate(-90).translate((1.4,0)).extrude(.05),LP-LD*.03,LD,up_),'markw'))
isw=P_(union([rod(LP-LD*6.0,LP-LD*4.9,1.25,24)]),'connector')
# upper mounting bracket: plate with two wings, cheeks welded to the tube
plate=csg.prism([(6.6,-3),(6.6,3),(-6.6,3),(-6.6,-3)],.3,(0,2.75,-40),(0,1,0),(1,0,0),.05)
plate=cut(plate,[rod((s*5.3,2,-40),(s*5.3,5,-40),.5,18) for s in(-1,1)]+[bx((s*5.3-.42,2,-36.0),(s*5.3+.42,5,-38.6)) for s in(-1,1)])
chk=[csg.prism([(-1.6,2.6),(2.85,2.6),(2.85,-2.6),(1.2,-2.6),(-1.6,-1.2)],.28,(s*2.3-.14,0,-40),(1,0,0),(0,1,0)) for s in(-1,1)]
flg=[bx((s*6.6-.12,2.05,-46.9),(s*6.6+.12,2.95,-41.1)) for s in(-1,1)]
ub=P_(cut(union([plate]+chk+flg),[cx(-49,-39,2.33)]),'metalblk')
bts=[]
for s in(-1,1):bts+=[csg.bolt((s*5.3,2.75,-40),(0,-1,0),.55,mat='metalblk'),csg.thread((s*5.3,2.75,-40),(s*5.3,4.6,-40),.38,.18,'metalblk',12)]
# tab that takes the front cover screw
(r3,t3,a3)=sc[2][0]
tb=csg.hull(bx((r3-.75,t3+.35,a3-.75),(r3+.75,t3+.65,a3+.75)));tb=union([tb,bx((r3-.75,t3+.35,a3-.75),(r3-.5,-1.2,a3+.75)),bx((r3+.5,t3+.35,a3-.75),(r3+.75,-1.2,a3+.75)),rod((r3,t3+.6,a3),(r3,t3+1.0,a3),.48,6)])
tb=P_(cut(tb,[cx(-26,-20,2.33),rod((r3,t3-1,a3),(r3,t3+1.6,a3),.27,18)]),'metalblk')
# loom clamp on the tube
lc=P_(union([csg.rev([(2.34,-28.2),(2.5,-28.2),(2.5,-27.4),(2.34,-27.4)],(0,0,0),(0,0,1),40),cut(rod((.1,-3.05,-28.2),(.1,-3.05,-27.4),.56,20),[rod((.1,-3.05,-29),(.1,-3.05,-27),.43,20),cx(-29,-27,2.45)]),]),'zinc')
cb=P_(cut(union([bx((-.65,-2.59,-36.2),(.85,-1.5,-34.3))]),[cx(-37,-33,2.33)]),'metalblk')
# lower mounting bracket. The shaft ends in splines with a groove for the bolt of the intermediate shaft (cl_shaft.py)
lp_=csg.prism([(5.1,-1.25),(5.4,2.2),(3.6,3.5),(-3.6,3.5),(-5.4,2.2),(-5.1,-1.25)],.35,(0,-.2,-54.8),(0,0,1),(1,0,0),.05)
lp_=cut(lp_,[cx(-56,-53,2.33)]+[rod((s*4.2,-.6,-56),(s*4.2,-.6,-53),.5,18) for s in(-1,1)]);lb=[lp_]+[csg.prism([(-1,0),(2.2,0),(-1,2.6)],.25,(s*2.6-.12 if s>0 else -2.72,0,-54.5),(1,0,0),(0,1,0)) for s in()]
gus=[bx((s*2.2,-.14,-54.6),(s*4.6,.14,-52.2)) for s in(-1,1)]
rim_=csg.rev([(2.3,-54.8),(2.44,-54.8),(2.44,-52.4),(2.3,-52.4)],(0,0,0),(0,0,1),40)
lb=P_(cut(union(lb+[rim_]+[csg.hull(bx((s*2.5,-.14,-54.6),(s*4.8,.14,-54.5)),bx((s*2.5,-.14,-54.6),(s*2.6,.14,-52.5))) for s in(-1,1)]),[cx(-56,-50,2.33)]),'metalblk')
for s in(-1,1):bts+=[csg.bolt((s*4.2,-.6,-54.45),(0,0,1),.5,mat='zinc'),csg.thread((s*4.2,-.6,-54.5),(s*4.2,-.6,-56.6),.35,.2,'zinc',12)]
cc=union([sh,tube_,bearing,low,cast_]+sb+[bez]+rem+[isw,ub]+bts+[tb,lc,cb,lb])
cc=cc-bx((-1.8,93,-4.8),(.8,95.1,-3)).transform(np.array(CO.inverted()@HM)[:3])      # clear of the lower bar of the hood
cc=cc-bx((-.9,-3.6,-58.5),(.9,-2.15,-52.6))      # clear of the lower edge of the dashboard
o=mk('cluster_column',cc.simplify(.008),'metalblk',CO);origin(o,xf(CO,(0,0,-31)))
joint('column_mount_left',CO,(-5.3,3.05,-40),(0,1,0),.76,'cluster_column','dash');joint('column_mount_right',CO,(5.3,3.05,-40),(0,1,0),.76,'cluster_column','dash')
joint('column_lower_left',CO,(-4.2,-.6,-54.8),(0,0,-1),.7,'cluster_column','body');joint('column_lower_right',CO,(4.2,-.6,-54.8),(0,0,-1),.7,'cluster_column','body')
joint('wheel_on_shaft',CO,(0,0,-4.6),(0,0,1),1.56,'cluster_steering_wheel','cluster_column');joint('stalk_lights',CO,(-5.2,.7,-10.6),(-1,0,0),.86,'cluster_stalk_lights','cluster_switch');joint('stalk_wiper',CO,(5.2,.7,-10.6),(1,0,0),.86,'cluster_stalk_wiper','cluster_switch')
# the lock cylinder turns with the key: both are drawn at LOCK, with the slot level
def turned(n,g,mt,p):o=mk(n,g,mt,CO);origin(o,xf(CO,p))
turned('cluster_lock_cylinder',union([rot_,slf]).simplify(.004),'steel',LP-LD*1.4)
KEYIN=.76               # how far the blade is in. The size of the key is an estimate, no drawing has one
def kp(o,t):return csg.place(o.extrude(t),LP-LU*t/2,LU,np.cross(LD,LU))          # outline: across the key, out of the lock
key=[P_(kp(cs([(-.38,-KEYIN),(.38,-KEYIN),(.4,-.6),(.4,1.2),(-.4,1.2),(-.4,-.6)]),.11),'steel'),
    P_(cut(csg.prism(rounded([(-.6,.5),(.6,.5),(1.5,1.55),(1.6,3.2),(1.0,4.1),(-1.0,4.1),(-1.6,3.2),(-1.5,1.55)],.45).to_polygons()[0],.76,LP-LU*.38,LU,np.cross(LD,LU),.2),[rod(LP+LD*3.4-LU,LP+LD*3.4+LU,.3,24)]),'clknob')]
turned('cluster_key',union(key).simplify(.004),'clknob',LP-LD*KEYIN)
joint('lock_cylinder',CO,LP-LD*1.4,LD,2.32,'cluster_column','cluster_lock_cylinder');joint('key',CO,LP-LD*KEYIN,LD,.88,'cluster_lock_cylinder','cluster_key');joint('switch_on_column',CO,(0,0,-13),(0,0,-1),3.3,'cluster_switch','cluster_column')
# ================================================================== WHEEL
RR=16.95;wh=[]
SE=[(-24,49)]                    # perforated grip, degrees above horizontal
def gr(q):                       # q in degrees 0..360 -> (inside grip, minor radius)
    h=q if q<=90 else 180-q if q<=270 else q-360
    g=-24<h<49;r=1.42+(.13+.17*math.exp(-((h-40)/11)**2) if g else 0);
    for e in(-24,49):r-=.1*math.exp(-((h-e)/.55)**2)
    return g,r
def rimpiece(q0,q1,mt,n,seg=20):
    vs=[];uv=[];fs=[]
    L=max(1,round(math.radians(q1-q0)*RR*MATS[mt]['uvs']));ru=max(1,round(2*math.pi*1.5*MATS[mt]['uvs']))
    qs=list(np.linspace(q0,q1,n+1))
    if mt=='clperf':qs=sorted(qs+[q0+.35,q0+.8,q1-.35,q1-.8])
    for q in qs:
        r=gr((q%360) if q not in(q0,q1) else ((q+(1e-3 if q==q0 else -1e-3))%360))[1];c,s=math.cos(math.radians(q)),math.sin(math.radians(q))
        for j in range(seg+1):
            f=2*math.pi*j/seg;x=RR+r*math.cos(f)*1.0;vs.append((x*c,x*s,r*.96*math.sin(f)));uv.append(((q-q0)/(q1-q0)*L,j/seg*ru))
    s=seg+1
    for i in range(len(qs)-1):
        for j in range(seg):fs.append((i*s+j,(i+1)*s+j,(i+1)*s+j+1,i*s+j+1))
    return obj('rim',vs,fs,mt,uv=uv)
wo_=[rimpiece(49,131,'clleather',38),rimpiece(-24,49,'clperf',36),rimpiece(131,204,'clperf',36),rimpiece(204,336,'clleather',56)]
stz=[]
for i in range(150):             # stitches along the inside of the rim
    q=2*math.pi*(i+.5)/150;hq=math.degrees(q)
    if min(abs((hq-e+180)%360-180) for e in(0,180,270))<9:continue
    r=gr(hq)[1];c=np.array((math.cos(q),math.sin(q),0));t=np.array((-math.sin(q),math.cos(q),0));p=c*(RR-r+.0);stz.append(csg.hull(csg.ball(p-t*.17+np.array((0,0,.13)),.045,4),csg.ball(p+t*.17-np.array((0,0,.13)),.045,4)))
def shape(k,a,sx=1.0,sy=1.0,n=72):    # cushion outline: rounded shield, wider on top
    o=[]
    for i in range(n):
        q=2*math.pi*i/n;c,s=math.cos(q),math.sin(q);e=2.6;r=1/((abs(c)/7.9)**e+(abs(s)/(6.4 if s>0 else 7.3))**e)**(1/e)
        x=r*c;y=r*s;x*=1+.05*y/7;o.append((x*k*sx,y*k*sy+.1,a))
    return o
pad=loft([shape(.97,-2.35),shape(1.0,-2.2),shape(1.0,-1.1),shape(.985,-.65),shape(.95,-.25),shape(.905,.03),shape(.895,-.03),shape(.885,.03),shape(.87,.17),shape(.8,.38),shape(.66,.62),shape(.48,.8),shape(.28,.9),shape(.1,.94)])
back=loft([[(4.1*math.cos(q),4.1*math.sin(q)-.2,-4.8) for q in np.arange(72)*2*math.pi/72],[(4.25*math.cos(q),4.25*math.sin(q)-.2,-4.65) for q in np.arange(72)*2*math.pi/72],[(4.5*math.cos(q),4.5*math.sin(q)-.2,-4.1) for q in np.arange(72)*2*math.pi/72],shape(.78,-3.5),shape(.95,-3.1),shape(.98,-2.9),shape(.98,-2.45),shape(.94,-2.4)])
neck=loft([shape(.94,-2.42),shape(.94,-2.3)])
def spoke(q,w0,w1):
    q=math.radians(q);c=np.array((math.cos(q),math.sin(q),0));t=np.array((-math.sin(q),math.cos(q),0));rg=[]
    ky=[(4.5,w0*1.12,-2.5,1.8),(7.2,w0*1.1,-2.05,1.75),(8.6,w0*.93,-1.7,1.55),(10.2,w0*.76,-1.3,1.35),(12.2,w1,-.85,1.2),(14.2,w1*1.02,-.42,1.15),(15.4,w1*1.18,-.15,1.2),(16.1,w1*1.45,-.03,1.2),(16.6,w1*1.7,0,1.1)]
    ky=np.array(ky);rs=np.concatenate([np.linspace(4.5,7.2,3)[:-1],np.linspace(7.2,15.4,12),[15.8,16.2,16.6]]);from scipy.interpolate import PchipInterpolator as PI;fn=PI(ky[:,0],ky[:,1:])
    for r in rs:
        wd,a,h=fn(r)
        ring_=[]
        for i in range(28):f=2*math.pi*i/28;x=math.copysign(abs(math.cos(f))**.55,math.cos(f))*wd/2;y=math.copysign(abs(math.sin(f))**.7,math.sin(f))*h/2;ring_.append(c*r+t*x+np.array((0,0,a+y)))
        rg.append(ring_)
    return loft(rg)
sp=[spoke(3,5.6,3.6),spoke(177,5.6,3.6),spoke(270,5.2,3.4)]
bore_=[cx(-6,-4.1,.85),cx(-4.2,-2.9,1.3)]
hub=cut(union([P_(pad,'clcover'),back,neck]+[P_(x,'clcover') for x in sp]),bore_)
for e,g,h in((49,1.545,1.335),(131,1.335,1.545),(204,1.46,1.335),(336,1.335,1.46)):         # filler under each seam of the grip
    t=lambda d:np.array((RR*math.cos(math.radians(e+d)),RR*math.sin(math.radians(e+d)),0));wo_.append(mk('seam',rod(t(-.45),t(.45),g,28,h),'clthread'))
wo_.append(mk('hub',union([hub]+[P_(x,'clthread') for x in stz]).simplify(.008),'clinner'))
o=join('cluster_steering_wheel',wo_);o.data.transform(CO);origin(o,xf(CO,(0,0,0)))
# ------------------------------------------------------------------ nothing may cut into its neighbour
TC=lambda g:g.transform(np.array(CO)[:3]);TH=lambda g:g.transform(np.array(HM)[:3])
Gs={'hood':TH(ho),'upper':TC(up),'lower':TC(lo),'switch':TC(sw),'column':TC(cc),'wheel hub':TC(hub),'clips':TH(union([clip(p) for _,p in CLIPS]))}
for k_ in('cluster_stalk_wiper','cluster_stalk_lights','cluster_cover_screw_1','cluster_cover_screw_2','cluster_cover_screw_3'):
    q_=bpy.data.objects[k_];d_=q_.data.copy();d_.transform(q_.matrix_basis);t_=bpy.data.objects.new('t',d_)
    if 'stalk' in k_:
        bm=bmesh.new();bm.from_mesh(d_);bmesh.ops.delete(bm,geom=[f for f in bm.faces if d_.materials[f.material_index].name=='clmark'],context='FACES');bm.to_mesh(d_);bm.free()
    Gs[k_]=csg.solid(t_)
P_c=[seen(a,b,0) for a,b in OUTL];ol=[(a,b) for a,b in OUTL]+[(-a,b) for a,b in OUTL[::-1][:-1]]
Gs['cluster stand-in']=csg.loft([[tuple(CL@V((a*f,b*f,n))) for a,b in ol] for f,n in((.93,-6),(.98,0),(1,1.8))]).as_original()
GL=csg.loft([[tuple(CL@V((a,b,n_(b)))) for a,b in ol] for n_ in(lambda v:0,Nf)]);Gs['cluster stand-in']=union([Gs['cluster stand-in'],GL])
ks=list(Gs)
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        v=inter(Gs[a],Gs[b])
        if v.volume()>1e-4:q_=v.bounding_box();print('CUTS',a,'/',b,round(v.volume(),4),'at',[round(x,1) for x in q_])
        elif Gs[a].min_gap(Gs[b],.06)<.05:print('close',a,'/',b,round(Gs[a].min_gap(Gs[b],.06),3))
# ================================================================== save
names=['cluster_hood','cluster_hood_clips','cluster_steering_wheel','cluster_switch','cluster_stalk_lights','cluster_stalk_wiper','cluster_cover_upper','cluster_cover_lower','cluster_cover_screw_1','cluster_cover_screw_2','cluster_cover_screw_3','cluster_column','cluster_lock_cylinder','cluster_key']
obs=[bpy.data.objects[n] for n in names];tot=0
for n,o in zip(names,obs):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces);bm.free()
    k=sum(len(p.vertices)-2 for p in o.data.polygons);tot+=k;print(n,k,'tris')
print('TOTAL',tot)
for i in bpy.data.images:
    if 'cl_' in i.name and not i.packed_file:i.pack()
bpy.data.libraries.write(WORK+'/cl_column.blend',set(obs),fake_user=True)
json.dump(JT,open(WORK+'/cl_column_joints.json','w'),indent=1)
