"""Builds the 3D model of the 2006 MX-5 NC with its hardtop. Run from the repo's folder:

    pip install bpy numpy matplotlib scipy
    python3 car-src/mazda-mx5-nc-2006/build.py OUT_FOLDER

It writes base, body, bay, cabin, under, service, wires, tools, inside, drive and extra as .glb, and pictures. This file makes the outside, bay.py the engine bay, cabin.py the inside, under.py what sits below, service.py the small parts and the jack, more.py the bolts and parts for the second set of jobs, wires.py the wiring, lib.py has the shapes they share.
skin.json is the smooth, symmetric outer shape: rows of points in 0.1 mm, each row as its difference from the one before, and the height of the line where the roof meets the body.
form.py and shape.py made it: wide soft bumps fitted to the owner's scans, the points from fitform.py, and the flares, the tail, the hood's bulge and the wheel arches traced on photos whose camera was worked out. skin.py, detail.py and panels.py made the first guess that they start from.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from matplotlib.path import Path
from skin import pos
import bay, cabin, under, service, more, wires, engine, drive, extra
OUT=sys.argv[1]; NOW[0]='body'
paint=M('silver_paint',(.235,.233,.228),.55,.36); PB=paint.node_tree.nodes['Principled BSDF']; PB.inputs['Coat Weight'].default_value=1.; PB.inputs['Coat Roughness'].default_value=.04; trim=cabin.quiet('black_trim',(.007,.007,.008),.45,.25); frit=cabin.quiet('frit',(.004,.004,.0045),.12,.12); glass=clear('glass',(.006,.009,.009),.58,.02); rearglass=clear('rear_glass',(.003,.004,.004),.8,.02); lens=clear('lens',(.02,.022,.025),.05,.02); redlens=clear('red_lens',(.55,.01,.012),.5,.06); lamp=M('lamp',(.72,.74,.76),.6,.18); amber=M('amber',(.72,.17,.008),.15,.16); red=M('red_lamp',(.3,.006,.008),.1,.2); tire=M('tire',(.02,.02,.021),0,.88)

# ---- the skin
S_=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'skin.json'))); X=np.cumsum(np.array(S_['skin']),0).reshape(len(S_['skin']),-1,3)/1000; BELT=np.array(S_['belt']); nu,nt=X.shape[:2]
Y=np.concatenate([X,X[:,-2::-1]*[-1,1,1]],1)[:,:-1]; k=Y.shape[1]
V=Y.reshape(-1,3); a=np.arange(nu*k).reshape(nu,k); b=np.roll(a,-1,1)
F=np.concatenate([np.stack([a[:-1],b[:-1],b[1:]],-1).reshape(-1,3),np.stack([a[:-1],b[1:],a[1:]],-1).reshape(-1,3)])
V=V.copy(); 
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
for i in range(3): np.add.at(N,F[:,i],fn)
N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
if (N*(V-[0,5,-12])).sum()<0: N=-N; F=F[:,::-1]
keep=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)>1e-7
G=(V,N,F[keep])

def cut(g,f):
    """Splits a surface where the field f, given per point, is 0: (the part below 0, the part above)."""
    V,N,F=g; f=np.where(abs(f)<1e-6,1e-6,f); s=f[F]>0; c=s.sum(1); out=[]
    for want in (0,1):
        full=F[c==(3 if want else 0)]; T=[full]; nv,nn,base=[],[],len(V)
        for cnt in (1,2):
            q=F[c==cnt]; sg=s[c==cnt]
            if not len(q): continue
            odd=(sg if cnt==1 else ~sg).argmax(1); r=np.arange(len(q)); A,B,C=q[r,odd],q[r,(odd+1)%3],q[r,(odd+2)%3]
            def mid(P,Q):
                t=(f[P]/(f[P]-f[Q]))[:,None]; n=N[P]*(1-t)+N[Q]*t; nv.append(V[P]*(1-t)+V[Q]*t); nn.append(n/np.linalg.norm(n,axis=1,keepdims=True))
                return base+sum(map(len,nv[:-1]))+np.arange(len(P))
            AB,AC=mid(A,B),mid(A,C)
            if (cnt==1)==bool(want): T.append(np.c_[A,AB,AC])
            else: T+= [np.c_[AB,B,C],np.c_[AB,C,AC]]
        T=np.concatenate(T); VV,NN=(np.concatenate([V]+nv),np.concatenate([N]+nn)) if nv else (V,N)
        u,i=np.unique(T,return_inverse=True); VV,NN,T=VV[u],NN[u],i.reshape(-1,3)
        # points made twice, once for each triangle on the cut, become one
        _,fi,inv=np.unique(np.round(VV,5),axis=0,return_index=True,return_inverse=True); T=inv.reshape(-1)[T]; VV,NN=VV[fi],NN[fi]
        T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; out.append((VV,NN,T))
    return out
def curve(p,n=10,closed=True):
    p=np.array(p,float); q=np.r_[p[-1:],p,p[:2]] if closed else np.r_[2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]]
    t=np.linspace(0,1,n,endpoint=False)[:,None]; o=[]
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(o+([] if closed else [p[-1:]]))
def field(P2,poly):
    """Distance to a closed outline, below 0 inside."""
    a=np.asarray(poly,float); b=np.roll(a,-1,0); d=np.full(len(P2),1e9)
    for p,q in zip(a,b):
        e=q-p; L=e@e
        if L<1e-12: continue
        t=(((P2-p)@e)/L).clip(0,1); d=np.minimum(d,np.linalg.norm(P2-p-t[:,None]*e,axis=1))
    return np.where(Path(a).contains_points(P2),-d,d)
side=lambda V:V[:,[2,1]]; top=lambda V:np.c_[V[:,0],V[:,2]]; face=lambda V:V[:,:2]
mir=lambda poly:[(-x,y) for x,y in poly][::-1]
def finer(g):
    V,N,F=g; e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,i=np.unique(e,axis=0,return_inverse=True); i=i.reshape(-1)+len(V); n=len(F); a,b,c=i[:n],i[n:2*n],i[2*n:]
    nn=N[u].mean(1); return np.r_[V,V[u].mean(1)],np.r_[N,nn/np.linalg.norm(nn,axis=1,keepdims=True)],np.concatenate([np.c_[F[:,0],a,c],np.c_[a,F[:,1],b],np.c_[c,b,F[:,2]],np.c_[a,b,c]])
ring=lambda V,x,y,r:np.hypot(V[:,0]-x,V[:,1]-y)-r
GAPM=M('panel_gap',(.01,.01,.011),0,.9)
def put(name,g,mat,edge=.16,push=0,rim_dark=False,inside=False):
    """Turns a piece of the skin into an object, with its rim turned in so that gaps look deep."""
    V,N,F=g
    if len(F)<2: print('EMPTY',name); return
    V=V+N*push
    if inside: N=-N; F=F[:,::-1]; edge=-edge      # seen from the cabin
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); ks=np.sort(e,1); _,ix,ct=np.unique(ks,axis=0,return_index=True,return_counts=True); rim=e[ix[ct==1]]
    vv,nn,ff=[V],[N],[F]
    if edge:
        A,B=rim[:,0],rim[:,1]; n0=len(V); m0=len(A); d=np.cross(V[B]-V[A],N[A]); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
        vv.append(np.concatenate([V[A],V[B],V[B]-N[B]*edge,V[A]-N[A]*edge])); nn.append(np.tile(d,(4,1))); r=np.arange(m0)+n0
        ff+= [np.c_[r+m0,r,r+3*m0],np.c_[r+m0,r+3*m0,r+2*m0]]
    vv,nn,ff=np.concatenate(vv),np.concatenate(nn),np.concatenate(ff)
    me=bpy.data.meshes.new(name); me.from_pydata(np.c_[vv[:,0],-vv[:,2],vv[:,1]].tolist(),[],ff.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(ff)); me.materials.append(mat)
    if rim_dark and edge: me.materials.append(GAPM); me.polygons.foreach_set('material_index',[0]*len(F)+(list(np.tile(rim_dark(V[rim[:,0]]).astype(int),2)) if callable(rim_dark) else [1]*(len(ff)-len(F))))
    me.normals_split_custom_set_from_vertices(np.c_[nn[:,0],-nn[:,2],nn[:,1]].tolist())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); part(o); return o
GAP=.028
def take(g,f): return cut(g,f+GAP)[0],cut(g,f-GAP)[1]       # the piece, and the rest without the gap
def both(g,proj,poly,name,mat,only=None,**kw):
    """The same outline on the left and, as NAME_r, on the right."""
    for s,e in ((1,''),(-1,'_r')):
        P=proj(g[0]*[s,1,1]); f=field(P,poly); x=g[0][:,0]*s
        f=np.maximum(f,1.-x) if only is None else np.maximum(f,only(g[0]*[s,1,1]))
        p,g=take(g,f); put(name+e,p,mat,**kw)
    return g

# ---- helpers for the lamps
tree=BVHTree.FromPolygons([tuple(v) for v in V],[tuple(f) for f in F[keep].tolist()])
black_=M('lamp_black',(.01,.01,.012),.1,.12); satin=M('lamp_satin',(.42,.43,.44),.9,.32); barrel=M('lamp_barrel',(.17,.175,.18),.85,.38); black_.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.15; refl=M('lamp_mirror',(.86,.87,.88),1,.07); bulb=M('bulb',(.8,.82,.84),.2,.05); bezel=M('lamp_bezel',(.78,.79,.8),1,.14)
def onto(x,y,back=False,deep=0.):
    """The point of the skin seen straight from the front or the back at x, y, moved in by deep."""
    q=tree.ray_cast((x,y,-45 if back else 20),(0,0,1 if back else -1)); return np.array(q[0])-deep*np.array(q[1]),np.array(q[1])
class Inner:
    """The base inside a lamp: it bends round the corner like the lens, but leans back less. All parts of the lamp stand on it."""
    def __init__(s_,poly,back,lean,gap):
        p=Path(poly); (x0,y0),(x1,y1)=poly.min(0),poly.max(0); q=np.array([(x,y) for x in np.linspace(x0,x1,34) for y in np.linspace(y0,y1,18) if p.contains_point((x,y))]); z=np.array([onto(x,y,back)[0][2] for x,y in q]); s_.o=((x0+x1)/2,(y0+y1)/2); s_.sg=-1. if back else 1.
        s_.c=np.linalg.lstsq(s_.b(q[:,0],q[:,1]),z,rcond=None)[0]*np.array([1,1,1,1,lean,lean,lean*.5,0]); s_.c[0]-=s_.sg*(((s_.b(q[:,0],q[:,1])@s_.c-z)*s_.sg).max()+gap)
    def b(s_,x,y): x,y=np.asarray(x,float)-s_.o[0],np.asarray(y,float)-s_.o[1]; return np.stack([x*0+1,x,x*x,x**3,y,x*y,y*y,y**3],-1)
    def z(s_,x,y,deep=0): return s_.b(np.abs(x),y)@s_.c-s_.sg*deep
    def p(s_,x,y,deep=0): return np.array([x,y,float(s_.z(x,y,deep))])
    def n(s_,x,y):
        x,y=np.asarray(x,float),np.asarray(y,float); h_=.02; dx=(s_.z(x+h_,y)-s_.z(x-h_,y))/2/h_; dy=(s_.z(x,y+h_)-s_.z(x,y-h_))/2/h_; v=np.stack([-dx,-dy,dx*0+1],-1)*s_.sg; return v/np.linalg.norm(v,axis=-1,keepdims=True)
    def g(s_,g_,deep): V_,N_,F_=g_; return np.c_[V_[:,0],V_[:,1],s_.z(V_[:,0],V_[:,1],deep)],s_.n(V_[:,0],V_[:,1]),F_
def shell(g_,I_,poly,s,deep,room):
    """The black tub of a lamp: at its rim it meets the lens, inside it lies on the base."""
    V_,N_,F_=g_; t=np.clip(-field(face(V_*[s,1,1]),poly)/.42,0,1); t=t*t*(3-2*t)
    for q_ in room: k_=np.clip((.16-field(face(V_*[s,1,1]),q_))/.13,0,1); t=np.maximum(t,k_)
    t=t[:,None]; A=V_-N_*.05; B=np.c_[V_[:,0],V_[:,1],I_.z(V_[:,0],V_[:,1],deep)]; P_=A*(1-t)+B*t; n=np.zeros_like(P_); c=np.cross(P_[F_[:,1]]-P_[F_[:,0]],P_[F_[:,2]]-P_[F_[:,0]])
    for i in range(3): np.add.at(n,F_[:,i],c)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; return P_,(n if (n[:,2]*I_.sg).mean()>0 else -n),F_
def loose(name,g_,mat,edge,push=0): put(name,g_,mat,edge=edge,push=push); GROUP[NOW[0]].pop(); return bpy.data.objects[name]
def seat(x,y,I_,proud,tilt):
    n=I_.n(x,y); d=np.array([0,0,I_.sg])*(1-tilt)+n*tilt; d/=np.linalg.norm(d); return I_.p(x,y,-proud),d
def along(pts,I_,deep,r_,mat,n=6): return tube([I_.p(x,y,deep) for x,y in pts],r_,mat,n,line=True)
def ribs_v(x0,x1,k,y0,y1,s,I_,deep,r_,mat,inside=None):
    """Upright flutes, each a thin rod; inside(x, y) says where they may be."""
    out=[]
    for x in np.linspace(x0,x1,k):
        q=[(s*x,y) for y in np.linspace(y0,y1,9) if inside is None or inside(x,y)]
        if len(q)>2: out.append(along(q,I_,deep,r_,mat,5))
    return out

# ---- wheel arches and floor come out first
def oval(P,z,y,rz,ry): return (np.hypot((P[:,2]-z)/rz,(P[:,1]-y)/ry)-1)*min(rz,ry)
for z,y,rz,ry in ((-.33,3.1,3.66,3.72),(-23.2,3.05,3.42,3.5)):
    f=np.maximum(oval(G[0],z,y,rz,ry),5.6-abs(G[0][:,0])); low=np.maximum(abs(G[0][:,2]-z)-rz,np.maximum(G[0][:,1]-y,5.6-abs(G[0][:,0])))
    G=cut(G,np.minimum(f,low))[1]
floor,G=cut(G,G[0][:,1]-np.interp(G[0][:,2],[-31,-27.5,-26.5,3,5.5],[2.72,2.62,2.12,2.12,1.98])); rim=floor; P=rim[0]; rim,_=cut(rim,np.minimum(4.6-P[:,2],29.4+P[:,2])); put('lower_lip',rim,dark,0)

# ---- windows
P=G[0]
ws=curve([(0,-7.05),(2.5,-7.15),(5,-7.6),(6.35,-8.25),(6.55,-8.7),(6.1,-10.3),(5.55,-11.5),(5.1,-11.72),(2.5,-11.62),(0,-11.6)],8,False); ws=np.r_[ws,(ws*[-1,1])[::-1][1:-1]]
p,G=take(G,np.maximum(field(top(P),ws),7.6-P[:,1])); f=field(top(p[0]),ws); p,q=cut(p,f+np.where(p[0][:,2]<-10.9,.42,.2)); put('windshield',p,glass,push=-.03,edge=0); put('windshield_border',q,frit,push=-.03,edge=.05)
P=G[0]; rw=curve([(0,-19.3),(3,-19.35),(4.9,-19.55),(6.1,-20.15),(6.9,-21.3),(7.1,-22.4),(6.8,-23.5),(5.9,-24.35),(4,-24.75),(0,-24.88)],8,False); rw=np.r_[rw,(rw*[-1,1])[::-1][1:-1]]
p,G=take(G,np.maximum(field(top(P),rw),7.6-P[:,1])); p,q=cut(p,field(top(p[0]),rw)+np.interp(p[0][:,2],[-23.6,-22.4],[1.05,.55])); softwin=(p,q); put('rear_window',p,rearglass,push=-.03,edge=0); put('rear_window_border',q,frit,push=-.03,edge=.05)
win=np.r_[[(-8.6,8.5)],curve([(-9.4,9.2),(-10.9,10.4),(-12.1,11.2),(-13.1,11.55),(-14.6,11.7),(-16.3,11.67),(-17.4,11.35),(-18.05,10.6),(-18.35,9.6),(-18.45,8.5)],8,False)]
bar=lambda P:(P[:,2]+10.75+.18*(P[:,1]-8.9))
for s,e in ((1,''),(-1,'_r')):
    P=G[0]*[s,1,1]; w,G=take(G,np.maximum(field(side(P),win),1-P[:,0])); w,sl_=cut(w,field(side(w[0]*[s,1,1]),win)+.13); put('window_seal'+e,sl_,trim,push=.015,edge=.12)
    q,w=cut(w,-(bar(w[0])-.13)); put('quarter_glass'+e,q,glass,push=-.04); r,w=cut(w,-(bar(w[0])+.13)); put('window_bar'+e,r,trim,push=.0); put('door_glass'+e,w,glass,push=-.04)
# ---- hardtop, cowl
belt=lambda P:np.interp(-P[:,2],-BELT[::-1,0],BELT[::-1,1])+.03
P=G[0]; roofz=np.interp(abs(P[:,0]),[0,4,5.6,6.4],[-12.15,-12.2,-12.35,-12.6])
f=np.maximum.reduce([belt(P)-P[:,1],P[:,2]-np.where(P[:,1]>11.2,roofz,-16.),-24.72+.0*P[:,0]-P[:,2]+.055*abs(P[:,0])*np.clip(abs(P[:,0])-4,0,9)*-1*0,abs(P[:,0])-7.6])
f=np.maximum(f,field(top(P),np.r_[curve([(-7.9,-11),(-7.9,-20),(-7.35,-22.3),(-6.6,-23.75),(-5.2,-24.45),(-3,-24.75),(0,-24.85),(3,-24.75),(5.2,-24.5),(6.6,-23.75),(7.35,-22.3),(7.9,-20),(7.9,-11)],8,False)]))
p,G=take(G,f); put('hardtop',p,paint,edge=.3,rim_dark=True); NOW[0]='cabin'; put('headliner',p,cabin.quiet('headliner',(.045,.045,.049),1.),edge=0,push=-.34,inside=True); NOW[0]='body'
soft=M('soft_top_cloth',(.022,.022,.024),0,1); put('soft_top',p,soft,edge=.2,push=.012); put('soft_top_border',softwin[1],soft,push=.012,edge=.05); put('soft_top_window',softwin[0],rearglass,push=-.02,edge=0)          # the soft top when it is up: the same shape as the hardtop, in cloth
P=G[0]; cowl=curve([(0,-3.95),(3,-4.2),(5,-4.8),(6.2,-5.7),(7,-7.05)],8,False); cw=np.r_[cowl,[(6.62,-8.2)],ws[:len(ws)//2+1][::-1][-30:][:0],[(6.3,-8.05),(5,-7.55),(2.5,-7.1),(0,-7.0)]]; cw=np.r_[cw,(cw*[-1,1])[::-1][1:-1]]
p,G=take(G,np.maximum(field(top(P),cw),7.6-P[:,1])); put('cowl',p,trim,push=-.05)
# ---- lamps, hood
UV=lambda q:[(3.5+3.55*u,5.85+1.25*v) for u,v in q]
hl=curve(UV([(0,.28),(.04,.55),(.16,.75),(.35,.88),(.6,.97),(.8,1.0),(.94,.94),(1,.76),(.97,.5),(.85,.25),(.65,.08),(.42,0),(.2,.03),(.06,.13)]),7)
pod=curve(UV([(.143,.52),(.15,.63),(.185,.74),(.25,.79),(.4,.825),(.6,.86),(.68,.82),(.715,.7),(.72,.56),(.7,.43),(.64,.355),(.5,.36),(.35,.37),(.22,.39),(.16,.44)]),6)
mid_=curve(UV([(.335,.5),(.375,.8),(.45,.815),(.555,.835),(.535,.7),(.535,.56),(.55,.465),(.45,.46),(.34,.465)]),5)
side_=curve(UV([(.765,.9),(.81,.975),(.92,.965),(.975,.87),(.985,.74),(.955,.59),(.86,.46),(.765,.42),(.752,.55),(.755,.75)]),6)
amb=curve(UV([(.772,.83),(.86,.845),(.94,.83),(.955,.73),(.93,.6),(.855,.495),(.772,.465),(.765,.65)]),6)
amberc=clear('amber_lens',(.93,.15,.0),.88,.08); amberd=M('amber_deep',(.8,.12,0),.3,.15)
IH=Inner(np.array(hl),False,.8,.09)
for s,e in ((1,''),(-1,'_r')):
    P=G[0]*[s,1,1]; f_=np.maximum(field(face(P),hl),1-P[:,2]); back_=loose('hb',cut(cut(G,f_-.22)[0],None if 0 else np.maximum(field(face(cut(G,f_-.22)[0][0]*[s,1,1]),hl),0)+.08-.0001 if 0 else field(face(cut(G,f_-.22)[0][0]*[s,1,1]),hl)+.1)[1],black_,0,-.1); l,G=take(G,f_); put('headlight_lens'+e,l,lens,push=.0,edge=.0); l=finer(l); join('headlight'+e,[loose('hs',shell(l,IH,hl,s,.24,(pod,side_)),black_,0),back_]); l=finer(l); Q=lambda g:face(g[0]*[s,1,1])
    sd,l=cut(l,field(Q(l),side_)); am,_=cut(sd,field(Q(sd),amb)); pd,l=cut(l,field(Q(l),pod))
    a_,b_=UV([(.21,.56)])[0],UV([(.622,.6)])[0]
    for (cx,cy),rr in ((a_,.2),(b_,.335)): _,pd=cut(pd,np.hypot(Q(pd)[:,0]-cx,Q(pd)[:,1]-cy)-rr)
    md,pd=cut(pd,field(Q(pd),mid_)); PD=loose('k',IH.g(pd,.02),satin,.2)
    MD=loose('k2',IH.g(md,.17),refl,0)
    M_=lambda poly:[(s*x,y) for x,y in poly]; inm=Path(mid_).contains_point
    ey=lambda v:UV([(0,v)])[0][1]; ex=lambda u:UV([(u,0)])[0][0]
    # the middle reflector: upright facets above, fine lines across below
    facets=ribs_v(ex(.35),ex(.55),8,ey(.6),ey(.84),s,IH,.15,.022,refl,lambda x,y:inm((x,y)))+[along(M_([(x,ey(v)) for x in np.linspace(ex(.345),ex(.54),9)]),IH,.145,.011,bezel,5) for v in np.linspace(.475,.59,8)]
    rim=along(M_(np.r_[pod,pod[:1]]),IH,.01,.018,bezel,8)
    join('lamp_pod'+e,[PD,MD,rim]+facets)
    # low beam: a wide satin ring, a black throat and the projector's lens
    c_,d_=seat(s*b_[0],b_[1],IH,.07,.45); lo=lambda pr,mt,n=44,cap=False:lathe(c_,d_,pr,mt,n,cap)
    join('low_beam'+e,[lo([(-.42,.35),(-.12,.345),(-.03,.33),(0,.31),(-.005,.275),(-.03,.25)],satin),lo([(-.01,.305),(.006,.297),(.0,.289)],bezel),lo([(-.03,.25),(-.12,.235),(-.24,.225),(-.24,.01)],black_,44,True),lo([(-.22,.2),(-.13,.193),(-.06,.165),(-.015,.115),(.006,.06),(.012,.001)],M('projector',(.13,.15,.18),.75,.05)),lo([(-.235,.212),(-.19,.212),(-.18,.198)],bezel)])
    # high beam: a small lamp at the end of a barrel
    c_,d_=seat(s*a_[0],a_[1],IH,.06,.45); lo=lambda pr,mt,n=36,cap=False:lathe(c_,d_,pr,mt,n,cap)
    join('parking_light'+e,[lo([(-.4,.215),(-.06,.2),(-.0,.185),(0,.165),(-.03,.155)],barrel),lo([(-.0,.178),(.012,.17),(0,.162)],bezel),lo([(-.03,.155),(-.1,.13),(-.16,.08),(-.17,.001)],refl),lo([(-.035,.15),(.0,.13),(.022,.08),(.03,.001)],clear('small_lens',(.55,.6,.65),.4,.03))]+[lo([(-.06-.012*k,.125-.03*k),(-.05-.012*k,.12-.03*k),(-.06-.012*k,.115-.03*k)],bezel) for k in range(3)])
    # the turn signal: a mirror with facets, and the amber lens in front of it
    SD=loose('k3',IH.g(sd,.13),refl,0); ins=Path(side_).contains_point; ina=Path(amb).contains_point
    join('high_beam'+e,[SD,along(M_(np.r_[side_,side_[:1]]),IH,.03,.014,bezel,6)]+ribs_v(ex(.77),ex(.975),9,ey(.42),ey(.97),s,IH,.115,.028,refl,lambda x,y:ins((x,y))))
    AM=loose('k4',IH.g(am,-.03),amberc,.13)
    join('turn_signal'+e,[AM,along(M_(np.r_[amb,amb[:1]]),IH,-.03,.013,amberd,6)]+ribs_v(ex(.785),ex(.94),8,ey(.48),ey(.82),s,IH,.0,.02,amberd,lambda x,y:ina((x,y))))
    ends=[UV([(.098+.011*k+.03*w,.2+.06*k*0+.34*w)])[0] for k in range(4) for w in np.linspace(0,1,7)]
    join('lamp_lines'+e,[along(M_(ends[7*k:7*k+7]),IH,.21,.008,barrel,5) for k in range(4)])
hood=curve([(0,5.54),(1.7,5.47),(3.3,5.04),(4.4,4.5),(5.3,3.75),(6.02,2.8),(6.42,1.95),(6.7,.3),(6.95,-1.8),(7.05,-3.2),(7.0,-5.4),(6.8,-6.9)],8,False)
hd=np.r_[hood,(hood*[-1,1])[::-1][:-1]]; P=G[0]; p,G=take(G,np.maximum(field(top(P),hd),6.4-P[:,1])); put('hood',p,paint,edge=.22,rim_dark=True); put('hood_pad',cut(p,field(top(p[0]),np.array(hd)*[.9,1]+[0,-.35])+.25)[0],M('hood_pad',(.05,.05,.052),0,1),edge=0,push=-.26)
# ---- nose
mouth=curve([(0,4.68),(2.2,4.67),(3.2,4.63),(3.68,4.46),(3.84,4.16),(3.66,3.8),(3.1,3.5),(1.8,3.33),(0,3.28)],8,False); mouth=np.r_[mouth,(mouth*[-1,1])[::-1][1:-1]]
P=G[0]; f_=np.maximum(field(face(P),mouth),1-P[:,2]); q_=cut(G,f_-.3)[0]; put('grille',q_,cabin.quiet('grille_back',(.004,.004,.0045),1.,.05),push=-.42,edge=0); p,G=take(G,f_)
slot=curve([(0,2.56),(2.4,2.58),(3.8,2.68),(4.72,2.76),(4.2,2.5),(2.6,2.28),(0,2.24)],8,False); slot=np.r_[slot,(slot*[-1,1])[::-1][1:-1]]
P=G[0]; p,G=take(G,np.maximum(field(face(P),slot),1-P[:,2])); put('lower_grille',p,dark,push=-.14,edge=.2)
G=both(G,face,[(5.76+.48*math.cos(t),4.2+.48*math.sin(t)) for t in np.linspace(0,2*math.pi,28,endpoint=False)],'fog_blank',black,only=lambda P:1-P[:,2],push=-.22,edge=0)
P=G[0]; seam=np.interp(P[:,1],[1.5,6.2,7.2,7.6,8.2],[2.3,2.28,2.08,1.98,1.98]); p,G=take(G,seam-P[:,2]); put('front_bumper',p,paint,rim_dark=True)
# ---- tail
tl=[(5.5+1.72*np.sign(c)*abs(c)**.6,7.16+.8*np.sign(q)*abs(q)**.72+.05*c) for c,q in ((math.cos(t),math.sin(t)) for t in np.linspace(0,2*math.pi,56,endpoint=False))]
redc=clear('tail_red_lens',(.42,.0,.008),.8,.05); redr=M('tail_red_ring',(.33,.004,.01),.25,.14); smoke=clear('tail_smoke',(.05,.03,.035),.45,.05)
Y0=7.2; X1,X2=4.84,6.44; IT=Inner(np.array(tl),True,.4,.06)
for s,e in ((1,''),(-1,'_r')):
    P=G[0]*[s,1,1]; f_=np.maximum(field(face(P),tl),P[:,2]+28.0); q_=cut(G,f_-.22)[0]; back_=loose('hb',cut(q_,field(face(q_[0]*[s,1,1]),tl)+.1)[1],black_,0,-.1); l,G=take(G,f_); put('taillight_lens'+e,l,clear('tail_lens',(.03,.025,.03),.1,.03),push=.03,edge=.05); l=finer(l); join('taillight'+e,[loose('hs',shell(l,IT,np.array(tl),s,.26,(np.array([(6.2,6.9),(7.08,6.9),(7.08,7.5),(6.2,7.5)]),)),black_,0),back_]); l=finer(l); X=lambda g:g[0][:,0]*s; Yy=lambda g:g[0][:,1]-Y0
    ed,l=cut(l,-(field(face(l[0]*[s,1,1]),tl)+.1)); put('taillight_edge'+e,ed,black_,push=.0,edge=.1)
    # between the round lamps: a chrome frame, and in it the clear reversing light
    fr=np.maximum.reduce([abs(Yy(l))-.47,X1-X(l),X(l)-X2]); fr,l=cut(l,fr); wn,fr=cut(fr,np.maximum.reduce([abs(Yy(fr)+.02)-.38,.72-np.hypot(X(fr)-X1,Yy(fr)),.52-np.hypot(X(fr)-X2,Yy(fr))]))
    # beyond the outer one: the small red reflector in its chrome tab
    tb,l=cut(l,np.maximum.reduce([abs(Yy(l))-.27,X2-X(l),X(l)-7.06])); rr_,tb=cut(tb,np.maximum.reduce([abs(Yy(tb))-.18,6.9-X(tb),X(tb)-7.03]))
    K=[loose('k1',IT.g(fr,.04),bezel,.2),loose('k2',IT.g(wn,.17),refl,0),loose('k3',IT.g(tb,.03),bezel,.16)]
    join('taillight_rim'+e,[K[0],K[2]]); put('side_reflector'+e,IT.g(rr_,.04),redr,edge=.05)
    iw=lambda x,y:abs(y-Y0+.02)<.375 and math.hypot(x-X1,y-Y0)>.73 and math.hypot(x-X2,y-Y0)>.53
    join('reverse_light'+e,[K[1]]+ribs_v(X1+.6,X2-.42,13,Y0-.4,Y0+.36,s,IT,.15,.02,refl,iw)+ribs_v(X1+.66,X1+.82,5,Y0-.4,Y0+.36,s,IT,.08,.014,bezel,iw)+[lathe(IT.p(s*5.68,Y0+.04,.15),(0,0,-1),[(-.02,.13),(.03,.12),(.07,.08),(.085,.001)],bulb,24)])
    # the inner lamp: a red ring round a smoked one with upright flutes
    c_,d_=seat(s*X1,Y0,IT,.05,.6); lo=lambda pr,mt,n=64,cap=False:lathe(c_,d_,pr,mt,n,cap)
    join('taillight_ring'+e,[lo([(-.45,.67),(-.03,.665),(.0,.65),(-.01,.632)],bezel),lo([(-.012,.632),(.012,.61),(.022,.55),(.02,.48),(.006,.435),(-.02,.425)],redr)]+[lo([(.012,q+.011),(.026,q),(.012,q-.011)],redc) for q in (.59,.555,.52,.485,.455)]+[lo([(-.02,.428),(.012,.418),(.005,.402),(-.12,.395)],bezel)])
    _,u_,v_=axis(d_); up_=np.array([0,1.,0])-d_*d_[1]; up_/=np.linalg.norm(up_); ri=np.cross(up_,d_); fl=[]
    for w in np.linspace(-.36,.36,17): hh=math.sqrt(max(.385**2-w*w,0)); fl.append(tube([c_-d_*.1+ri*w-up_*hh,c_-d_*.085+ri*w,c_-d_*.1+ri*w+up_*hh],.022,barrel,6,1,line=True))
    join('taillight_middle'+e,[lo([(-.13,.395),(-.14,.001)],barrel),lo([(-.03,.4),(-.0,.33),(.018,.18),(.022,.001)],smoke)]+fl)
    # the outer lamp: a red lens over a bowl
    c_,d_=seat(s*X2,Y0,IT,.03,.85); lo=lambda pr,mt,n=56,cap=False:lathe(c_,d_,pr,mt,n,cap)
    join('taillight_red'+e,[lo([(-.4,.485),(-.03,.48),(.0,.465),(.0,.43),(-.04,.415)],bezel),lo([(-.04,.415),(-.12,.36),(-.2,.24),(-.24,.1),(-.24,.001)],refl),lo([(-.22,.07),(-.12,.07),(-.07,.045),(-.06,.001)],bulb,20),lo([(-.02,.42),(.015,.38),(.045,.27),(.062,.14),(.066,.001)],redc)]+[lo([(-.06-.03*k,.345-.07*k),(-.05-.03*k,.335-.07*k),(-.06-.03*k,.325-.07*k)],bezel,40) for k in range(3)])
G=(G[0],G[1],G[2]); P=G[0]
G=both(G,top,[(6.85+.88*math.cos(t),-26.85+.98*math.sin(t)) for t in np.linspace(0,2*math.pi,36,endpoint=False)],'fuel_door',paint,only=lambda P:np.maximum(7.6-P[:,1],1-P[:,0])) if False else G
P=G[0]; c_=P[np.argmin(abs(P[:,2]+27.08)+abs(P[:,1]-8.3)+9*(P[:,0]<6))]; p,G=take(G,(np.hypot((P[:,2]-c_[2])/.9,np.hypot(P[:,0]-c_[0],P[:,1]-c_[1])/.62)-1)*.7); put('fuel_door',p,paint,rim_dark=True)
P=G[0]; p,G=take(G,np.maximum.reduce([abs(P[:,0])-np.interp(-P[:,2],[25.2,26.9,28.5,29.6,30.4],[6.62,6.42,6.08,5.75,5.6]),P[:,2]+25.42+.004*P[:,0]**2,7.42-P[:,1]])); put('trunk_lid',p,paint,rim_dark=True)
P=G[0]; va=np.r_[curve([(-6.5,1),(-6.1,2.5),(-5.6,2.75),(-5.0,2.95),(-4.2,3.1),(0,3.12),(4.2,3.1),(5.0,2.95),(5.6,2.75),(6.1,2.5),(6.5,1)],8,False)]; p,G=take(G,np.maximum(field(face(P),va),P[:,2]+27.5)); put('rear_valance',p,black,push=-.1,edge=.05)
P=G[0]; dish=rounded([(-2.86,7.66),(-2.86,6.24),(-1.6,6.16),(1.6,6.16),(2.86,6.24),(2.86,7.66),(1.6,7.76),(-1.6,7.76)],.5,9); p,G=cut(G,np.maximum(field(face(P),dish),P[:,2]+28)); put('plate_dish',p,paint,edge=.3,push=.15)
P=G[0]; rb=np.where(P[:,1]>5.95,np.interp(P[:,1],[5.95,6.6],[-26.4,-28.7]),-20.5); lo=np.r_[curve([(-25.6,5.9),(-26.6,6.02),(-27.8,6.3),(-29,6.62)],6,False),[(-33,6.7),(-33,1),(-24,1),(-24,5.9)]]
p,G=take(G,np.minimum(field(side(P),lo),np.maximum.reduce([P[:,1]-7.42,P[:,2]+28.6,abs(P[:,0])-6.6]))); put('rear_bumper',p,paint,edge=.25,rim_dark=lambda P:(P[:,1]>7.385)|(abs(P[:,0])>3.1))
# ---- sides
door=np.r_[curve([(-7.22,2.93),(-6.98,4.07),(-6.88,5.52),(-6.93,7.0),(-7.2,7.7),(-7.9,8.6),(-8.4,9.2)],6,False),[(-18.0,9.2)],curve([(-18.3,8.6),(-18.8,8.05),(-19.05,7.38),(-18.93,6.42),(-18.48,5.06),(-17.73,3.85),(-16.97,3.36),(-15.43,3.03),(-13.51,2.93),(-11.5,2.92)],6,False)]
for s in (1,-1): P=G[0]*[s,1,1]; G=cut(G,np.maximum(np.hypot(P[:,2]+16.67,P[:,1]-7.6)-.5,1-P[:,0]))[1]
G=both(G,side,door,'door',paint,rim_dark=True)
for n_ in ('door','door_r'): pass
G=both(G,side,[(-5.35+.24*math.cos(t),5.9+.24*math.sin(t)) for t in np.linspace(0,2*math.pi,24,endpoint=False)],'side_marker',amber,push=.05)
for s,e in ((1,''),(-1,'_r')):
    P=G[0]*[s,1,1]; p,G=take(G,np.maximum(field(side(P),np.r_[[(-3,2.93),(-3,1),(-21,1),(-21,3.86)],curve([(-17.75,3.86),(-17.0,3.32),(-16.2,3.03),(-15.4,2.93)],8,False)]),1-P[:,0])); put('sill'+e,p,paint,edge=.12,push=.045)
    P=G[0]*[s,1,1]; p,G=take(G,np.maximum.reduce([-7.6-P[:,2],1-P[:,0],P[:,1]-8.9])); put('front_fender'+e,p,paint,rim_dark=True)
P=G[0]; p,G=take(G,-P[:,2]-14.); put('windshield_frame',p,paint,edge=.28,rim_dark=True); put('pillar_trim',cut(p,8.42-p[0][:,1])[0],cabin.quiet('pillar_trim',(.024,.0245,.027),.75),edge=-.27,push=-.3,inside=True)
put('rear_body',G,paint,rim_dark=True)

# ---- things that stand on the skin
SKIN=(V,N,F[keep])
NOW[0]='body'; join('bumper_baffles',[box((-4.2,4.2),(2.2,3.1),(5.75,5.85),black),box((-5.0,5.0),(2.3,3.6),(-29.5,-29.4),black)])
def lattice(poly,push,step,w):
    """Honeycomb: every side of every cell once."""
    P_=Path(np.array(poly)*[1.0,1.0]); out=[]; seen=set(); a_=step/math.sqrt(3); yc=(poly[:,1].min()+poly[:,1].max())/2
    for i in range(-30,31):
        for j in range(-8,9):
            cx,cy=(i+.5*(j%2))*step,yc+j*1.5*a_; v=[(cx+a_*math.sin(k*math.pi/3),cy+a_*math.cos(k*math.pi/3)) for k in range(6)]
            for p,q in zip(v,v[1:]+v[:1]):
                key=tuple(sorted(((round(p[0],2),round(p[1],2)),(round(q[0],2),round(q[1],2)))))
                if key in seen or not (P_.contains_point(p) or P_.contains_point(q)): continue
                seen.add(key); zp,zq=tree_(*p),tree_(*q)
                if zp is None or zq is None: continue
                d=np.array([q[0]-p[0],q[1]-p[1],0]); d/=np.linalg.norm(d); n_=np.array([-d[1],d[0],0])*w; p3,q3=np.array([*p,zp+push]),np.array([*q,zq+push])
                out.append(mesh([tuple(k) for k in (p3-n_,q3-n_,q3+n_,p3+n_,p3-n_*1.3-[0,0,.16],q3-n_*1.3-[0,0,.16],q3+n_*1.3-[0,0,.16],p3+n_*1.3-[0,0,.16])],[(0,1,2,3),(1,0,4,5),(3,2,6,7)],GRID,20))
    return out
GRID=cabin.quiet('grille_mesh',(.013,.013,.014),.5,.3)
from mathutils.bvhtree import BVHTree
tree=BVHTree.FromPolygons([tuple(v) for v in V],[tuple(f) for f in F[keep].tolist()])
def tree_(x,h):
    q=tree.ray_cast((x,h,12),(0,0,-1)); return q[0][2] if q[0] else None
join('grille_mesh',lattice(np.array(mouth),-.13,.2,.013))
def deck(x,z): q=tree.ray_cast((x,16,z),(0,-1,0)); return q[0][1]
NOW[0]='body'; ZB,HW=-25.2,1.84; hump=lambda x:.37*max(1-abs(x/HW)**2.6,0)**.62
xs=HW*np.sin(np.linspace(-math.pi/2,math.pi/2,49)); rows=[]
for k in np.linspace(0,1,12): rows.append([(x,deck(x,-24.8-(abs(ZB)-24.8)*k)-.012+hump(x)*math.sin(k*math.pi/2)**.75,-24.8-(abs(ZB)-24.8)*k) for x in xs])
lip=[[(x,deck(x,ZB)-.012+hump(x)*f_,ZB-dz) for x in xs] for f_,dz in ((1.0,.035),(.93,.04),(.9,.0))]
join('stop_light_cover',[sheet(rows+lip,paint,60)])
lensr=clear('stop_lens',(.3,.0,.006),.62,.05)
face_=lambda dz,f0,f1,mt,bul=0:sheet([[(x*.985,deck(x,ZB)+.004+hump(x)*(f0+(f1-f0)*k),ZB+dz-bul*math.sin(math.pi*min(k+.25,1))) for x in xs] for k in np.linspace(0,1,7)],mt,60)
leds=[]
for x in np.linspace(-1.34,1.34,10): p_=(x,deck(x,ZB)+.01+hump(x)*.46,ZB+.05); leds+=[lathe(p_,(0,.05,-1),[(.02,.06),(.0,.045),(-.0,.02),(-.0,.001)],M('led_seat',(.35,.03,.04),.6,.2),18),lathe(p_,(0,.05,-1),[(-.0,.03),(.02,.026),(.035,.001)],M('led_red',(.75,.02,.03),.1,.15),12)]
join('third_brake_light',[face_(.075,0,.9,M('stop_back',(.12,.006,.01),.4,.3)),face_(.0,0,.92,lensr,.03)]+leds)
def hit(o,d): r=tree.ray_cast(o,d); return np.array(r[0]),np.array(r[1])
T_=T; L=lambda name,rings,mat,cap=True:loft(rings,mat,cap)
T=T_(28)
def egg(name,c,r,mat,cutx=None,e=2.2):
    rr=[]
    for u in np.linspace(-1,1,17):
        k=(1-abs(u)**e)**(1/e) if abs(u)<1 else .02
        rr.append([(c[0]+r[0]*k*math.cos(t),c[1]+r[1]*k*math.sin(t),c[2]+r[2]*u) for t in T])
    return L(name,rr,mat)
for s,e in ((1,''),(-1,'_r')):
    # mirrors: the shell, its glass, and the foot on the door
    mx,my,mz=8.3,9.28,-11.75; oval_=lambda t:(math.cos(t)*(1+.07*math.cos(t)),math.sin(t)*(1-.10*math.cos(t)))     # a bullet: fuller toward the car, round and open at the back
    msec=lambda z,a,dx=0,dy=0:[(s*(mx+dx-a*.86*oval_(t)[0]),my+dy+a*.61*oval_(t)[1],z) for t in T_(40)]
    foot=[]
    for k in np.linspace(0,1,9):
        q=(1-k)**1.6; fx,fy,fz=7.55+.5*k**.9,8.2+.6*k,-10.55-.33*k; foot.append([(s*(fx+(.2+.13*q)*math.cos(t)*(1 if math.cos(t)>0 else .75)),fy-.05*q*math.cos(t),fz+(.3+.27*q)*math.sin(t)) for t in T_(28)])
    fb=[[(s*(7.52+(.36+.03)*math.cos(t)*(1 if math.cos(t)>0 else .75)),y-.05*math.cos(t),-10.55+.6*math.sin(t)) for t in T_(28)] for y in (8.02,8.22)]
    join('mirror'+e,[L('k',[msec(mz+1.7*u,math.sqrt(max(1-u**2.1,0))**1.05+.004,0.02*u,-.05*u) for u in np.sin(np.linspace(0,math.pi/2,16))],paint,True),
        L('k',[msec(mz+.02,1.0),msec(mz-.06,.99),msec(mz-.09,.95),msec(mz-.06,.86),msec(mz+.03,.8)],trim,False),
        L('k',foot,paint,True),L('k',fb,dark,True)]); join('mirror_glass'+e,[L('k',[msec(mz+.02,.81),msec(mz+.021,.01)],M('mirror_glass',(.55,.57,.6),1,.04),False)])
    # the door handle: a bar over a round hollow, and the plug with the lock behind it
    hz,hy,hr=-16.67,7.6,.5; ro=[]
    def sk(y,z): return hit((s*12,y,z),(-s,0,0))[0]
    for r_,dp in ((.56,-.004),(.5,-.012),(.47,.02),(.42,.09),(.32,.16),(.18,.2),(.02,.21)): ro.append([tuple(np.array(sk(hy+r_*math.cos(t),hz+r_*math.sin(t)))-np.array([s*dp,0,0])) for t in T_(48)])
    zz=np.linspace(-15.58,-17.5,25); hh=[]
    for i,z in enumerate(zz):
        u=2*i/24-1; x=abs(sk(hy,z)[0]); o_=.27*max(1-abs(u)**5,0)**.5; ht=.155*max(1-abs(u)**7,0)**.5*(1-.1*u*u)+.012; hh.append([(s*(x+o_-.05+.085*math.cos(t)),hy+ht*math.sin(t)*(1 if abs(math.sin(t))<.95 else .97),z) for t in T_(24)])
    pl=[]
    for i,z in enumerate(np.linspace(-17.53,-18.08,9)): u=i/8; x=abs(sk(hy,z)[0]); h_=.165*math.sqrt(max(1-u**4,0))+.01; pl.append([(s*(x+(.14*math.sqrt(max(1-u**3,0)))*max(math.cos(t),-.2)),hy+h_*math.sin(t),z) for t in T_(24)])
    kx=abs(sk(hy,-17.84)[0]); join('door_handle'+e,[L('k',ro,paint,False),L('k',hh,paint),L('k',pl,paint),disc((s*(kx+.1),hy,-17.84),(s,0,0),.075,.035,steel,20,.01),disc((s*(kx+.12),hy,-17.66),(s,0,0),.035,.03,dark,14,.01)])
    # soft top hinges covers on the deck beside the hardtop
    p0,_=hit((s*5.95,14,-24.85),(0,-1,0)); join('deck_cover'+e,[block([(p0[0]-.29,-25.3),(p0[0]+.29,-25.3),(p0[0]+.29,-24.5),(p0[0]-.29,-24.5)],p0[1]-.12,p0[1]+.17,M('cover_silver',(.3,.3,.3),.85,.25),.14,.09,top=lambda x,z:.05*(z+24.9))])
    # tail pipe
    join('tail_pipe'+e,[L('k',[[(s*(4.55)+r*math.cos(t),2.68+r*.9*math.sin(t),z) for t in T] for z,r in ((-28.6,.36),(-30.45,.38),(-30.45,.33),(-29.4,.31))],chrome,cap=False)]+[disc((s*4.55,2.68,-29.45),(0,0,1),.32,.03,dark,24,.01),L('k',[[(s*4.55+(.305)*math.cos(t),2.68+.27*math.sin(t),z) for t in T] for z in (-29.4,-30.3)],GAPM,False)])
p0,_=hit((-6.45,14,-27.6),(0,-1,0)); join('antenna',[L('k',[[(p0[0]+r*math.cos(t),p0[1]+h,p0[2]-.08-h*.38+r*1.5*math.sin(t)) for t in T[::2]] for h,r in ((-.12,.17),(.02,.15),(.1,.12),(.26,.085),(.3,.06),(1.0,.045),(1.32,.03),(1.36,.01))],dark)])
def wiper(x0,x1,z0,z1):
    q=[hit((x,16,z),(0,-1,0)) for x,z in zip(np.linspace(x0,x1,12),np.linspace(z0,z1,12))]
    return L('k',[[(p[0],p[1]+.1+.06*math.sin(t),p[2]+.09*math.cos(t)) for t in T[::4]] for p,_ in q],dark)
join('wipers',[wiper(3.2,-2.2,-6.6,-7.35),wiper(-1.2,-6.0,-6.5,-7.9)])

# ---- wheels: 16 inch alloys with five spokes, 205/50 R16, over the brakes
from scipy.interpolate import PchipInterpolator as PC_
alloy=M('wheel_alloy',(.36,.365,.375),.75,.36)
RT,RR,YC=3.057,2.17,3.0
def turned(name,c,prof,mat,s,n=72):
    return L(name,[[(c[0]+s*u,c[1]+r*math.cos(t),c[2]+r*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)] for u,r in prof],mat,False)
def wheel(name,z,xo,s,e,rear):
    c=(s*xo,YC,z); W=2.05
    tr=turned('k',c,[(-.2,2.1),(-.05,2.13),(-.0,2.2),(.03,2.32),(.045,2.45),(.03,2.62),(-.02,2.78),(-.09,2.9),(-.12,2.905),(-.13,2.94),(-.2,2.985),(-.33,3.03),(-.6,3.052),(-1.02,3.057),(-1.45,3.052),(-1.72,3.03),(-1.85,2.985),(-1.95,2.9),(-2.06,2.6),(-2.0,2.2),(-1.9,2.08)],tire,s,96)
    for u_ in (-.52,-.86,-1.2,-1.54): pass
    grooves=[turned('k',c,[(u_-.045,3.03),(u_-.04,3.0591),(u_+.04,3.0591),(u_+.045,3.03)],GAPM,s,96) for u_ in (-.52,-.86,-1.2,-1.54)]
    join(name+'_tire'+e,[tr]+grooves+[turned('k',c,[(.043,2.4+k),(.052,2.41+k),(.043,2.42+k)],tire,s,96) for k in (0,.42)])
    k=[turned('k',c,[(-.12,2.1),(-.02,2.165),(.03,2.175),(.045,2.155),(.035,2.12),(-.02,2.09),(-.06,2.06),(-.075,1.98),(-.1,1.93),(-.18,1.9),(-.24,1.86),(-.27,1.79),(-.33,1.765),(-.6,1.75),(-1.9,1.84),(-1.95,2.1)],alloy,s,96)]
    # the face: hub and spokes in one piece, cut out of a disc, with soft shoulders
    rr_,tt_=np.r_[.24:2.10:56j],np.linspace(0,2*math.pi,361)[:-1]; A_,B_=np.meshgrid(rr_,tt_,indexing='ij'); py,pz=(A_*np.cos(B_)).ravel(),(A_*np.sin(B_)).ravel(); n_=len(tt_); r_=np.hypot(py,pz)
    a_=(np.arctan2(pz,py)+math.pi/5)%(2*math.pi/5)-math.pi/5; al,ac=r_*np.cos(a_),abs(r_*np.sin(a_)); hw=PC_([-3,.6,1.1,1.6,2.1,3],[.345,.345,.315,.325,.375,.5])(al); ds=np.where(al>0,ac-hw,9); dh=r_-.68; k_=.26; h_=np.clip(.5+.5*(dh-ds)/k_,0,1); sd=dh*(1-h_)+ds*h_-k_*h_*(1-h_)
    hgt=PC_([.24,.34,.5,.75,1.0,1.4,1.8,2.1],[-.12,-.125,-.15,-.19,-.2,-.155,-.06,.06])(r_)-.1*np.clip(1+sd/.1,0,1)**2-.012*np.clip(1+sd/.3,0,1)
    for i in range(5): q_=np.hypot(py-.55*math.cos(2*math.pi*i/5),pz-.55*math.sin(2*math.pi*i/5)); hgt-=.07/(1+np.exp(np.clip((q_-.155)/.012,-40,40)))
    VV=np.c_[c[0]+s*hgt,c[1]+py,c[2]+pz]; ia=np.arange(len(rr_)*n_).reshape(len(rr_),n_); ib=np.roll(ia,-1,1); FF=np.concatenate([np.stack([ia[:-1],ib[:-1],ib[1:]],-1).reshape(-1,3),np.stack([ia[:-1],ib[1:],ia[1:]],-1).reshape(-1,3)])
    if s<0: FF=FF[:,::-1]
    fn_=np.cross(VV[FF[:,1]]-VV[FF[:,0]],VV[FF[:,2]]-VV[FF[:,0]]); 
    if (fn_[:,0]*s).mean()<0: FF=FF[:,::-1]; fn_=-fn_
    NN=np.zeros_like(VV)
    for i in range(3): np.add.at(NN,FF[:,i],fn_)
    NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-12; face_w=cut((VV,NN,FF),sd)[0]; k.append(loose('wk',face_w,alloy,0))
    # its sides, straight back
    V_,N_,F_=face_w; ed=np.concatenate([F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,0]]]); _,ix,ct=np.unique(np.sort(ed,1),axis=0,return_index=True,return_counts=True); ed=ed[ix[ct==1]]; q_=[]; fq=[]
    for a,b_ in ed: n0=len(q_); q_+=[tuple(V_[a]),tuple(V_[b_]),tuple(V_[b_]-[s*.34,0,0]),tuple(V_[a]-[s*.34,0,0])]; fq.append((n0,n0+1,n0+2,n0+3))
    k.append(mesh(q_,fq,alloy,30))
    k.append(turned('k',c,[(-.6,.66),(-.3,.7)],alloy,s,40)); k.append(turned('k',c,[(-.16,.3),(-.1,.295),(-.085,.27),(-.09,.24),(-.085,.12),(-.083,.005)],M('wheel_cap',(.5,.52,.54),.8,.25),s,48))
    va=.35; k.append(tube([(c[0]+s*-.16,c[1]+1.86*math.cos(va),c[2]+1.86*math.sin(va)),(c[0]+s*-.02,c[1]+1.8*math.cos(va),c[2]+1.8*math.sin(va))],.04,dark,10)); join(name+e,k)
    nuts=[]
    for i in range(5):
        a=2*math.pi*i/5; q=(c[0],c[1]+.55*math.cos(a),c[2]+.55*math.sin(a)); nuts.append(turned('k',q,[(-.4,.105),(-.17,.105),(-.13,.09),(-.115,.05),(-.112,.004)],chrome,s,6))
    join(name+'_nuts'+e,nuts)
    rd,th=(1.4,.1) if rear else (1.45,.22); u=-.82
    join(('rear' if rear else 'front')+'_disc'+e,[turned('k',c,[(u,.7),(u,rd),(u-th,rd),(u-th,.7)],steel,s),turned('k',c,[(u,.7),(u+.35,.68),(u+.37,.36)],steel,s,40)])
    sg=1 if rear else -1; cal=[]                                      # the caliper sits behind the front axle, and ahead of the rear one
    for a0,a1,r0,r1,w0,w1 in ((-.36,.36,.86,1.56,.28,.62),(-.24,.24,.95,1.5,.45,1.0)):
        rr=[]
        for t in np.linspace(a0,a1,9):
            t=math.pi/2*sg+t+(.15*sg); rr.append([(c[0]+s*(u+x),c[1]+r*math.cos(t),c[2]+r*math.sin(t)) for x,r in ((w0,r0),(w0,r1-.06),(w0-.06,r1),(-w1,r1),(-w1,r0))])
        cal.append(L('k',rr,cast))
    join(('rear' if rear else 'front')+'_caliper'+e,cal)
NOW[0]='base'
for s,e in ((1,''),(-1,'_r')):
    wheel('front_wheel',0,8.42,s,e,False); wheel('rear_wheel',-23.3,8.45,s,e,True)
    # the inside of the wheel houses, dark, so that nobody looks into an empty car
    for z,y,rz,ry in ((-.33,3.1,3.68,3.74),(-23.2,3.05,3.44,3.52)):
        A=np.linspace(-math.pi*.54,math.pi*.54,48); xi=6.25 if z>-9 else 5.7; rim_=[]
        for t in A: q=tree.ray_cast((s*14,y+ry*1.025*math.cos(t),z+rz*1.025*math.sin(t)),(-s,0,0)); rim_.append(abs(q[0][0])-.06 if q[0] and abs(q[0][0])>6.8 else 7.2)
        ro=lambda x,k:[(s*(x if x else w),y+ry*k*math.cos(t),z+rz*k*math.sin(t)) for t,w in zip(A,rim_)]
        j=[L('k',[ro(0,1.0),ro(xi,.97)],dark,False)]; j.append(m.add('k',[m.at(*p) for p in ro(xi,.97)],[tuple(range(48))],dark)); join(('front' if z>-9 else 'rear')+'_liner'+e,j)
# the trunk: a plain lining a little inside the skin, and its floor
NOW[0]='body'; g=(V-N*.45,N,F[keep]); q=g[0]
f=np.maximum.reduce([q[:,2]+24.9,3.6-q[:,1],q[:,1]-np.where(abs(q[:,0])<5.6,8.0,9)]); f=np.maximum(f,-(np.maximum(oval(q,-23.3,3.05,3.7,3.9),5.4-abs(q[:,0])))); f=np.maximum(f,-np.maximum(field(np.c_[abs(q[:,0]),q[:,1]],np.array(tl))-.25,q[:,2]+26)); put('trunk_lining',cut(g,f)[0],M('trunk_carpet',(.03,.03,.032),0,1),0)
join('trunk_floor',[box((-5.2,5.2),(3.5,3.6),(-29.7,-20.6),M('trunk_carpet',(.03,.03,.032),0,1)),box((-5.3,5.3),(3.6,8.6),(-20.8,-20.6),dark)])
NOW[0]='body'
bay.make(); cabin.make(); under.make(); service.make(); more.make(); wires.make(); engine.make(); drive.make(); extra.make()
# nothing inside may touch the skin: points too close to it move in
whole=BVHTree.FromPolygons([tuple(v) for v in V],[tuple(f) for f in F[keep].tolist()]); moved={}
from mathutils import Vector
for n in GROUP['bay']+GROUP['cabin']+GROUP['service']+GROUP['wires']:
    if n in ('headliner','undertray','floor') or n.startswith(('brake_lines','fuel_pipe','vapor_pipe','wire_mirror','side_turn_bulb','mirror_bolts','wiper_nuts','front_bracket','rear_bracket','front_disc','side_locks','plate_light','front_pad','rear_pad','front_wheel','rear_wheel','front_shim','rear_shim','front_cal','rear_cal','front_ble','rear_ble')): continue
    o=bpy.data.objects[n]; mw=o.matrix_world; iv=mw.inverted()
    for v in o.data.vertices:
        w=mw@v.co; p=Vector((w.x,w.z,-w.y))                    # Blender to app units
        q,nn,_,d=whole.find_nearest(p,2.5)
        if q is None: continue
        t=(p-q).dot(nn)
        if t>-.32:
            p=p+nn*(-.32-t); moved[n]=max(moved.get(n,0),round(t+.32,2)); v.co=iv@Vector((p.x,-p.z,p.y))
print('moved in',moved)
for v in bpy.data.objects['inner_fenders'].data.vertices:                         # the inner fender stays above the wheel house
    x,y,z=v.co.x,v.co.z,-v.co.y; k=math.hypot((z+.4)/3.52,(y-3.1)/3.77)
    if abs(x)>5.4 and .3<k<1.05: v.co.z=3.1+(y-3.1)*1.05/k; v.co.y=.4-(z+.4)*1.05/k
for k,v in GROUP.items(): export(f'{OUT}/{k}.glb',v)
json.dump(GROUP,open(OUT+'/parts.json','w')); print({k:len(v) for k,v in GROUP.items()})
SHOW=dict(s=((9.5,8.6,13.5),(5.4,6.55,5),()),t=((-6,8.3,-37.5),(-5.4,7.1,-29.5),()),u=((2.2,11.3,-30.5),(0,9.4,-25),()),q=((8.5,8.2,14.5),(5,6,3),()),r=((-3,8.6,-41),(-2.5,6.6,-30),()),m=((9,-17,14),(0,3,-1),()),n=((10,-20,-34),(0,3,-20),()),o=((2,-30,-11.7),(0,3,-11.6),()),p=((5,8,16),(0,4.5,0),('front_bumper','hood','hood_pad','grille','grille_mesh','lower_grille','radiator','cooling_fans','condenser','radiator_support','front_fender','front_fender_r','headlight','headlight_r','lower_lip','undertray','coolant_tank','air_filter_box','fuse_box','battery','battery_cover','washer_tank','hood_latch','headlight_lens','headlight_lens_r','low_beam','low_beam_ring','low_beam_r','low_beam_ring_r','high_beam','high_beam_r','turn_signal','turn_signal_r','parking_light','parking_light_r','parking_light_ring','parking_light_ring_r','fog_blank','fog_blank_r','power_steering_cooler','hood_prop','ac_pipes')),i=((0,7,-60),(0,5,-28),()),j=((0,6,24),(0,4.5,6),()),k=((16,9,-3),(2,6,-14),('hardtop','headliner','door','door_glass','door_trim','roof_latch','quarter_glass')),a=((17,7.5,19),(0,4.7,-9),()),b=((20,11,-44),(0,5,-15),()),c=((52,6.5,-12),(0,5.4,-12),()),d=((0,8,38),(0,5,0),()),
 e=((0,24,9),(0,6,-.6),('hood','hood_pad')),f=((9,16,12),(0,6,-.5),('hood','hood_pad')),g=((.6,10.6,-17.6),(.3,7.2,-9),('hardtop','headliner','rear_window','roof_latch')),h=((9,20,-26),(0,5,-14),('hardtop','headliner','rear_window','roof_latch','sun_visor','sun_visor_r')))
want=os.environ.get('PICS','abcdefgh')
for n in want:
    e,l,off=SHOW[n]
    keepaway=[bpy.data.objects[o] for o in off if o in bpy.data.objects]; cols=[(o,o.users_collection[0]) for o in keepaway]
    for o,c in cols: c.objects.unlink(o)
    m.picture(f"{OUT}/{n}.png",eye=e,look=l)
    for o,c in cols: c.objects.link(o)
