"""Center console with its open storage box, boot, knob, lever, tunnel, 5 screws and 2 screw covers -> work/dash_console.blend
Joints come from spec/dash_anchors.json. The storage box follows ref/others/console_lock_interface.json; the lid, hinge, latch and lock are another job's."""
from dashlib import *
import json
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from mathutils import noise
M=csg.M;union=csg.union;cut=csg.cut;rod=csg.rod;m3=csg.m
BX=json.load(open(ROOT+'/ref/others/console_lock_interface.json'));BL=BX['local'];BO_=V(BX['origin'])+V((0,35,.5))      # the storage box moves with the lid: place.py, group "lid"
def B(x,y,z):return BO_+V((x,y,z))          # point given in the storage box file
begin();mat('stitchgrey',(92,93,96),.7);
TH=.3;COLL=lib.col
def make(n,g,m,ang=34):
    print('   raw',n,g.num_tri());return csg.make(n,g,m,COLL,MATS,ang)
KEEP=[(at('console.screw_side_'+e),1.15) for e in 'lr']                # round edges that are handled: no thinning there
kept=lambda p:any((V(p)-c).length<r for c,r in KEEP)
def thin(P,F,LM,co=.9988):
    """takes out points that lie in a (nearly) flat place, as long as no edge gets over the limit"""
    F=dict(enumerate(F));st={}
    for n,f in F.items():
        for v in f[:3]:st.setdefault(v,set()).add(n)
    def nq(a,b,c):
        A,B,C=P[a],P[b],P[c];u=B-A;w=C-A;x=np.array((u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]));l=math.sqrt(x@x);d=C-B;m=max(u@u,w@w,d@d)
        return (x/l if l>1e-12 else x),l/m,m
    for turn_ in range(5):
        k=0
        for v in sorted(st,key=lambda v:-len(st[v])):
            fs=st.get(v)
            if not fs or kept(P[v]):continue
            I=[(n,nq(*F[n][:3])) for n in fs];big=max(I,key=lambda i:i[1][1]);N0=big[1][0]
            if any(i[1][0]@N0<co for i in I if i[1][1]>.002) or len({F[n][3] for n in fs})>1:continue
            nb={}
            for n in fs:
                for u in F[n][:3]:
                    if u!=v:nb[u]=nb.get(u,0)+1
            if any(c!=2 for c in nb.values()):continue
            q0=min(i[1][1] for i in I);best=None
            for u in nb:
                if len({w for n in st[u] for w in F[n][:3]}&(set(nb)-{u}))!=2:continue
                new=[];q=9
                for n in fs:
                    f=F[n]
                    if u in f[:3]:continue
                    g_=tuple(u if x==v else x for x in f[:3]);N,a,m=nq(*g_)
                    if m>LM or N@N0<co or a<min(.2,q0*1.01):q=-1;break
                    q=min(q,a);new.append((*g_,f[3]))
                if q>0 and new and(best is None or q>best[0]):best=(q,u,new)
            if not best:continue
            for n in list(fs):
                for x in F[n][:3]:st[x].discard(n)
                del F[n]
            for f in best[2]:
                n=nq.__dict__['n']=nq.__dict__.get('n',10**7)+1;F[n]=f
                for x in f[:3]:st[x].add(n)
            k+=1
        if k<20:break
    use=sorted({v for f in F.values() for v in f[:3]});ix={v:i for i,v in enumerate(use)};P[:]=[P[v] for v in use]
    return [(ix[f[0]],ix[f[1]],ix[f[2]],f[3]) for f in F.values()]
def lighter(o,ratio=1,ang=34,edge=2.98,co=.9988):
    """few, well shaped faces with no edge over 3 cm: always halves the longest edge, together with the face on its other side"""
    if ratio<1:g_=o.vertex_groups.new(name='k');g_.add([v.index for v in o.data.vertices if not kept(v.co)],1,'REPLACE');d=o.modifiers.new('d','DECIMATE');d.ratio=ratio;d.vertex_group='k';app(o)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=3e-4)
    bmesh.ops.beautify_fill(bm,faces=bm.faces,edges=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(9)<.02 and e.link_faces[0].material_index==e.link_faces[1].material_index])
    bm.to_mesh(o.data);bm.free();o.data.update();print('   split',o.name,len(o.data.polygons))
    me=o.data;me.calc_loop_triangles();q={};ix=[];P=[]
    for v in me.vertices:
        k=tuple(round(c*4000) for c in v.co)
        if k not in q:q[k]=len(P);P.append(np.array(v.co))
        ix.append(q[k])
    F=[(*(ix[v] for v in t.vertices),me.polygons[t.polygon_index].material_index) for t in me.loop_triangles];F=[f for f in F if len(set(f[:3]))==3]
    ln=lambda a,b:float(((P[a]-P[b])**2).sum());LM=edge**2
    for _ in range(400):
        E={}
        for n,f in enumerate(F):
            for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])):
                if ln(a,b)>LM:E.setdefault((min(a,b),max(a,b)),[]).append(n)
        if not E:break
        used=set();new=[];dead=set()
        for (a,b),fs in sorted(E.items(),key=lambda e:-ln(*e[0])):
            if used&set(fs):continue
            used|=set(fs);m_=len(P);P.append((P[a]+P[b])/2)
            for n in fs:
                f=F[n];k=[i for i in range(3) if f[i] in(a,b) and f[(i+1)%3] in(a,b)][0];x,y,z=f[k],f[(k+1)%3],f[(k+2)%3];dead.add(n);new+=[(x,m_,z,f[3]),(m_,y,z,f[3])]
        F=[f for n,f in enumerate(F) if n not in dead]+new
    n0=len(F);F=thin(P,F,LM,co);print('   thin',n0,len(F))
    nm=bpy.data.meshes.new(me.name);nm.from_pydata([tuple(p) for p in P],[],[f[:3] for f in F]);nm.update()
    for x in me.materials:nm.materials.append(x)
    nm.polygons.foreach_set('material_index',[f[3] for f in F]);o.data=nm;sm(o,ang);return o
def curve(knots,sig=.9):
    k=np.array(knots,float);p=PchipInterpolator(k[:,0],k[:,1]);y=np.arange(k[0,0],k[-1,0]+.01,.1);z=gaussian_filter1d(p(y),sig/.1,mode='nearest')
    return lambda q:float(np.interp(q,y,z))
def S(t):t=min(1,max(0,t));return t*t*(3-2*t)
def stops(*k):
    """like curve, for values that hold and then change"""
    return curve(k,1.3)
def boxm(x0,x1,y0,y1,z0,z1):return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
# ------------------------------------------------ shape of the console: height of the middle line, half widths, lower edge
b_=at('console.boot');sw=at('console.window_switch')
CZ=BL['console_top_beside_lid']['crown_z'];BF=BO_.y+BL['opening']['y'][0];BR=BO_.y+BL['opening']['y'][1];KH_=B(*BL['key_hole']['center']);KEEP.append((KH_,1.3));KEEP.append((B(*BL['strap_slot']['center']),1.0))
YF,YR=114.0,195.0                                                     # front ends of the legs beside the panel, rear end
ZE=BO_.z+1.0                                                         # height of the deck where it turns into the rear face
zc=curve([(90,b_.z-3.3),(114.4,-26.1),(119,-26.07),(123.5,-26.0),(127,b_.z),(131.5,b_.z+.45),(135.4,sw.z-.18),(139,sw.z),(142.6,sw.z+.2),(147,-23.6),(151,-23.2),(155.5,-22.4),(159.5,-21.35),(162.4,-20.5),(164.7,BO_.z+CZ),(187.6,BO_.z+CZ),(190.4,KH_.z+.03),(193,ZE+1.05),(195,ZE+.8),(205,ZE+.8)])
XS=at('console.screw_side_l').x
# half widths of the deck and of the foot, passenger side (index 0) and driver's side (1). Scans and photo from above: the flanks open toward the front, the driver's side steps in beside the parking brake
WT=(stops((90,XS),(119.4,XS),(121.6,11.35),(124.8,10.2),(129,9.35),(135,9.05),(148,9.0),(164,8.98),(205,8.98)),
    stops((90,XS),(119.5,XS),(121.6,11.2),(124.6,9.3),(128,7.85),(133,7.15),(139,7.0),(153.5,7.0),(158.5,7.4),(163.2,8.5),(165.4,8.98),(205,8.98)))
WB=(stops((90,XS),(119.6,XS),(122.6,11.9),(129,11.45),(139,11.25),(190,11.1),(205,11.0)),
    stops((90,XS),(119.8,XS),(122.4,11.3),(125.6,9.8),(131,8.5),(137,7.95),(153,7.9),(159.5,8.5),(166,10.0),(172,10.9),(178,11.1),(205,11.0)))
zb=lambda y:-39.6                                                    # cut to the tunnel and the floor later
FL_=8.38                                                             # the arch over the box runs from the middle to the side in one curve
RXS=(stops((90,2.4),(120,2.4),(141,2.6),(152,3.5),(158,5.6),(162.2,7.8),(164.6,FL_),(205,FL_)),
    stops((90,2.4),(118.8,2.4),(124,1.75),(131,1.45),(151,1.5),(156.5,2.6),(160.5,5.4),(163,7.5),(164.8,FL_),(205,FL_)))
RZ=curve([(90,2.2),(120,2.2),(140,2.4),(153.5,2.9),(162.2,3.7),(164.6,CZ+.6),(205,CZ+.6)])
EXf=curve([(90,2.25),(150.5,2.25),(163.2,2.1),(205,2.1)])
CR=lambda y:(.04+.12*S((y-114.6)/7))*(1-S((y-151)/12))
def crown(x,w,y):return CR(y)*(min(1,abs(x)/w))**2
def ztop(x,y):
    """height of the outer skin"""
    e=int(x>0);w=WT[e](y);rx=RXS[e](y);a=abs(x);z=zc(y)-crown(a,w-rx,y)
    EX=EXf(y)
    if a>w-rx:u=min(1,(a-w+rx)/rx);z-=(RZ(y)-CR(y))*(1-(1-u**EX)**(1/EX))
    return z
def section(y,t=0,q=0,zlow=None,qz=None):
    """ring of points of the outside (t = inwards by the wall), q, qz = rounding of the sides and of the top towards the rear end"""
    qz=q if qz is None else qz;EX=EXf(y);z0=zc(y)-t-qz;rz=RZ(y)-t*.6;fine=t<=0;H=[]
    for e in(0,1):
        w=WT[e](y)-t-q;wb=WB[e](y)-t-q;rx=min(RXS[e](y)-t*.6,w-.5);h=[]
        for u in((0,.2,.4,.6,.8,1) if fine else (0,.5,1)):h.append((u*(w-rx),z0-crown(u*(w-rx),w-rx,y)))
        ns=12 if fine else 7
        for i in range(1,ns+1):
            a=math.pi/2*i/ns;c,s=math.sin(a)**(2/EX),math.cos(a)**(2/EX);h.append((w-rx+rx*c,z0-CR(y)-(rz-CR(y))*(1-s)))
        zs=z0-rz;ze=zb(y);k=5 if fine else 3
        for i in range(1,k+1):f=i/k;h.append((w+(wb-w)*(f+.35*(f-1)*f),zs+(ze-zs)*f))
        if zlow is not None:h.append((wb,zlow))
        H.append(h)
    sh=.17*S((y-188.5)/5)                                             # the rear face leans, the deck does not
    f=lambda x,z:(x,y-sh*max(0,ZE-z),z)
    return [f(-x,z) for x,z in H[0][:0:-1]]+[f(x,z) for x,z in H[1]]
# what the console stands on: tunnel and floor of the car (rear body, rear_if.py: TUNNEL, FLOOR_PROFILE)
TUNR=[(0,-38.1),(7.5,-38.2),(9.6,-38.5),(11.6,-39.3),(13.0,-41.2),(14.2,-42.6),(24.4,-42.6)];RAMP=[(175.2,-54.75),(183.5,-37.1),(184.5,-35.05),(185.5,-33.35),(186.0,-33.2),(198.6,-33.2)]
BEND=RAMP[:1]+[(182.3,-38.4),(183,-37.95)]+RAMP[1:]      # the sheet of the rear floor is rounded where tunnel and ramp meet (measured on rear_floor)
tunz=lambda x:float(np.interp(abs(x),*zip(*TUNR)));rampz=lambda y:float(np.interp(y,*zip(*RAMP)))
def alongy(c,y0,y1):return c.extrude(y1-y0).transform(np.array(((1,0,0,0),(0,0,-1,y1),(0,1,0,0)),float))       # flat shape (x,z) drawn out from y0 to y1
tl_=[(-x,z) for x,z in TUNR[:0:-1]]+TUNR;ground=lambda e:union([alongy(csg.cs(tl_+[(24.4,-60),(-24.4,-60)]),90,200),csg.prism(BEND+[(198.6,-60),(175.2,-60)],80,(-40,0,0),(1,0,0),(0,1,0))]).translate((0,0,e))
def body(t,y0,zlow=None):
    R=2.0;ye=YR-t;ys=list(np.arange(y0,ye-R,1.5 if t<=0 else 2.2))+[ye-R];r=[section(y,t,0,zlow) for y in ys]
    ne=8 if t<=0 else 5
    for i in range(1,ne+1):a=math.pi/2*i/ne;q=1-math.cos(a);r.append(section(ye-R+R*math.sin(a),t,q*(1.9-t*.4),zlow,q*(.85-t*.3)))
    return csg.loft(r)
OUT=body(0,YF);INN=body(TH,YF-3,-60.)
shell=OUT-INN
# ------------------------------------------------ outlines laid on the skin
def outline(cor,n=7):
    """[(x,y,corner radius)] in order -> points and outward normals, so that an outline can be widened or narrowed"""
    P=[];N=[];k=len(cor);ar=sum(cor[i][0]*cor[(i+1)%k][1]-cor[(i+1)%k][0]*cor[i][1] for i in range(k))
    if ar<0:cor=cor[::-1]
    for i in range(k):
        a,b,c=[np.array(cor[(i+d)%k][:2],float) for d in(-1,0,1)];r=cor[i][2];e=(b-a)/np.linalg.norm(b-a);f=(c-b)/np.linalg.norm(c-b)
        n0=np.array((e[1],-e[0]));n1=np.array((f[1],-f[0]));th=math.acos(max(-1,min(1,e@f)));m=b-e*r*math.tan(th/2)-n0*r
        for j in range(n+1):
            w=j/n;v=(n0*math.sin((1-w)*th)+n1*math.sin(w*th))/math.sin(th);P.append(m+v*r);N.append(v)
    P2=[];N2=[]
    for i in range(len(P)):                                      # long straight sides follow the curved skin
        a,b=P[i],P[(i+1)%len(P)];d=np.linalg.norm(b-a);c=max(1,round(d/1.6))
        for j in range(c):P2.append(a+(b-a)*j/c);N2.append(N[i] if np.linalg.norm(N[i]-N[(i+1)%len(P)])<.01 else N[i])
    return np.array(P2),np.array(N2)
def ringat(o,off,z):
    P,N=o;q=P+N*off;return [(x,y,z(x,y)) for x,y in q]
def pocket(o,rows):return csg.loft([ringat(o,a,z) for a,z in rows])
D=lambda d:(lambda x,y:ztop(x,y)+d)
F=lambda z:(lambda x,y:z)
LIP=[(0,D(-.5)),(.03,D(-.24)),(.11,D(-.09)),(.24,D(-.015)),(.42,D(.04)),(.42,D(2))]      # rounded upper edge of an opening
def torus(o,prof):
    """closed profile [(offset, height above the skin)] run round an outline"""
    R=[ringat(o,a,D(d)) for a,d in prof];K=len(R[0]);n=len(R);v=np.array(R).reshape(-1,3);f=[]
    for i in range(n):
        for j in range(K):a,b=i*K+j,i*K+(j+1)%K;c,d=(i+1)%n*K+(j+1)%K,(i+1)%n*K+j;f+=[(a,b,c),(a,c,d)]
    f=np.array(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g=M(m3.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return g
adds=[];cuts=[]
# shift opening with a raised rim
sx,sy=J['console.boot']['size'];BO=outline([(-sx/2,b_.y-sy/2,1.7),(sx/2,b_.y-sy/2,1.7),(sx/2-.9,b_.y+sy/2,2.3),(-sx/2+.9,b_.y+sy/2,2.3)],6)
adds.append(torus(BO,[(0,-.75),(0,.2),(.06,.31),(.2,.37),(.42,.35),(.6,.25),(.72,.1),(.78,-.12),(.3,-.2),(.3,-.75)]))
cuts.append(pocket(BO,[(0,D(-3)),(0,D(2))]))
# opening for the window switch, on the plane of its joint
wx,wy=J['console.window_switch']['size'];SO=outline([(-wx/2,sw.y-wy/2,.5),(wx/2,sw.y-wy/2,.5),(wx/2,sw.y+wy/2,.5),(-wx/2,sw.y+wy/2,.5)],4)
cuts.append(pocket(SO,[(0,D(-2)),(0,D(-.07)),(.07,D(.01)),(.07,D(1))]))
# bracket below it
ss=at('console.screw_switch');bz=ss.z
arm=lambda s:csg.prism([(ss.y-1.6,bz-.25),(ss.y+1.6,bz-.25),(ss.y+2.6,zc(ss.y+2.6)-.2),(ss.y-1.6,zc(ss.y-1.6)-.2)],.3,(0,0,0),(1,0,0),(0,1,0)).translate((3.4 if s>0 else -3.7,0,0))
adds+=[arm(1),arm(-1),boxm(-3.7,3.7,ss.y-1.6,ss.y+1.12,bz-.25,bz),rod(ss-V((0,0,.25)),ss,.95,24)]
cuts.append(rod(ss-V((0,0,1)),ss+V((0,0,.1)),.29,18))
# two trays: walls below the skin, then the hollow with a round lip
def tray(cor,fl):
    o=outline(cor,6);adds.append(pocket(o,[(-.7,F(fl-TH)),(-.1,F(fl+.15)),(.28,F(fl+.8)),(.3,D(-.55)),(.3,D(-.15))]))
    cuts.append(pocket(o,[(-1.0,F(fl)),(-.62,F(fl+.07)),(-.34,F(fl+.25)),(-.16,F(fl+.52)),(-.08,F(fl+1.0))]+LIP));return fl
# front one smaller, rear one wider; driver's front corner is the largest (scan and photo of the car)
TB1=[(-5.6,143.05,2.6),(4.2,143.05,4.4),(4.55,152.35,.9),(-5.95,152.35,.9)];TB2=[(-6.6,153.5,3.0),(5.85,153.5,4.6),(6.1,163.6,1.1),(-7.0,163.6,1.1)]   # (x,y,corner radius)
C1,C2=tray(TB1,-31.2),tray(TB2,-31.2)
def traylid(cor):
    """lid over a tray: follows the skin, stands proud like a cushion, a gap all round; held by its two hinge tongues at the rear"""
    lo=outline(cor,8);c=pocket(lo,[(-.1,F(-31)),(-.1,F(-17))]);ye=cor[2][1];xm=(cor[2][0]+cor[3][0])/2
    lid=((body(-.16,YF)-body(.24,YF-3,-60.))^c)-torus(lo,[(-.75,.23),(-.5,.142),(-.3,.082),(-.17,-.02),(-.12,-.14),(.3,-.14),(.3,.9),(-.75,.9)])
    return union([lid,union([boxm(x-.3,x+.3,ye-.8,ye+.6,-28,-17) for x in(xm-3.3,xm+3.3)])^(body(.2,YF)-body(.38,YF-3,-60.))])
# foot: its middle rests on the bracket on the tunnel, its ends on the tunnel
r_=at('tunnel.console');ZF=r_.z+.005
foot=boxm(-5.0,5.0,r_.y-.15,r_.y+.15,-41,C2-.1)
for x in(-4.85,0,4.85):foot=foot+boxm(x-.15,x+.15,r_.y-.75,r_.y+.75,-41,C2-.1)
adds.append(foot-boxm(-1.75,1.75,r_.y-2,r_.y+2,-45,ZF)-union([rod((x,r_.y-1,-38.3),(x,r_.y+1,-38.3),1.25,20) for x in(-3.2,3.2)]))
# storage bin: ledge for the lid, tub, floor
bl,br=at('console.screw_bin_l'),at('console.screw_bin_r');FL=B(0,0,BL['bin']['floor_z']).z;assert abs(FL-bl.z)<.01
ZR=BO_.z;LE=ZR-2.4;oy0,oy1=BF,BR;ox=BL['opening']['x'][1];WY=BO_.y+BL['rear_wall']['y'];TB=.3
box_=lambda x0,x1,y0,y1,z0,z1:boxm(x0,x1,BO_.y+y0,BO_.y+y1,BO_.z+z0,BO_.z+z1)          # box given in the numbers of the storage box file
ro=BL['opening']['corner_r'];RO=outline([(-ox,oy0,ro),(ox,oy0,ro),(ox,oy1,ro),(-ox,oy1,ro)],5);RI=outline([(-ox,oy0,ro),(ox,oy0,ro),(ox,WY,ro),(-ox,WY,ro)],5)
bx,by=BL['bin']['x'],BL['bin']['y'];TO=outline([(bx[0],BO_.y+by[0],.9),(bx[1],BO_.y+by[0],.9),(bx[1],BO_.y+by[1],.6),(bx[0],BO_.y+by[1],.6)],5)
# rear third: tower with the strap slot (passenger), low block (driver), room for the opener lever between them
def step(x0,x1,y0,y1,z1,k,fr=.35):
    """block with rounded upright edges and a rounded upper edge, k = inwards"""
    o=outline([(x0+k,BO_.y+y0+k,max(.08,fr-k)),(x1-k,BO_.y+y0+k,max(.08,fr-k)),(x1-k,BO_.y+y1,.05),(x0+k,BO_.y+y1,.05)],4);z=BO_.z+z1-k
    return pocket(o,[(0,F(FL-1.5)),(0,F(z-.16)),(-.05,F(z-.05)),(-.16,F(z))])
SS=B(*BL['strap_slot']['center']);sw_,sl_=BL['strap_slot']['size'];TW=(-7.95,-2.15,4.7,11.4,BL['strap_slot']['center'][2]);LB=(2.3,6.9,4.7,11.4,-8.6)
hx,hz_=BO_.x+BL['hinge_axis']['x'],BO_.z+BL['hinge_axis']['z'];HR=BL['hinge_clearance']['radius']+.02;hrod=lambda r,e=0,n=40:rod((hx,oy0-e,hz_),(hx,WY+e,hz_),r,n)       # room of the lid's edge when it turns
adds.append(pocket(TO,[(-.1,F(FL-TH)),(.15,F(FL+.1)),(.3,F(FL+.5)),(.3,F(LE-.1))]))
adds+=[boxm(-7.95,-6.0,BO_.y+4.4,WY+.3,FL-TH,LE-.05),boxm(6.0,6.9,BO_.y+4.4,WY+.3,FL-TH,BO_.z+LB[4]-.3)]                             # the tower stands out of the side of the bin
adds.append(boxm(-9.6,9.6,oy0-TB,WY+TB,LE-.3,LE)^OUT)                                  # ledge
adds.append(pocket(RO,[(.3,F(LE-.3)),(.3,F(ZR))])^OUT)                                 # wall round the opening
adds+=[(boxm(-9.6,9.6,oy0-.3,oy0+.9,LE-.3,-10)^OUT),(boxm(-9.6,9.6,WY-.9,WY+TB,LE-.3,-10)^OUT)]
for q in(-1,1):adds.append(boxm(min(q*7.95,q*9.6),max(q*7.95,q*9.6),oy0-.1,WY+.1,ZR-.35,ZR+.01)^OUT)      # rim the lid lies on
adds.append(hrod(HR+.3,.1)^boxm(-9.6,-7.95,oy0-.1,WY+.1,LE-.1,ZR)^OUT)              # cove below the passenger rim
adds.append(rod((KH_.x,KH_.y,KH_.z-.8),(KH_.x,KH_.y,KH_.z-.05),1.15,32))               # collar of the key hole
PST=[B(*q['at']) for q in BL['lock_screw_posts']]
for q in PST:
    adds.append(rod(q,(q.x,q.y,ztop(q.x,q.y)-.2),.45,20))
    for a in(20,110,200,290):v=V((math.cos(math.radians(a)),math.sin(math.radians(a)),0));zt_=min(ztop(q.x+v.x*.75,q.y+v.y*.75),ztop(q.x,q.y));adds.append(csg.hull(*[boxm(q.x+v.x*k-.05,q.x+v.x*k+.05,q.y+v.y*k-.05,q.y+v.y*k+.05,z0_,zt_-.22) for k,z0_ in((.3,q.z+.35),(.72,zt_-.4))]))
liddrop=[boxm(-12,12,oy0,oy1,ZR,-10),pocket(RO,[(0,F(ZR-.6)),(0,F(ZR-.1)),(.1,F(ZR+.01)),(.1,F(ZR+.3))]),pocket(RI,[(0,F(LE)),(0,F(ZR-.5))]),
    pocket(TO,[(-.55,F(FL)),(-.25,F(FL+.12)),(-.08,F(FL+.4)),(-.04,F(FL+2)),(0,F(LE-.12)),(.1,F(LE+.01)),(.1,F(LE+.2))])]
slotc=lambda p:csg.hull(rod((p.x,p.y-.22,p.z-1),(p.x,p.y-.22,p.z+.1),.29,18),rod((p.x,p.y+.22,p.z-1),(p.x,p.y+.22,p.z+.1),.29,18))
ph=B(*BL['pin_hole']['center']);pw,pz_=BL['pin_hole']['size']
cuts+=liddrop+[slotc(p) for p in(bl,br)]
cuts+=[boxm(ph.x-pw/2,ph.x+pw/2,WY-.2,WY+.6,ph.z-pz_/2,ph.z+pz_/2),rod((hx,oy0-.6,hz_),(hx,oy0+.2,hz_),.325,24),rod((hx,WY-.2,hz_),(hx,WY+.6,hz_),.325,24),rod((hx,WY+.27,hz_),(hx,WY+1.2,hz_),.56,24)]
cuts.append(rod((KH_.x,KH_.y,KH_.z-1.5),(KH_.x,KH_.y,KH_.z-TH),.95,32))                 # bore of the collar
cuts+=[rod((KH_.x,KH_.y,KH_.z-1.5),(KH_.x,KH_.y,KH_.z+.5),BL['key_hole']['d']/2,32),rod((KH_.x,KH_.y,KH_.z-.12),(KH_.x,KH_.y,KH_.z+.5),1.0,40)]
cuts+=[rod(q-V((0,0,.2)),q+V((0,0,1.15)),.125,12) for q in PST]
# steps in the bin, hollow from below; slot tabs in both rims, the passenger one with its cover
TWS=lambda k:step(*TW,k);strap=boxm(SS.x-sw_/2,SS.x+sw_/2,SS.y-sl_/2,SS.y+sl_/2,SS.z-.8,SS.z+.3)
steps=union([TWS(0),step(*LB,0)])^boxm(-20,20,100,WY+.05,FL-.05,0);hollow=union([(TWS(.3)^boxm(-20,20,0,WY-.0,-60,0))-hrod(HR+.3,1),step(*LB,.3)^boxm(-20,20,0,WY,-60,0),strap])
# way of the strap: an arc round the hinge axis from the slot, down through the tower and out behind the side of the bin; below the roof of the tower, inside the skin
arcw=[(3.25,BO_.y+9.15),(4.75,BO_.y+10.65)];sect=[(hx,hz_)]+[(hx+9*math.cos(a),hz_+9*math.sin(a)) for a in np.linspace(0,-2.05,12)]
way=(rod((hx,arcw[0][1],hz_),(hx,arcw[1][1],hz_),arcw[1][0],64)-rod((hx,100,hz_),(hx,220,hz_),arcw[0][0],64))^csg.prism(sect,30,(0,200,0),(0,-1,0),(1,0,0))
way=way^boxm(-20,20,100,220,-60,SS.z-.24)^INN
swing=union([hrod(HR,.0,40),boxm(-13,hx,oy0,oy1,BO_.z-.9,-10),csg.prism([(-9.4,BO_.z-.88),(-9.4,BO_.z-1.25),(-8.84,BO_.z-.88)],oy1-oy0,(0,oy1,0),(0,-1,0),(1,0,0))])
def latchtab(q):
    c=BO_+V((q*BL['latch_slot']['center'][0],BL['latch_slot']['center'][1],BL['latch_slot']['center'][2]));a,b=BL['latch_slot']['size']
    t=boxm(min(q*7.12,q*8.1),max(q*7.12,q*8.1),c.y-1.15,c.y+1.15,c.z-.14,c.z+.14)
    return t-boxm(c.x-a/2,c.x+a/2,c.y-b/2,c.y+b/2,c.z-1.0,c.z+1),csg.paint(union([boxm(c.x-a/2-.0,c.x+a/2+.0,c.y-b/2,c.y+b/2,c.z-.1,c.z+.05),boxm(c.x-a/2+.06,c.x+a/2-.06,c.y-b/2-.1,c.y+b/2+.1,c.z-.24,c.z-.14)]),'panelblk')
tab=latchtab(1)[0]              # the slot with the cover on the passenger side would stand in the way of the hinge
# front edge: cut on the plane of the center panel, legs run on beside it
fl=at('console.front_lip');w0=(fl-PO).dot(PN);v0=(fl-PO).dot(PD)
def panelbox(u0,u1,va,vb,wa,wb):
    """box in panel coordinates"""
    A=np.c_[(-1,0,0),tuple(PD),tuple(PN)];g=M.cube((u1-u0,vb-va,wb-wa)).translate((u0,va,wa));return g.transform(np.c_[A,np.array(PO)])
xs=[9.7+1.5*i/8 for i in range(9)];ye=lambda x:PO.y+(w0-(-26.3-PO.z)*PN.z)/PN.y-1.3*S((x-9.7)/1.5)
pl=[(9.7,112.0),(9.7,ye(9.7))]+[(x,ye(x)) for x in xs[1:]]+[(11.2,112.0)]
side=csg.cs(pl).extrude(5).translate((0,0,-30.1))
cuts+=[panelbox(-9.72,9.72,10,28,-6,w0),side,csg.cs([(-x,y) for x,y in pl]).extrude(5).translate((0,0,-30.1))]
cuts.append(panelbox(-9.72,9.72,v0-1.6,v0-1.08,w0-.1,w0+.17))
cuts.append(csg.hull(panelbox(-9.72,9.72,v0-1.4,v0-1.05,w0-.05,w0-.04),panelbox(-9.72,9.72,v0-1.4,v0-1.39,w0-.05,w0+.4)))   # broken front edge
lw,lh=J['console.front_lip']['size'];edge=(PP(0,0,0));vt=v0-1.22
lip=[csg.hull(panelbox(-9.72,9.72,vt+.17,vt+.6,w0,w0+.25),panelbox(-9.6,9.6,vt+.6,vt+.65,w0,w0+.2))]
for c in(-7.0,0,7.0):
    lip.append(csg.hull(panelbox(c-2.2,c+2.2,vt+.3,vt+1.3,w0,w0+.22),panelbox(c-2.0,c+2.0,vt+1.3,v0+lh/2,w0+.0,w0+.12)))
# side screws: round recess for the cover, pad behind it, hole, small nick to pry the cover out
CV=J['console.screw_cover_l']['size'];rc=IF['console_side_screw_passenger']['recess']['depth']
for i in('console.screw_side_l','console.screw_side_r'):
    p=at(i);d=axis(i);adds.append(rod(p-d*.35,p-d*.15,1.35,32));cuts+=[rod(p-d,p+d*.2,.29,18),rod(p-d*rc,p+d*.3,CV/2,28)]
ribs=[]
for y in(119.6,133.5,147.6,158.):
    for e in(0,1):
        s_=2*e-1;X1,X2=WT[e](y),WB[e](y);ribs.append(boxm(min(s_*(X1-1.0),s_*X2),max(s_*(X1-1.0),s_*X2),y-.1,y+.1,-36.2,zc(y)-1.2)^body(.1,YF))
# floor of the bin between the two steps: open where the release levers stand on the ramp of the car's floor, low rim in front, shelf behind
OY0,OY1=178.1,186.1;OX=(-2.1,2.25);ramp=union([boxm(-2.4,2.6,OY1,188.2,-30.75,-30.4),boxm(OX[0]-.3,OX[1]+.3,OY0-.3,OY0,FL-.05,FL+.45)]+[boxm(min(x,x+e),max(x,x+e),OY0-.3,182.4,FL-.05,FL+.45) for x,e in((OX[0],-.3),(OX[1],.3))])
levergap=boxm(*OX,OY0,OY1,FL-3,FL+4)+boxm(-1.5,2.0,187.6,188.6,FL,-30.9)+boxm(-1.2,4.2,188.6,195,FL,-32.2)                 # the last two: way of the release cables under the shelf and out at the rear
g=cut(union([shell]+[a for a in adds]+ribs),cuts)
g=union([g,union(lip)^body(.03,YF-2)])
g=cut(union([g,steps]),[hollow,way,swing]);g=union([g-levergap,tab,ramp,traylid(TB1),traylid(TB2)])
g=cut(g,[pocket(BO,[(0,D(-3)),(0,D(.1))]),ground(.05),rod((-7.87,187.5,-36),(-7.87,187.5,-32.55),.62,20)])          # nick for the weld nut of the vapor pump bolt in the floor
P_=g.decompose();print('   pieces',[round(q.volume(),4) for q in P_]);[print('   small piece',[round(v,2) for v in q.bounding_box()]) for q in P_ if q.volume()<5];g=max(P_,key=lambda s:s.volume());CON=g.simplify(.009)
o=make('dash_console',CON,'dashhard');lighter(o,.52,co=.9976);origin(o,fl)
# ------------------------------------------------ screws
def screw(p,d,L=1.5,low=0):
    p=np.array(p);d=np.array(d);q=lambda h:p+d*h
    head=csg.rev([(0,0),(.72,0),(.74,.06),(.68,.1),(.5,.12),(.47,.27),(.36,.38),(.18,.43),(0,.44)],p,d,14)
    if low:head=csg.rev([(0,0),(.68,0),(.7,.04),(.64,.08),(.5,.1),(.46,.15),(.34,.2),(.18,.22),(0,.22)],p,d,16)
    k=csg.basis(d);sl=[csg.place(M.hull(M.cube((.52,.1,.01),True).translate((0,0,.3 if low else .5))+M.cube((.2,.07,.01),True).translate((0,0,.07 if low else .16))),p,d,k[:,i]) for i in(0,1)]
    pr=[(0,.05),(.19,.05)];n=4
    for i in range(n):y=-.12-(L-.45)*i/n;s=(L-.45)/n;pr+=[(.19,y),(.25,y-.5*s)]
    pr+=[(.19,-L+.33),(.05,-L),(0,-L)]
    return csg.paint(union([cut(head,sl),csg.rev(pr[::-1],p,d,8)]),'zinc')
def screws(n,ids):
    o=make(n,union([screw(at(i),axis(i)) for i in ids]),'zinc');origin(o,sum((at(i) for i in ids),V((0,0,0)))/len(ids))

for e in 'lr':
    p,d=at('console.screw_side_'+e),axis('console.screw_side_'+e);o=make('dash_console_screw_side_'+e,screw(p-d*rc,d,1.5,1),'zinc');origin(o,p)
    p,d=at('console.screw_cover_'+e),axis('console.screw_cover_'+e);R_=CV/2-.025
    c=csg.rev([(R_-.13,-rc+.01),(R_-.02,-rc+.01),(R_,-rc+.04),(R_,-.03),(R_-.03,0),(R_-.12,.025),(.55,.08),(.25,.112),(0,.12),(0,.04),(.45,.015),(R_-.13,-.06)],p,d,28)
    dn=V((0,0,-1));c=c-rod(p+dn*(R_+.12)-d*.12,p+dn*(R_+.12)+d*.3,.24,16)                # nick for a small screwdriver
    o=make('dash_console_screw_cover_'+e,csg.paint(c,'panelblk'),'panelblk');origin(o,p)
screws('dash_console_screw_switch',['console.screw_switch']);screws('dash_console_screws_bin',['console.screw_bin_l','console.screw_bin_r'])
# ------------------------------------------------ fuel door and trunk release levers: bracket with one bolt on the ramp of the car's floor (manual 4553, 4560)
q0=at('opener.floor');on=axis('opener.floor');ou=V((0,on.z,-on.y)).normalized();O3=lambda x,u,n:q0+V((x,0,0))+ou*u+on*n
def obox(x0,x1,u0,u1,n0,n1):return csg.hull(*[boxm(-.001,.001,-.001,.001,-.001,.001).translate(tuple(O3(x,u,n))) for x in(x0,x1) for u in(u0,u1) for n in(n0,n1)])
ob=at('opener.bolt')-q0;bu=ob.dot(ou);PU,PNN=.6,1.15;pin=lambda x:O3(x,PU,PNN)
oplate=csg.hull(*[rod(O3(x,u,0),O3(x,u,.2),.25,16) for x,u in((-1.4,-.35),(1.4,-.35),(-1.4,1.6),(1.4,1.6))])
ofoot=csg.hull(rod(O3(0,bu,0),O3(0,bu,.2),.68,24),obox(-.68,.68,-.4,-.2,0,.2))
ear=lambda x:csg.hull(obox(x-.08,x+.08,-.3,1.5,.05,.2),rod(O3(x-.08,PU,PNN),O3(x+.08,PU,PNN),.38,20))
hold=csg.hull(obox(-1.35,1.35,1.66,1.82,0,.2),obox(-1.15,1.15,1.66,1.82,1.0,1.75))
obr=union([oplate,ofoot,ear(-1.52),ear(1.52),hold,rod(pin(-1.7),pin(1.7),.17,16),rod(pin(-1.72),pin(-1.6),.3,16),rod(pin(1.6),pin(1.72),.3,16)])
obr=cut(obr,[rod(O3(0,bu,-1),O3(0,bu,1),.33,18)]+[obox(x-.16,x+.16,1.5,2,1.1,2) for x in(-.7,.7)]+[rod(O3(x,1.5,1.12),O3(x,2,1.12),.22,16) for x in(-.7,.7)])
o=make('dash_opener_bracket',csg.paint(obr,'steelblk'),'steelblk');origin(o,q0)
ph_=pin(0);PY,PZ=179.45,-32.75                                                 # front edge and middle height of the grips
def opener(n,s):
    """hub on the pin, bent strip forward, grip to lift, short arm with a slot for the end of the cable"""
    x0,x1=sorted((s*.06,s*1.36));xa,xp=s*.75,s*.96;w=.36;st=lambda x,y,z:boxm(x-w,x+w,y-.02,y+.02,z-.12,z+.12)
    a=[(xa,ph_.y-.1,ph_.z+.18),(xa,ph_.y-1.0,ph_.z+.55),(xp,181.6,PZ-.1),(xp,180.2,PZ)]
    strip=union([csg.hull(st(*p),st(*q)) for p,q in zip(a,a[1:])]+[rod(pin(x0),pin(x1),.4,24),csg.hull(rod(O3(s*.6,PU,PNN),O3(s*.8,PU,PNN),.35,16),rod(O3(s*.6,1.28,PNN+.05),O3(s*.8,1.28,PNN+.05),.24,16))])
    strip=cut(strip,[rod(pin(-3),pin(3),.19,20),rod(O3(s*.7-.4,1.28,PNN+.05),O3(s*.7+.4,1.28,PNN+.05),.1,12)])
    R=.16
    P=[(xp+dx*(.86-R),y,z) for dx in(-1,1) for y,z in((PY+R,PZ-.12),(PY+R,PZ+.08),(PY+2.0,PZ-.1),(PY+2.0,PZ+.16))]
    grip=M.batch_hull([csg.ball(p,R,16) for p in P])
    o=make(n,union([csg.paint(strip-grip,'steelblk'),csg.paint(grip,'panelblk')]),'steelblk');origin(o,ph_)
opener('dash_fuel_lever',1);opener('dash_trunk_lever',-1)
b_1=O3(0,bu,.2);o=make('dash_opener_bolt',union([csg.bolt(b_1+on*.028,on,.5),csg.thread(b_1-on*1.3,b_1+on*.05,.29,.1,'zinc',12)]),'zinc');origin(o,b_1)
# ------------------------------------------------ lever
GS=json.load(open(ROOT+'/spec/gearbox_shifter.json'));gd=V(GS['dir']).normalized()
sl,sk=at('shift.lever'),at('shift.knob');kd=axis('shift.knob');sb=sk-kd*8;ld=(sb-sl).normalized();LL=(sb-sl).length      # bent under the boot: from the turret of the gearbox up to sb, then in line with the knob
# foot after the manual, p. 2484: plate with three lobes on the rim of the shifter opening, collar in the opening, dust boot on the plate, three bolts through both into the gearbox
gx=V((1,0,0));gx=(gx-gd*gx.dot(gd)).normalized();gy=gd.cross(gx);BP=[sl+(gx*math.cos(math.radians(a))+gy*math.sin(math.radians(a)))*GS['bolt_r'] for a in GS['bolts']]
PL,DB=.3,.2                                                                     # thickness of the plate and of the flange of the dust boot
def lobes(z0,z1,r0,r1):return union([csg.hull(csg.rod(sl+gd*z0,sl+gd*z1,r0,40),csg.rod(p+gd*z0,p+gd*z1,r1,20)) for p in BP])
bh=[csg.rod(p-gd*1,p+gd*1,.33,16) for p in BP]
lev=[csg.rev([(0,-.6),(1.1,-.6),(1.1,0),(1.35,.05),(1.35,.55),(1.1,.75),(.85,1.4),(.72,2.2),(.66,4),(.65,6.8),(.65,LL),(0,LL)],sl,ld,24),csg.rev([(0,0),(.65,0),(.64,2.6),(.62,5.2),(.6,7.75),(.52,7.98),(.4,8),(0,8)],sb,kd,16),csg.ball(sb,.65,16),
     cut(lobes(0,PL,2.9,.7),bh),csg.rev([(0,-1.2),(GS['size']/2-.12,-1.2),(GS['size']/2-.04,-1.12),(GS['size']/2-.04,.05),(0,.05)],sl,gd,48),
     csg.rev([(0,-3.0),(.35,-2.96),(.6,-2.75),(.7,-2.4),(.6,-2.05),(.45,-1.85),(.45,-1.1),(0,-1.1)],sl,ld,20)]
lev=[union(lev)]
thr=csg.thread(sk-kd*.1,sk+kd*2.6,.47,.36,'steel',8)
# the plate stays on the gearbox, the lever swings in it on a ball: two parts
ring=csg.rod(sl-gd*1.25,sl+gd*PL,5,48)-csg.ball(sl,1.49,40)
o=make('dash_shift_lever',union([csg.paint((lev[0]-ring)+csg.ball(sl,1.46,40),'steelblk'),thr]),'steelblk');origin(o,sl)
o=make('dash_shift_lever_plate',csg.paint(lev[0]^ring,'steelblk'),'steelblk');origin(o,sl)
db=csg.rev([(2.15,PL),(2.38,PL),(2.38,PL+.65),(2.4,1.0),(2.45,1.15),(2.35,1.35),(1.75,1.6),(1.85,1.85),(1.75,2.0),(1.15,2.25),(1.0,2.55),(1.0,3.15),(.72,3.15),(.70,2.5),(.9,2.1),(1.5,1.8),(1.45,1.5),(2.1,1.2),(2.1,1.0),(2.12,.8)],sl,ld,40)
db=union([cut(lobes(PL,PL+DB,2.9,.7),bh+[csg.rod(sl,sl+gd*1,2.05,40)]),db])-csg.rod(sl-gd*1,sl+gd*PL,5,24)-lev[0]
o=make('dash_shift_dust_boot',csg.paint(db.simplify(.004),'rubber'),'rubber');origin(o,sl+gd*PL)
o=make('dash_shift_lever_bolts',union([union([csg.bolt(p+gd*(PL+DB+.028),gd,.55),csg.thread(p-gd*1.2,p+gd*(PL+DB+.05),.29,.1,'zinc',12)]) for p in BP]),'zinc');origin(o,sl+gd*(PL+DB))
# ------------------------------------------------ knob
KH=8.0;kx=V((-1,0,0));kx=(kx-kd*kx.dot(kd)).normalized();ky=kd.cross(kx)   # kx = right as seen from the driver, ky = forward
if ky.y>0:ky=-ky
kp=[(0,1.08),(.06,1.12),(.5,1.14),(1.5,1.2),(2.6,1.3),(3.7,1.41),(4.7,1.49),(5.6,1.525),(6.2,1.5),(6.8,1.4),(7.25,1.24),(7.6,1.02),(7.82,.77),(7.95,.5),(8.0,.0)]
KR=1.;pk=PchipInterpolator([a for a,b in kp],[b for a,b in kp]);sc=KH/8.0    # both photos: 2.6 and 3.4 cm at the widest, taken as 3.05
SE=(math.pi+.3,-.3)                                                 # a red seam on each side
def krad(h,a):
    r=float(pk(min(8,max(0,h/sc))));k=min(1,max(0,h/.3))
    for s in SE:
        d=abs((a-s+math.pi)%(2*math.pi)-math.pi)*max(r,.3)
        r-=.04*math.exp(-(d/.045)**2)*k*S((8-h/sc)/.35)
    return r
def kpt(h,a,o=0):r=krad(h,a)+o;return sk+kd*h+kx*(r*math.cos(a))+ky*(r*.96*math.sin(a))
ang=sorted({round((s+x)%(2*math.pi),5) for s in SE for x in(-.1,-.05,-.022,0,.022,.05,.1)}|{round((SE[0]+.24+(2*math.pi-.48)*i/26)%(2*math.pi),5) for i in range(27) if abs((SE[0]+.24+(2*math.pi-.48)*i/26-SE[1]+math.pi)%(2*math.pi)-math.pi)>.16})
hs=[0,.06*sc,.3,.8,1.5,2.2,2.9,3.6,4.2,4.8,5.3,5.8,6.2,6.6,6.9,7.15,7.36,7.54,7.68,7.8,7.88,7.94,7.98];hs=[h*(sc if h<8 else 1) for h in hs]
K=csg.loft([[tuple(kpt(h,a)) for a in ang] for h in hs]+[[tuple(sk+kd*(8.0*sc)+(kx*math.cos(a)+ky*math.sin(a))*.12) for a in ang]])
K=K-csg.rod(sk-kd,sk+kd*3.0,.485,18)-csg.rod(sk-kd*.1,sk+kd*.35,.62,18,.5)
K=csg.paint(K,'leather')
nut_=csg.paint(csg.rod(sk+kd*.3,sk+kd*3.0,.75,18)-csg.rod(sk,sk+kd*4,.475,18),'brass')
kob=make('kb',union([K-csg.rod(sk+kd*.3,sk+kd*3.0,.75,18),nut_]),'leather',40);kparts=[kob]
def stitch(a,b,r=.021,m='stitch'):
    """one stitch: a thread that dives into the leather at both ends"""
    a,b,out=V(a[0]),V(b[0]),(V(a[1])+V(b[1])).normalized();mid=(a+b)/2+out*.03
    return tube('s',[a-out*.03,a.lerp(mid,.6)+out*.012,b.lerp(mid,.6)+out*.012,b-out*.03],r,m,5,raw=True,cap=False)
def kn(h,a):return (kx*math.cos(a)+ky*math.sin(a))
for s,sg in[(s,-1 if s>1 else 1) for s in SE]:
    for i in range(28):
        h=.52+i*.235
        if h>6.5:break
        r=krad(h,s+.2);w=.115/r
        kparts.append(stitch((kpt(h*sc,s-w*sg,.012),kn(h,s-w)),(kpt((h+.13)*sc,s+w*sg,.012),kn(h,s+w))))
# 6-speed pattern, laid on the top as seen by the driver
vd=kd.copy();vx=kx;vy=vd.cross(vx).normalized()
if vy.z<0:vy=-vy
cen=sk+kd*KH+ky*.22
from mathutils.bvhtree import BVHTree
bv=BVHTree.FromObject(kob,bpy.context.evaluated_depsgraph_get())
def lay(o):
    for v in o.data.vertices:
        a,b,c=v.co;a*=.82;b*=.82;p=cen+vx*a+vy*b;h=bv.ray_cast(p+vd*3,-vd);v.co=(h[0] if h[0] else p)+(h[1] if h[0] else vd)*(.004+c)
    return o
def flatbox(x0,x1,y0,y1,n=4):
    L=max(x1-x0,y1-y0);hor=x1-x0>y1-y0;vs=[];fs=[]
    for i in range(n+1):
        f=i/n;q=[(x0+(x1-x0)*f,y0),(x0+(x1-x0)*f,y1)] if hor else [(x1,y0+(y1-y0)*f),(x0,y0+(y1-y0)*f)]
        for z in(0,.02):vs+=[V((a,b,z)) for a,b in q]
    for i in range(n):b=4*i;fs+=[(b+2,b+6,b+7,b+3),(b,b+4,b+6,b+2),(b+3,b+7,b+5,b+1)]
    fs+=[(0,2,3,1),(4*n,4*n+1,4*n+3,4*n+2)];o=obj('l',vs,fs,'printw');return o
I3=Matrix.Identity(3);cx=[-.84,-.28,.28,.84];lt=.016
for x in cx[:3]:kparts.append(lay(flatbox(x-lt,x+lt,-.26,.26)))
kparts.append(lay(flatbox(cx[3]-lt,cx[3]+lt,-.26,0,3)));kparts.append(lay(flatbox(cx[0],cx[3]+lt,-lt,lt,8)))
from dashlib import text as dtext
for s,x,y in(('1',cx[0],.46),('3',cx[1],.46),('5',cx[2],.46),('2',cx[0],-.46),('4',cx[1],-.46),('6',cx[2],-.46),('R',cx[3],-.46)):
    t=dtext('t',s,(x,y,.01),.36,'printw',I3,.02);d=t.modifiers.new('d','DECIMATE');d.decimate_type='DISSOLVE';d.angle_limit=.12;app(t);kparts.append(lay(t))
o=join('dash_shift_knob',kparts);origin(o,sk)
# ------------------------------------------------ boot
bc=sk-kd*.25;NA=62;P,N=BO;Pc=[];nose=[]
per=np.vstack([P,P[:1]]);Ls=np.r_[0,np.cumsum(np.linalg.norm(np.diff(per,axis=0),axis=1))]
def base(u,off):
    """point of the outline seen from the lever at angle u"""
    c=np.array((b_.x,b_.y));q=P+N*off-c;an=np.unwrap(np.arctan2(q[:,1],q[:,0]));t=an[0]+((u-an[0])%(2*math.pi));an2=np.r_[an,an[0]+2*math.pi];r=np.hypot(q[:,0],q[:,1]);r=np.r_[r,r[0]];R=np.interp(t,an2,r);return c[0]+R*math.cos(u),c[1]+R*math.sin(u)
corners=[math.atan2(y-b_.y,x-b_.x) for x,y in((-sx/2+.6,b_.y-sy/2+.6),(sx/2-.6,b_.y-sy/2+.6),(sx/2-1.4,b_.y+sy/2-.6),(-sx/2+1.4,b_.y+sy/2-.6))]+[math.pi/2]
def adif(a,b):return (a-b+math.pi)%(2*math.pi)-math.pi
hl=V((kd.x,kd.y,0));tn=hl.length/kd.z;hl.normalize()                  # way and slope of the lean
tilt=lambda u:V((math.cos(u),math.sin(u),-tn*(math.cos(u)*hl.x+math.sin(u)*hl.y)))      # ring square to the lever
HC,HT,SC=-2.0,.36,.8                                                  # the collar reaches from HC to HT along the lever (0 = lower end of the knob); s value where it starts
def path(u,s):
    """leather without folds: up from the rim, slack over the opening, then along the lever into the collar"""
    x0,y0=base(u,-.1);A=V((x0,y0,ztop(x0,y0)+.02));C=sk+kd*HC+tilt(u)*1.27;D=C-A;pl=math.hypot(D.x,D.y)
    rid=max(math.exp(-(adif(u,c)/.3)**2) for c in corners[:4]);k=min(1,s/SC)
    T0=V((D.x*.25,D.y*.25,min(3.2+.32*pl,6.2)*(1+.35*rid)));T1=kd*(3.4+.12*pl)+V((D.x,D.y,0))*.55
    a=2*k**3-3*k**2+1;b=k**3-2*k**2+k;c=k**3-k**2
    return A*a+T0*b+C*(1-a)+T1*c,rid,A
def bpt(u,s,t=0):
    """leather at angle u, s 0 (rim) .. 1 (top of the collar); t = inwards"""
    ns=lambda f,q:noise.noise(V((math.cos(u)*f,math.sin(u)*f,q)))
    e=V((math.cos(u),math.sin(u),0));near=min(abs(adif(u,c)) for c in corners)
    if s>=SC:
        f=(s-SC)/(1-SC);h=HC+(HT-HC)*f;w=1.27+.17*math.sin(math.pi*min(1,f*1.1))**.7+.05*S(f/.1)-.02*f+.05*ns(3,.7)*(1-f)+.05*math.exp(-(near/.12)**2)
        return sk+kd*h+tilt(u)*(w-t)
    p,rid,A=path(u,s);q=path(u,s+.01)[0]-path(u,max(0,s-.01))[0];n=e*q.z-V((0,0,1))*(q.x*e.x+q.y*e.y);n.normalize()
    gap=(p-(sk+kd*(p-sk).dot(kd))).length                               # distance from the lever: folds are large where there is much leather
    fade=math.sin(math.pi*min(1,s/.82))**.8;big=min(1,gap/4.5);ph=ns(1.3,3.1)*2.4
    d=fade*big*(.40*math.sin(s*10+ph+2.0*math.sin(u*2+.6))*(.55+.45*math.sin(u*3+1.1))+.85*ns(1.7,s*2.4)+.2*ns(4.2,s*5+2)-.45*(1-rid)*math.sin(math.pi*min(1,s/.6))*(s<.6))
    d+=math.exp(-((s-.68)/.15)**2)*(.13*math.sin(u*11+2.2*ns(1.5,.4))+.06*math.sin(u*19+1))*S((SC-s)/.05)
    d+=.15*math.exp(-(near*max(1.4,gap)/.3)**2)*min(1,s/.05)
    d=max(-.8*min(1,gap/3),d)*min(1,s/.06);p=p+n*(d-t)
    r=math.hypot(p.x-b_.x,p.y-b_.y);bx,by=base(u,-.1);R=math.hypot(bx-b_.x,by-b_.y)+1.15*max(0,p.z-A.z-.45)     # above the rim it may lean out over it, as the lever does
    if r>R:p.x=b_.x+(p.x-b_.x)*R/r;p.y=b_.y+(p.y-b_.y)*R/r           # never through the rim
    if t:                                                             # the lining stays clear of the lever
        c_=sk+kd*(p-sk).dot(kd);e_=p-c_
        if e_.length<.92:p=c_+(e_.normalized() if e_.length>.01 else e)*.92
    return p
us=[];                                                             # rings denser at the four seams
for i in range(NA):us.append(-math.pi+2*math.pi*i/NA)
for c in corners:
    k=min(range(NA),key=lambda i:abs(adif(us[i],c)));us[k]=c
ss_=[0,.015,.04,.075,.115,.155,.195]+[.235+.545*i/16 for i in range(17)]+[.8,.815,.84,.88,.93,.97,1.0]
def sheet(us,ss_,t,close,m='leather'):
    vs=[bpt(u,s,t+(.35*math.sin(math.pi*s) if t and s<.7 else 0)) for s in ss_ for u in us];n=len(us);uv=[(j/n*9,i/len(ss_)*7) for i in range(len(ss_)) for j in range(n)];fs=[]
    for i in range(len(ss_)-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;fs.append((a,b,b+n,a+n))
    return vs,fs,n
v1,f1,n=sheet(us,ss_,0,0);r0=len(v1)-n
cc=sk+kd*HT
for rr,dh in((1.145,.0),(1.142,-.5),(1.0,-.75),(.75,-.85),(.72,-1.05)):   # hem turned in, closes round the lever under the knob
    b=len(v1);v1+=[cc+kd*(dh+.03)+tilt(u)*rr for u in us];f1+=[(r0+j,r0+(j+1)%n,b+(j+1)%n,b+j) for j in range(n)];r0=b
A=obj('b1',v1,f1,'leather');A.data.polygons.foreach_set('use_smooth',[True]*len(f1))
us2=us[::4];v2,f2,n2=sheet(us2,[0,.04,.115,.2,.3,.4,.5,.6,.7,.79],.3,0);r0=len(v2)-n2;b=len(v2)
v2+=[cc-kd*1.15+tilt(u)*.74 for u in us2];f2+=[(r0+j,r0+(j+1)%n2,b+(j+1)%n2,b+j) for j in range(n2)]
B=obj('b2',v2,[f[::-1] for f in f2],'leather')
fr=make('b3',torus(BO,[(-.06,-.7),(-.06,.05),(-.1,.09),(-.24,.09),(-.3,.0),(-.34,-.7)]),'panelblk')
bp=[A,B,fr]
def bnorm(u,s):
    a=bpt(u+.03,s)-bpt(u-.03,s);b=bpt(u,min(1,s+.01))-bpt(u,s-.01);return a.cross(b).normalized()
for c in corners:                                                  # double row of stitches along each seam
    for sd in(-1,1):
        s=.05
        while s<.955:
            x,y,_=bpt(c,s);q=max(1.5,math.hypot(x-sk.x,y-sk.y));w=.24/q*sd;s2=s+.022
            a,b=bpt(c+w,s),bpt(c+w,s2);nn=bnorm(c+w,s);h=A.closest_point_on_mesh(a)
            if (b-a).length>.05:
                a=A.closest_point_on_mesh(a);b=A.closest_point_on_mesh(b);e=(b[1]-a[1]);R=Matrix((nn.cross(e).normalized(),e.normalized(),e.normalized().cross(nn.cross(e).normalized())*-1)).transposed()
                L=min(e.length,.26);mid=(a[1]+b[1])/2+nn*.012;xx=nn.cross(e).normalized();ee=e.normalized()
                vs=[mid+ee*(i*L/2)+xx*(j*.03)+nn*(k) for i,j,k in((-1,-1,0),(-1,1,0),(1,1,0),(1,-1,0),(-.6,0,.032),(.6,0,.032))]
                bp.append(obj('s',vs,[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],'stitchgrey'))
            s+=.048
o=join('dash_shift_boot',bp);origin(o,b_)
# ------------------------------------------------ bracket on the car's tunnel: one pressed steel part with the threads of the three console screws
TP=.2;p1,p2,p3=at('console.screw_switch'),at('console.screw_bin_l'),at('console.screw_bin_r')
def plan(cor,n=5):P,_=outline(cor,n);return csg.cs([tuple(q) for q in P]).extrude(6).translate((0,0,-40))
lay_=lambda a,b:alongy(csg.cs([(x,z+b) for x,z in tl_ if abs(x)<9]+[(x,z+a) for x,z in tl_[::-1] if abs(x)<9]),130,185)      # sheet that lies on the tunnel, from a to b above it
foot_=union([plan([(-2.95,134.2,.8),(2.95,134.2,.8),(2.95,140.6,.8),(-2.95,140.6,.8)]),plan([(-1.55,139,.3),(1.55,139,.3),(1.55,172,.3),(-1.55,172,.3)]),plan([(-6.3,170.2,.9),(6.3,170.2,.9),(6.3,175.8,.9),(-6.3,175.8,.9)])])
for sx_ in(-1,1):                                                       # round inner corners where the strap meets its ends
    for yc,sy_ in((140.6,1),(170.2,-1)):foot_=foot_+(boxm(min(sx_*1.5,sx_*2.05),max(sx_*1.5,sx_*2.05),min(yc-sy_*.1,yc+sy_*.55),max(yc-sy_*.1,yc+sy_*.55),-40,-34)-rod((sx_*2.05,yc+sy_*.55,-41),(sx_*2.05,yc+sy_*.55,-33),.55,24))
sheet_=foot_^lay_(.017,TP)
def bead(y0,y1):return csg.hull(*[csg.ball((0,y,-38.1+TP-.22),.42,16) for y in(y0,y1)])^boxm(-1,1,130,185,-38.05,-30)
def hat(x,y,hy,h,zt_,sp):
    """bridge: roof with round shoulders, two legs that spread by sp down to the sheet"""
    C=csg.cs([(x-h-sp,-38.0),(x+h+sp,-38.0),(x+h,zt_),(x-h,zt_)]);J_=csg.m.JoinType.Round;C=C.offset(-.32,J_,2,24).offset(.32,J_,2,24);I=C.offset(-TP,J_,2,24)
    I=I+I.translate((0,-.5));flat=csg.cs([(x-h-sp,-38.0),(x+h+sp,-38.0),(x+h+sp,-37.3),(x-h-sp,-37.3)]);side=csg.cs([(x-h-sp,-38.0),(x+h+sp,-38.0),(x+h,zt_),(x-h,zt_)]);C=C+(side^flat)
    return alongy(C-I,y-hy,y+hy)
Z1=p1.z-.25;Z2=p2.z-TH
hats=[hat(0,p1.y,1.05,1.45,Z1,.35)]+[hat(p.x,p.y,1.15,1.0,Z2,.12) for p in(p2,p3)]
nutc=[rod((p.x,p.y,z-TP-k),(p.x,p.y,z-.05),.42,20) for p,z,k in((p1,Z1,.75),(p2,Z2,.45),(p3,Z2,.45))]
weld=[rod((x,y,tunz(x)+TP-.1),(x,y,tunz(x)+TP+.035),.24,12) for x,y in((-2.3,135.3),(2.3,135.3),(-2.3,139.5),(2.3,139.5),(-5.6,171.2),(5.6,171.2),(-5.6,174.8),(5.6,174.8),(0,150),(0,163))]
holes=[rod(p-V((0,0,1.35 if p is p1 else 3)),p+V((0,0,.5)),.2,14) for p in(p1,p2,p3)]+[rod((p.x,p.y,-39),(p.x,p.y,-37.7),.42,18) for p in(p1,p2,p3)]
TUN=cut(union([sheet_,bead(141.7,146.4),bead(149.2,151.0),bead(154.8,158.4),bead(161.3,168.5)]+hats+nutc+weld),holes);TUN=csg.paint(TUN.simplify(.004),'steelblk')
print('   bracket pieces',len(TUN.decompose()));o=make('dash_tunnel',TUN,'steelblk');lighter(o,1);origin(o,at('tunnel.body'))
# ------------------------------------------------ checks: solids that must not meet, and the way off
LV=union([lev[0],thr,db]);ov=lambda a,b:(a^b).volume()
print('CHECK overlap console/bracket %.4f console/lever %.4f bracket/lever %.4f console/ground %.4f bracket/ground %.4f'%(ov(CON,TUN),ov(CON,LV),ov(TUN,LV),ov(CON,ground(0)),ov(TUN,ground(0))))
print('CHECK surface: boot joint %.3f, switch joint %.3f, key hole %.3f, rear end %.2f, crown %.3f, at x 8.7 %.3f'%(ztop(0,b_.y)-b_.z,ztop(0,sw.y)-sw.z,ztop(KH_.x,KH_.y)-KH_.z,CON.bounding_box()[4],ztop(0,170)-ZR,ztop(8.7,170)-ZR))
print('CHECK height',[(y,round(ztop(0,y),1)) for y in(118,127,139,150,170,184)],'knob middle',tuple(round(v,2) for v in sk+kd*4))
end('console')
for o in bpy.data.objects:
    if o.name.startswith('dash_'):o.data.calc_loop_triangles();print('   tris',o.name,len(o.data.loop_triangles))
print('TRIS',sum(len(o.data.loop_triangles) for o in bpy.data.objects if o.name.startswith('dash_')))
