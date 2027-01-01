"""Ends of hoses, pipes and wires of the engine bay, and the register of parts (6 s):
  ./b.sh model/check.py -- --sys air          your system against solids and every built system (d: only sets that touch it)
  ./b.sh model/check.py -- --all              whole bay
  ./b.sh model/check.py -- --solids           solids only
  options: --hide <part or object,...>  run test d for this set only     --max n  lines printed per test (default 60)
Tests
 b LOOSE    a line end (path end in work/sys_*.json) is not on or in a declared joint partner (clamps don't count), or a tube end touches nothing
 c REGISTER missing system tag, unknown line id, solid missing in spec/solids.json, line neither built nor in spec/left_out.json, joint of a part that does not exist
 d HIDDEN   with a removable set off, an exposed end is a flat blind cut or missing. Good = 'bore' material seen when you look into the end, or a fitting
Whether parts cut into each other and whether the joints fit: model/joints.py.
spec/open_ends.json: {"line_id end a|b": "reason"} for ends that are free on the car.
spec/left_out.json: {"line_id": "reason"} or [{"id","reason"}].  Exit code 1 on any FAIL."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
import glob,re,time
from collections import defaultdict
from mathutils.bvhtree import BVHTree
np.seterr(all='ignore')
GAP=.05;SEAT=.35
DIRS=[U((.93,.31,.21)),U((-.25,.95,.17)),U((.13,-.29,.95)),U((-.61,-.55,-.57)),U((.4,-.8,-.44))]

class Part:
    def __init__(s,o):
        me=o.data;s.name=o.name;s.sys=o.get('sys');s.line=o.get('line');s.role=o.get('role','line' if s.line else 'solid')
        ls=o.get('lines');s.lines=set(ls.split(',') if isinstance(ls,str) else list(ls) if ls is not None else [])|({s.line} if s.line else set())
        s.lines={i.strip() for i in s.lines}
        n=len(me.vertices);c=np.empty(n*3);me.vertices.foreach_get('co',c);M=np.array(o.matrix_world);s.v=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        me.calc_loop_triangles();k=len(me.loop_triangles);t=np.empty(k*3,int);me.loop_triangles.foreach_get('vertices',t);s.t=t.reshape(-1,3)
        pi=np.empty(k,int);me.loop_triangles.foreach_get('polygon_index',pi);mi=np.empty(len(me.polygons),int);me.polygons.foreach_get('material_index',mi)
        names=[(m.name.split('.')[0] if m else '') for m in me.materials] or [''];s.bore=np.array([x=='bore' for x in names])[np.minimum(mi,len(names)-1)][pi]
        s.poly=[tuple(p.vertices) for p in me.polygons if len(p.vertices)>=8]
        s.T=s.v[s.t];s.lo=s.v.min(0);s.hi=s.v.max(0);s.tlo=s.T.min(1);s.thi=s.T.max(1)
        s.bvh=BVHTree.FromPolygons(s.v.tolist(),s.t.tolist());s._isl=None
    def weld(s):
        """vertex -> welded id (rings that share a place are one)"""
        _,inv=np.unique(np.round(s.v,3),axis=0,return_inverse=True);return inv.reshape(-1)
    def islands(s):
        """connected pieces: island number per vertex"""
        if s._isl is None:
            w=s.weld();lab=np.arange(w.max()+1);e=w[np.concatenate([s.t[:,:2],s.t[:,1:]])]
            while 1:
                m=np.minimum(lab[e[:,0]],lab[e[:,1]]);new=lab.copy();np.minimum.at(new,e[:,0],m);np.minimum.at(new,e[:,1],m);new=new[new]
                if (new==lab).all():break
                lab=new
            s._isl=lab[w]
        return s._isl
    def inside(s,q,need=4):
        """winding along five rays; pieces of one object may overlap each other"""
        q=V(q);ok=0
        if any(q[k]<s.lo[k] or q[k]>s.hi[k] for k in range(3)):return False
        for i,d in enumerate(DIRS):
            w=0;c=q
            for _ in range(80):
                h,no,_,_=s.bvh.ray_cast(c,d)
                if h is None:break
                w+=1 if no.dot(d)>0 else -1;c=h+d*1e-4
            ok+=w!=0
            if ok+4-i<need:return False
        return True
    def dist(s,q,m=1e9):
        d=s.bvh.find_nearest(V(q),m)[3];return m if d is None else d

def seg_tri(P,Q,T):
    """true crossing points of segments P-Q with triangles T"""
    a,b,c=T[:,0],T[:,1],T[:,2];n=np.cross(b-a,c-a);nn=np.linalg.norm(n,axis=1);good=nn>1e-9;n=n/np.where(good,nn,1)[:,None]
    dp=((P-a)*n).sum(1);dq=((Q-a)*n).sum(1);cr=good&(dp*dq<0)&(np.minimum(abs(dp),abs(dq))>1e-5)
    x=P+(Q-P)*(dp/np.where(cr,dp-dq,1))[:,None]
    for u,w in((a,b),(b,c),(c,a)):cr&=(np.cross(w-u,x-u)*n).sum(1)>=-1e-7
    return x,cr
def crossings(A,B,pairs):
    """points where triangle pairs really cut each other, one per pair at the middle of the cut"""
    ia,ib=pairs[:,0],pairs[:,1];TA,TB=A.T[ia],B.T[ib];S=np.zeros((len(pairs),3));N=np.zeros(len(pairs))
    for X,Z in((TA,TB),(TB,TA)):
        for i in range(3):
            x,ok=seg_tri(X[:,i],X[:,(i+1)%3],Z);S[ok]+=x[ok];N+=ok
    k=N>0;return S[k]/N[k][:,None]
def dot(a,b):return (a*b).sum(-1)
def pt_tri(p,T):
    """closest points on triangles T to points p"""
    a,b,c=T[:,0],T[:,1],T[:,2];n=np.cross(b-a,c-a);nn=dot(n,n);n2=np.where(nn>1e-14,nn,1)[:,None];x=p-n*(dot(p-a,n)[:,None]/n2);ins=nn>1e-14
    for u,w in((a,b),(b,c),(c,a)):ins&=dot(np.cross(w-u,x-u),n)>=0
    best=np.where(ins,np.linalg.norm(p-x,axis=1),1e9)
    out=x.copy()
    for u,w in((a,b),(b,c),(c,a)):
        e=w-u;t=np.clip(dot(p-u,e)/np.maximum(dot(e,e),1e-14),0,1);y=u+e*t[:,None];d=np.linalg.norm(p-y,axis=1);m=(d<best)&~ins;out[m]=y[m];best=np.where(m,d,best)
    return best,out
def seg_seg(p1,q1,p2,q2):
    d1=q1-p1;d2=q2-p2;r=p1-p2;a=np.maximum(dot(d1,d1),1e-14);e=np.maximum(dot(d2,d2),1e-14);f=dot(d2,r);c=dot(d1,r);b=dot(d1,d2);den=a*e-b*b
    s=np.where(den>1e-12,np.clip((b*f-c*e)/np.where(den>1e-12,den,1),0,1),0);t=np.clip((b*s+f)/e,0,1);s=np.clip((b*t-c)/a,0,1)
    x=p1+d1*s[:,None];y=p2+d2*t[:,None];return np.linalg.norm(x-y,axis=1),(x+y)/2
def near_pairs(A,B,g):
    """triangle pairs whose boxes come within g, by sweep over blocks"""
    lo=np.maximum(A.lo,B.lo)-g;hi=np.minimum(A.hi,B.hi)+g
    if (lo>hi).any():return np.empty((0,2),int)
    ia=np.where(((A.tlo<=hi)&(A.thi>=lo)).all(1))[0];ib=np.where(((B.tlo<=hi)&(B.thi>=lo)).all(1))[0]
    if not len(ia) or not len(ib):return np.empty((0,2),int)
    out=[]
    # grid: put the smaller triangles in cells, look the others up block by block
    if len(ia)*len(ib)>4e6:
        ax=int(np.argmax(hi-lo));ed=np.linspace(lo[ax],hi[ax],min(200,2+len(ia)*len(ib)//2000000))
        for u,w in zip(ed,ed[1:]):
            ja=ia[(A.tlo[ia,ax]<=w+g)&(A.thi[ia,ax]>=u-g)];jb=ib[(B.tlo[ib,ax]<=w+g)&(B.thi[ib,ax]>=u-g)]
            out+=block(A,B,ja,jb,g)
    else:out=block(A,B,ia,ib,g)
    if not out:return np.empty((0,2),int)
    q=np.concatenate(out);n=len(B.t);k=np.unique(q[:,0]*n+q[:,1]);return np.stack([k//n,k%n],1)
def block(A,B,ia,ib,g):
    r=[]
    if not len(ib):return r
    for k in range(0,len(ia),max(1,3000000//len(ib))):
        j=ia[k:k+max(1,3000000//len(ib))];m=np.ones((len(j),len(ib)),bool)
        for x in range(3):m&=(A.tlo[j,x][:,None]<=B.thi[ib,x][None]+g)&(A.thi[j,x][:,None]>=B.tlo[ib,x][None]-g)
        p,q=np.nonzero(m)
        if len(p):r.append(np.stack([j[p],ib[q]],1))
    return r
def gaps(A,B,pairs,g):
    """places where two meshes come closer than g: (distance, point)"""
    D=[];X=[]
    for k in range(0,len(pairs),200000):
        TA,TB=A.T[pairs[k:k+200000,0]],B.T[pairs[k:k+200000,1]];best=np.full(len(TA),1e9);at=np.zeros((len(TA),3))
        def put(d,x):
            m=d<best;best[m]=d[m];at[m]=x[m]
        for i in range(3):
            d,x=pt_tri(TA[:,i],TB);put(d,x);d,x=pt_tri(TB[:,i],TA);put(d,x)
            for j in range(3):put(*seg_seg(TA[:,i],TA[:,(i+1)%3],TB[:,j],TB[:,(j+1)%3]))
        m=best<g;D.append(best[m]);X.append(at[m])
    return np.concatenate(D),np.concatenate(X)
def f3(p):return '(%.1f, %.1f, %.1f)'%tuple(p)
def across(d):
    """directions of size[0] and size[1] seen along d: the two car axes nearest to the plane, x before y before z"""
    d=V(d).normalized();k=max(range(3),key=lambda i:abs(d[i]));r=[]
    for i in range(3):
        if i==k:continue
        e=V([float(i==m) for m in range(3)]);e-=d*e.dot(d)
        if r:e-=r[0]*e.dot(r[0])
        r.append(e.normalized())
    return r
MARGIN=.5
REACH_=dict(face=.6,rest=.6,clamp=1.25,nipple=0,plug=2.6,thread=4,bore=5,weld=1)      # how far a part may go into the other along dir, cm ("sink" of the joint if that is more)
class Region:
    """where the two parts of joint i may touch: a round piece of hose for nipple and clamp, else a box round the contact places as wide as the joint. The same for an entry of allowed_contacts.json: a ball"""
    def __init__(s,i,ball=None):
        s.id=i;s.ball=ball
        if ball:s.a,s.b,s.p,s.r=ball['a'],ball['b'],np.array(ball['at'],float),ball['r'];return
        j=anchors.JOINTS[i];s.a,s.b=j['a'],j['b'];s.p=np.array(anchors.at(i));d=anchors.axis(i);z=j['size'];w,h=(z,z) if isinstance(z,(int,float)) else z
        s.M=np.array([*across(d),d]);t=j['type'];n=max(REACH_[t],j.get('sink',0)+.3)
        pads=np.array([list(q) for q in j.get('pads') or [(0,0,0)]],float)@s.M.T
        s.round=t in('nipple','clamp') and not j.get('pads')
        if s.round:
            s.r=max(w,h)/2*1.15+(.4 if t=='nipple' else .7);s.lo,s.hi=(-1.3 if s.a==s.b+'_fittings' else -.6,max(3.2,1.6*w)) if t=='nipple' else (-n,n)      # a joiner reaches into two pieces of its hose
        else:
            m=MARGIN if j.get('pads') else 1                                   # without contact places the size is the opening, the flange is wider
            s.lo=np.minimum(pads.min(0),[-w/2,-h/2,0])-[m,m,n];s.hi=np.maximum(pads.max(0),[w/2,h/2,0])+[m,m,n]
    def has(s,P,m=1e-6):
        """mask of the points that lie here, m cm more to every side"""
        q=np.asarray(P,float).reshape(-1,3)-s.p
        if s.ball:return (q**2).sum(1)<=(s.r+m)**2
        q=q@s.M.T
        if s.round:return (np.hypot(q[:,0],q[:,1])<=s.r+m)&(q[:,2]>=s.lo-m)&(q[:,2]<=s.hi+m)
        return ((q>=s.lo-m)&(q<=s.hi+m)).all(1)
class Joints:
    """the joints of the parts that are there, by pair"""
    def __init__(s,names,strict=False):
        s.by=defaultdict(list);s.bad=[];s.all=[]
        for i,j in anchors.JOINTS.items():
            if j['a']=='body' and not j.get('on') and not any(j['at']):continue      # the car axes
            miss=[n for n in(j['a'],j['b']) if n not in names]
            if not miss:s.all.append(Region(i))
            elif strict:s.bad.append((i,'names an object that does not exist: '+', '.join(miss)))
        f=ROOT+'/spec/allowed_contacts.json';s.free=[Region(None,c) for c in json.load(open(f))['contacts']] if os.path.exists(f) else []
        for r in s.all+s.free:s.by[frozenset((r.a,r.b))].append(r)
    def of(s,a,b):return s.by.get(frozenset((a,b)),[])
    def next(s,a):return {n for k in s.by if a in k for n in k if n!=a}

def touch(A,B):
    """do two parts meet anywhere"""
    if (A.lo>B.hi+GAP).any() or (B.lo>A.hi+GAP).any():return False
    if A.bvh.overlap(B.bvh):return True
    for P,Q in((A,B),(B,A)):
        for q in P.v[((P.v>=Q.lo-GAP)&(P.v<=Q.hi+GAP)).all(1)]:
            if Q.bvh.find_nearest(V(q),GAP)[0] is not None:return True
    return False
def swallowed(P,Z):
    """middles of the loose pieces of P that lie wholly inside Z, where no surface meets"""
    m=((P.v>=Z.lo)&(P.v<=Z.hi)).all(1);r=[]
    if not m.any():return r
    isl=P.islands();allin=np.ones(isl.max()+1,bool);np.logical_and.at(allin,isl,m);ids=np.unique(isl[m])
    for k in ids[allin[ids]]:
        q=P.v[isl==k]
        if np.ptp(q,axis=0).max()>=.02 and all(Z.inside(x) for x in q[np.linspace(0,len(q)-1,4).astype(int)]):r.append(q.mean(0))
    return r

def tube_ends(P):
    """[(kind, middle, direction out, radius, rim points)] of open mouths (bore faces) and flat caps on long round pieces"""
    out=[];w=P.weld()
    if P.bore.any():
        t=w[P.t];b=t[P.bore];lab={}
        def find(x):
            while lab.setdefault(x,x)!=x:lab[x]=lab[lab[x]];x=lab[x]
            return x
        for x,y,z in b.tolist():r=find(x);lab[find(y)]=r;lab[find(z)]=find(r)
        cnt=defaultdict(int)
        for tri in b.tolist():
            for i in range(3):cnt[tuple(sorted((tri[i],tri[(i+1)%3])))]+=1
        pos=np.zeros((w.max()+1,3));pos[w]=P.v;rim=defaultdict(set);al=defaultdict(set)
        for (x,y),n in cnt.items():
            al[find(x)]|={x,y}
            if n==1:rim[find(x)]|={x,y}
        for k,r in rim.items():
            R=pos[list(r)];c=R.mean(0);d=c-pos[list(al[k])].mean(0);n=np.linalg.norm(d)
            rr=np.linalg.norm(R-c,axis=1).max()
            ax=np.linalg.svd(R-c)[2][2]
            if np.abs((pos[list(al[k])]-c)@ax).max()<.05*rr:                            # flat floor of a port: looks out of the metal
                if rr<.5:continue                                                       # blind bolt hole
                d=np.array(P.bvh.find_nearest(V(c))[1]);n=1
            if n>1e-3:out.append(('open',c,d/n,rr,R))
    if P.poly:
        isl=P.islands()
        for f in P.poly:
            R=P.v[list(f)];c=R.mean(0);rr=np.linalg.norm(R-c,axis=1)
            if rr.min()<.9*rr.max() or rr.max()<.1:continue
            n=np.zeros(3)
            for i in range(len(R)):n+=np.cross(R[i]-c,R[(i+1)%len(R)]-c)
            n/=max(1e-9,np.linalg.norm(n));q=P.v[isl==isl[f[0]]]
            if np.linalg.norm(np.ptp(q,axis=0))<6*rr.max():continue        # a stub, disc or bolt head, not a tube
            bf=P.bvh.find_nearest(V(c))[2]
            if bf is not None and P.bore[bf]:continue                       # floor of an open bore
            out.append(('flat',c,n,rr.max(),R))
    return out
def rim_near(P,R,m):
    return sum(P.dist(x,m*1.01)<=m for x in R)/len(R)

def line_ends(parts,lines):
    """every path end of a built line: line id, end, point, direction out, own object, rim points of the mesh there"""
    own=defaultdict(list)
    for p in parts.values():
        if p.role=='line':
            for i in p.lines:own[i].append(p)
    r=[]
    for i,l in lines.items():
        if i not in own:continue
        p=[V(q) for q in l['path']]
        for e,(q,d) in enumerate(((p[0],U(p[0]-p[1])),(p[-1],U(p[-1]-p[-2])))):
            q=np.array(q);d=np.array(d);best=None
            for P in own[i]:
                x=P.v-q;ax=x@d;rad=np.linalg.norm(x-ax[:,None]*d,axis=1);m=(abs(ax)<.2+.12*l['od'])&(rad<l['od']*.85);R=P.v[m]
                if best is None or len(R)>len(best[1]):best=(P,R)
            r.append(dict(id=i,e='ab'[e],p=q,d=d,own=best[0],rim=best[1][np.linspace(0,len(best[1])-1,min(32,len(best[1]))).astype(int)] if len(best[1]) else best[1],l=l,seats=[]))
    return r
def test_b(parts,J,lines,want,mouths):
    f_=ROOT+'/spec/open_ends.json';free=json.load(open(f_)) if os.path.exists(f_) else {}   # ends that are really free
    fail=[];E=line_ends(parts,lines);paths={i:[V(q) for q in l['path']] for i,l in lines.items()}
    done={x['id'] for x in E}
    for P in parts.values():
        for i in P.lines-done:
            if want(P):done.add(i);fail.append(('LOOSE',i,P.name,(P.lo+P.hi)/2,0,"no object with role 'line' for this id, ends not checked"))
    for x in E:
        P=x['own'];chk=want(P);tag_=f"{x['id']} end {x['e']}"
        if len(x['rim'])<3:
            if chk:fail.append(('LOOSE',tag_,P.name,x['p'],0,'mesh does not reach the path end'))
            continue
        # branch of a one-piece part: this end is welded into another branch of the same object
        if len(P.lines)>1:
            for i in P.lines-{x['id']}:
                if i in paths:
                    sp=[np.array(q) for q in spline(paths[i],.3)]
                    if min(np.linalg.norm(s-x['p']) for s in sp)<lines[i]['od']/2+.3:x['welded']=True
            if x.get('welded'):continue
        if tag_ in free:continue
        why='no joint declared here'
        for j in J.all:
            if P.name not in(j.a,j.b):continue
            o=j.b if j.a==P.name else j.a
            if not j.has(x['p'],SEAT)[0]:continue
            Q=parts[o]
            if Q.role=='clamp':why='only a clamp here';continue
            if Q.dist(x['p'],SEAT*1.01)<=SEAT or Q.inside(x['p']) or rim_near(Q,x['rim'],SEAT)>=.4:x['seats'].append(o)
            else:why=f'joint partner {o} is not at the end (path end {Q.dist(x["p"]):.2f} cm away, {100*rim_near(Q,x["rim"],SEAT):.0f}% of the rim within {SEAT})'
        if x['seats'] and all(parts[o].role=='fitting' and x['id'] in parts[o].lines for o in x['seats']):
            # its own connector or nut must itself sit on something
            for o in x['seats']:
                if any(touch(parts[o],parts[n]) for n in J.next(o) if not(parts[n].lines&P.lines or parts[n].role=='clamp')):break
            else:
                if chk:fail.append(('LOOSE',tag_,x['seats'][0],x['p'],0,'its fitting touches no other part'))
        if chk and not x['seats']:fail.append(('LOOSE',tag_,P.name,x['p'],0,why))
    for P in parts.values():
        if not want(P) or (P.sys=='solids' and not mouths):continue
        for k,c,d,r,R in tube_ends(P):
            if P.name.startswith('fresh_air_duct') and k=='open' and d[1]<-.3:continue                 # its front mouth is really open
            if any(x['own'] is P and np.linalg.norm(x['p']-c)<max(1,x['l']['od']) for x in E):continue  # judged above
            if P.inside(c+d*.03,5):continue                                                            # ends inside another piece of the same part
            S=R[np.linspace(0,len(R)-1,min(12,len(R))).astype(int)];hit=False
            isl=P.islands();me_=isl[np.argmin(((P.v-c)**2).sum(1))]
            if k=='flat':
                h=P.bvh.ray_cast(V(c+d*1e-3),V(d),.1)[0]
                if h is not None:continue
            for Q in parts.values():
                if Q is P or (Q.lo>c+r+.4).any() or (Q.hi<c-r-.4).any():continue
                if rim_near(Q,S,SEAT)>=.25 or Q.dist(c,SEAT*1.01)<=SEAT or Q.inside(c):hit=True;break
            # a nipple tip in the hollow of the hose pushed over it: joint declared here and the two really touch
            for j in () if hit else J.all:
                if P.name not in(j.a,j.b):continue
                Q=parts[j.b if j.a==P.name else j.a]
                if j.has(c,SEAT)[0] and touch(P,Q):hit=True;break
                # a mouth set back in its own port: the other part closes the port further out
                if any(j.has(c+d*x,SEAT)[0] and rim_near(Q,S+d*x,SEAT)>=.5 for x in(1,2,3)):hit=True;break
            if P.name+' tube end' in free:continue
            if not hit:fail.append(('LOOSE',P.name,k+' tube end',c,0,f'radius {r:.2f} touches nothing'))
    return fail,E

def look(objs,start,d,far):
    """first thing seen from start along d: (part, 'bore'|'plain', distance)"""
    b=None
    for P in objs:
        h,_,i,t=P.bvh.ray_cast(V(start),V(d),far)
        if h is not None and (b is None or t<b[2]):b=(P,'bore' if P.bore[i] else 'plain',t)
    return b
def test_d(parts,J,E,sets,want):
    fail=[];info=[]
    for name,S in sets.items():
        exp=[]
        for x in E:
            P=x['own'];p,d,od=x['p'],x['d'],x['l']['od']
            if x.get('welded') or not x['seats']:continue
            tag_=f"{x['id']} end {x['e']}"
            if P.name in S:                                       # line gone: look at what it was pushed onto
                for o in x['seats']:
                    Q=parts[o]
                    if o in S or not(want(P) or want(Q)):continue
                    if Q.role=='fitting':exp.append((o,'fitting'));continue
                    b=max(1.5*od,3);h=look([Q],p-d*b,d,b+3*od+1)
                    r='missing' if h is None else 'open' if h[1]=='bore' else 'flat blind cut';exp.append((o,r))
                    if r!='open':fail.append(('HIDDEN '+name,o,f'was joined to {tag_}',p,0,r))
            elif any(o in S for o in x['seats']) and want(P):    # partner gone: look at the line's own end
                rest=[parts[o] for o in x['seats'] if o not in S]
                if any(q.role=='fitting' for q in rest):exp.append((tag_,'fitting'));continue
                if rest:continue
                b=1+od;h=look([P],p+d*b,-d,b+3*od+1);r='missing' if h is None else 'open' if h[1]=='bore' else 'flat blind cut';exp.append((tag_,r))
                if r!='open':fail.append(('HIDDEN '+name,tag_,'own end',p,0,r))
        if exp:info.append(f'  {name}: '+', '.join(f'{o} ({r})' for o,r in dict.fromkeys(exp)))
    return fail,info
def removable(parts):
    """sets from the app: every part on its own, and every 'removes' list"""
    APP=next((d for d in(os.environ.get('APP'),ROOT+'/app',ROOT+'/../../cars/'+os.path.basename(ROOT)) if d and os.path.exists(d+'/data/parts.js')),None)     # the car's folder in the app: APP=folder, or the one in this repo
    if not APP:print('WARN no app found, hidden sets not checked');return {},[],[]
    import subprocess,tempfile
    f=tempfile.mkdtemp();js=lambda x,o:(subprocess.run(['node',ROOT+'/model/'+x,os.path.abspath(APP),f+o],check=True),json.load(open(f+o)))[1]
    app={k:p for k,p in js('dump.mjs','/p.json').items() if not p.get('file')};nodes={k:p['nodes'] for k,p in app.items()};sets={k:set(v) for k,v in nodes.items()};of={}
    for k,p in app.items():
        for n in p['nodes']:
            if not p.get('hidden') or n not in of:of[n]=k
    for r in js('steps.mjs','/s.json'):
        for t in r['steps']:
            k=list(dict.fromkeys(of[n] for n in t['removes'] if n in of))
            if len(k)>1:sets['+'.join(k)]=set().union(*(nodes[x] for x in k))
    return {k:v&set(parts) for k,v in sets.items() if v&set(parts)},sorted({n for v in nodes.values() for n in v}-set(parts)),[]

def fill(parts,lines,reg):
    """ids carried in o['lines'] that the system file left out: take them from the register"""
    for P in parts.values():
        for i in P.lines:
            if i not in lines and reg and i in reg:lines[i]=reg[i]
def run(objs,lines,sysname=None,solids_only=False,strict=False,sets=None,mx=60,reg=None,solids=None,left=None,bad=()):
    """returns {test: [failures]}; prints the report"""
    t0=time.time();parts={o.name:Part(o) for o in objs};fill(parts,lines,reg);J=Joints(parts,strict)
    mine=(lambda P:P.sys==sysname) if sysname else (lambda P:True)
    B,E=test_b(parts,J,lines,mine,solids_only is False and sysname is None and strict)
    D,info=test_d(parts,J,E,sets or {},mine)
    C=[('REGISTER',b,'','',0,'') for b in bad]+[('REGISTER',i,'','',0,x) for i,x in J.bad]
    for P in parts.values():
        if not mine(P):continue
        if not P.sys:C.append(('REGISTER',P.name,'','',0,'no system tag'))
        if P.sys=='solids':
            if solids is not None and P.name not in solids:C.append(('REGISTER',P.name,'','',0,'not in spec/solids.json'))
        elif reg is not None:
            bad=[i for i in P.lines if i not in reg]
            if not P.lines or bad:C.append(('REGISTER',P.name,'','',0,'line id unknown: '+(', '.join(bad) or 'none')))
    if left is not None:
        built={i for P in parts.values() for i in P.lines}
        for i in reg:
            if i not in built and not str(left.get(i) or '').strip():C.append(('REGISTER',i,'','',0,'line is neither built nor in spec/left_out.json with a reason'))
    nm=sum(map(mine,parts.values()))
    nb=sum(1 for x in E if mine(x['own']))
    R={'b line ends':(B,nb-len([f for f in B if ' end ' in f[1]])),'c register':(C,nm-len({f[1] for f in C}&set(parts))),'d hidden sets':(D,len(sets or {})-len({f[0] for f in D}))}
    for k,(F,_) in R.items():
        F.sort(key=lambda f:-abs(f[4]) if f[0]!='TOUCH' else 1)
        for f in F[:mx]:print('FAIL',f[0],'|',f[1],'|',f[2],'| at',f3(f[3]) if len(f[3]) else '-','|',f[5])
        if len(F)>mx:print(f'  ... {len(F)-mx} more in test {k}')
    if info:print('Ends that show when a set is off:');print('\n'.join(info))
    print('--',len(parts),'objects,',nb,'line ends,',len(J.all),'joints,','%.1f s'%(time.time()-t0))
    for k,(F,ok) in R.items():print(f'{k}: PASS {ok} / FAIL {len(F)}')
    return {k[0]:F for k,(F,_) in R.items()}

def main():
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    val=lambda k,d=None:a[a.index(k)+1] if k in a else d
    sysname=val('--sys');only='--solids' in a
    if not(sysname or only or '--all' in a):raise SystemExit('use --sys <name>, --all or --solids')
    if sysname and not os.path.exists(f'{WORK}/sys_{sysname}.blend'):raise SystemExit(f'work/sys_{sysname}.blend is not built yet')
    objs=load([] if only else SYSTEMS);have=[s for s in SYSTEMS if os.path.exists(f'{WORK}/sys_{s}.blend')] if not only else [];lines={};reg=dict(REG);missing=[]
    for s in have:
        try:q=json.load(open(f'{WORK}/sys_{s}.json'))
        except FileNotFoundError:missing.append(f'work/sys_{s}.json is missing');continue
        for l in q:lines[l['id']]=l;reg[l['id']]=l
    full='--all' in a and len(have)==len(SYSTEMS);names={o.name for o in objs}
    rd=lambda f:json.load(open(ROOT+'/spec/'+f)) if os.path.exists(ROOT+'/spec/'+f) else {}
    lo=rd('left_out.json');lo={x['id']:x.get('reason') or x.get('why') for x in lo} if isinstance(lo,list) else lo
    sets,gone,unk=removable(names) if not only else ({},[],[])
    if val('--hide'):
        h=val('--hide').split(',');sets={'+'.join(h):set().union(*(sets.get(x,{x}) for x in h))&names}
    if '--all' in a and gone:print('WARN app/data/parts.js names objects that are not built:',', '.join(gone))
    if unk:print('WARN procedures.js removes unknown parts:',', '.join(unk))
    r=run(objs,lines,sysname,only,full,sets,int(val('--max',60)),reg,rd('solids.json'),lo if '--all' in a else None,missing)
    sys.stdout.flush();os._exit(1 if any(r.values()) else 0)
if __name__=='__main__':main()
