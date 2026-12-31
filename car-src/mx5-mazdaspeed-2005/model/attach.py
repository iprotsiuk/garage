"""Proves that nothing floats: every loose piece of every part hangs on the body through joints that hold.
  ./b.sh model/attach.py                                   the engine bay (20 s)
  ./b.sh model/attach.py -- --add FOLDER [--add FOLDER]    with jobs that aren't merged yet: FOLDER has anchors.json and x_<key>.blend
  ./b.sh model/attach.py -- --with FILE.blend              objects in FILE replace the ones with the same name (a new version of a part)
  --only WORD   prints only lines with that word           --json OUT
  IN PIECES    a part is several pieces that don't touch each other. Only a set, fasteners or something soft may be (kinds.json)
  NO SEAT      two parts that should be mounted on each other don't meet, or a pin, lever or plug sits beside its opening (cm)
  JOINT OFF    the two parts do meet, but at another place than the joint says
  FLOATS       no chain of holding joints from this piece to the body. Joints are read from the graph (model/graph.py). A joint counts where both parts
               really meet at its place. `rests` holds nothing. Hoses and wires hold nothing but other hoses, wires, clamps and what spec/allowed_contacts.json lists under `hangs`
  POKES IN     at a face or rest joint one part goes into the other (depth in cm). Poking in is no contact: the two faces have to meet
  NOT HELD     the part touches its neighbour, but no joint has fasteners, a weld or a clip of its own
  waiting      the neighbour isn't built yet. No failure
Exit code 1 on any failure. joints.py checks place, size and direction of each joint; this checks what the joints add up to."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from check import *
import graph,glob
from joints import ray,axes,open_file
NEAR=dict(nipple=.4,clamp=.3,bore=.2,plug=.2,thread=.2);LINK=.05;DEEP=.15;MIN=.35       # contact at a joint (.13 for the types not named), contact inside a part, deepest allowed at a face, pieces smaller than MIN are ignored (lettering)
def hidden(q,t):
    n=0
    for d in DIRS[:3]:
        w=0;c=V(q)
        for _ in range(60):
            h,no,_,_=t.ray_cast(c,d)
            if h is None:break
            w+=1 if no.dot(d)>0 else -1;c=h+d*1e-4
        n+=w>0
    return n>1
def apart(p,i):
    """gap from piece i of a part to the rest of it"""
    v=p.v[np.unique(p.t[p.g==i])];o=np.unique(p.t[p.g!=i]);m=np.zeros(len(p.v),int);m[o]=np.arange(len(o));t=BVHTree.FromPolygons(p.v[o].tolist(),m[p.t[p.g!=i]].tolist())
    return min(t.find_nearest(V(q))[3] for q in v[::max(1,len(v)//400)])
def pieces(p):
    """a part as loose pieces that touch: [group number per triangle], groups"""
    isl=p.islands();_,l=np.unique(isl,return_inverse=True);l=l.ravel();k=l.max()+1;tl=l[p.t[:,0]];n=np.arange(k)
    used=np.unique(tl)
    if len(used)==1:return np.zeros(len(tl),int),1
    T=[None]*k;lo=np.full((k,3),9e9);hi=-lo
    for i in used:
        t=p.t[tl==i];v=np.unique(t);lo[i]=p.v[v].min(0);hi[i]=p.v[v].max(0);m=np.zeros(len(p.v),int);m[v]=np.arange(len(v));T[i]=(p.v[v],BVHTree.FromPolygons(p.v[v].tolist(),m[t].tolist()))
    par=list(range(k))
    def fd(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    for a in used:
        for b in used[used>a]:
            if fd(a)==fd(b) or (lo[a]>hi[b]+LINK).any() or (lo[b]>hi[a]+LINK).any():continue
            if T[a][1].overlap(T[b][1]) or any(T[y][1].find_nearest(V(q),LINK)[0] is not None for x,y in((a,b),(b,a)) for q in T[x][0][((T[x][0]>=lo[y]-LINK)&(T[x][0]<=hi[y]+LINK)).all(1)][:3000]):par[fd(a)]=fd(b)
    for a in used:                                                   # wholly inside another piece: nothing to see
        for b in used:
            if a!=b and fd(a)!=fd(b) and (lo[a]>=lo[b]).all() and (hi[a]<=hi[b]).all() and hidden(T[a][0][0],T[b][1]):par[fd(a)]=fd(b)
    root={};g=np.array([root.setdefault(fd(i),len(root)) if i in set(used) else -1 for i in range(k)])
    big={x for x in range(len(root)) if max((np.ptp(np.concatenate([p.v[np.unique(p.t[tl==i])] for i in used if g[i]==x]),0)))>=MIN}
    # a piece buried in another one of the same part isn't seen
    mp={x:i for i,x in enumerate(sorted(big))} or {0:0};g=np.array([mp.get(x,-1) for x in g]);return g[tl],len(mp)
def spots(j):
    """the places where a joint is checked: its middle, its pads and its bolts"""
    p=np.array(j['pos']);L=[p+np.array(q) for q in j.get('pads',[])]+[p+np.array(q if len(q)==3 else (0,*q)) for q in j.get('bolts',[])]
    w=j['size'];w=(w if isinstance(w,(int,float)) else max(w))/2
    if not L:
        d=np.array(j['dir'],float);d/=np.linalg.norm(d);u=np.cross(d,(1,0,0) if abs(d[0])<.9 else (0,1,0));u/=np.linalg.norm(u);v=np.cross(d,u)
        s=j['size'];a,b=(s,s) if isinstance(s,(int,float)) else s;L=[p]+[p+(u*math.cos(t)+v*math.sin(t))*r for t in np.arange(12)*math.pi/6 for r in(min(a,b)/2,max(a,b)/2)]
    return L,w
def meet(A,B,j,near=.13):
    """{(piece of A, piece of B)} that touch at the joint"""
    S=set();L,w=spots(j);r=min(1.5,max(.35,w*.6)) if not j.get('pads') else .5
    for q in L:
        for X,Y,f in((A,B,0),(B,A,1)):
            for h in sorted(X.bvh.find_nearest_range(V(q),r),key=lambda h:h[3])[:150]:
                c,no,i,d=h;k=Y.bvh.find_nearest(c,near)
                if k[0] is None:continue
                a,b=X.g[i],Y.g[k[2]]
                if a>=0 and b>=0:S.add((b,a) if f else (a,b))
    if not S:                                                        # one surface wholly inside the other: a pin, a pipe in its hose, a plug
        for q in L[:14]:
            for X,Y,f in((A,B,0),(B,A,1)):
                h=X.bvh.find_nearest(V(q),r)
                if h[0] is not None and X.g[h[2]]>=0 and Y.inside(h[0]):
                    k=Y.bvh.find_nearest(h[0]);S.add((Y.g[k[2]],X.g[h[2]]) if f else (X.g[h[2]],Y.g[k[2]]))
    return {s for s in S if min(s)>=0}
def deep(A,B,j):
    """how far one part goes into the other round a joint, measured from its surface"""
    L,w=spots(j);best=0;who='';lo=np.min(L,0)-w-.8;hi=np.max(L,0)+w+.8
    for X,Y in((A,B),(B,A)):
        a=np.maximum(lo,Y.lo);b=np.minimum(hi,Y.hi);v=X.v[((X.v>=a)&(X.v<=b)).all(1)]
        if not len(v):continue
        v=np.unique(np.round(v,2),axis=0);v=v[np.linspace(0,len(v)-1,min(len(v),1200)).astype(int)];d=np.array([Y.dist(q) for q in v]);o=np.argsort(-d)
        n=0
        for i in o:
            if d[i]<=max(best,DEEP):break
            n+=1
            if n>400:break
            if Y.inside(v[i]):best=float(d[i]);who=X.name;break
    return best,who
def seat_gap(A,B):
    """distance between two parts, cm"""
    P,Q=(A,B) if len(A.v)<len(B.v) else (B,A);v=P.v[np.linspace(0,len(P.v)-1,min(len(P.v),2500)).astype(int)]
    m=min(Q.dist(q) for q in v);o=np.argsort(((Q.v-np.clip(Q.v,P.lo,P.hi))**2).sum(1))[:1500];return float(min(m,*(P.dist(Q.v[k]) for k in o)))
def middle(P,o,u,v,r,solid,box=None):
    """middle of the opening (solid=False) or of the pin (True) of P around o, across u and v; None where there is none of about radius r"""
    if P.inside(o)!=solid:return None
    n=24;L=[(t*math.cos(q),t*math.sin(q)) for q in np.arange(n)*2*math.pi/n+.01 for t in [ray(P,o,u*math.cos(q)+v*math.sin(q),r*1.6)] if t is not None]
    if len(L)<n*.8:return None
    L=np.array(L);z=np.ptp(L,0)
    if box is not None:ok=(z>=.7*box).all() and (z<=1.35*box).all()     # not round: width and height both have to be the joint's, or it is another edge
    else:ok=(.9 if solid else 1.2)*r<=z.max()<=2.8*r
    return (L.min(0)+L.max(0))/2 if ok else None
def off_axis(A,B,j):
    """how far the pin of one part sits beside the opening of the other, or None: both are cut at the same depth, the best of several depths counts"""
    w=j['size'];w=[w] if isinstance(w,(int,float)) else w
    if max(w)>3*min(w):return None                                   # a slot or a strip has no axis
    p=V(j['pos']);d=V(j['dir']).normalized();u,v=axes(d);r=max(max(w)/2,.3);box=np.array(w,float) if len(w)==2 and max(w)>1.05*min(w) else None;D=(0,.15,-.15,.4,-.4,.8,-.8,1.4,-1.4)
    def pin(I,x,h):
        """from the middle of the opening to the middle of the pin at depth x; looks around the opening too when the pin isn't in its middle"""
        c=p+d*x+u*float(h[0])+v*float(h[1])
        for t in(.45,.7,1):                                          # a ring is measured by its own opening
            i=middle(I,c,u,v,r*t,False,None if box is None else box*t)
            if i is not None:return float(np.hypot(*i))
        F=[]
        for k in range(1 if I.inside(c) else 17):
            m=np.zeros(2) if k==0 else r*(.7 if k<9 else 1.3)*np.array([math.cos(k*math.pi/4),math.sin(k*math.pi/4)]);i=middle(I,c+u*float(m[0])+v*float(m[1]),u,v,r,True,box)
            if i is not None:F.append(i+m)
        if F and np.ptp(F,0).max()<.5:return float(np.hypot(*F[0]))          # found on two sides of the opening: it goes around it, nothing to measure
    H=[(I,x,h) for O,I in((A,B),(B,A)) for x in D for h in [middle(O,p+d*x,u,v,r,False,box)] if h is not None]
    G=[g for I,x,h in H for g in [pin(I,x,h)] if g is not None]
    if not H and j['type']=='bore':G=[g for x in D for g in [pin(B,x,(0,0))] if g is not None]      # no opening in the model: the joint itself says where the pin goes
    return min(G) if G else None
def main():
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];t0=time.time();add,rest=graph.args(a);val=lambda k:rest[rest.index(k)+1] if k in rest else None
    use={o.name:o for o in load()}
    for f in [f for d in [ROOT+'/jobs/'+x for x in sorted(os.listdir(ROOT+'/jobs'))]*(not val('--with')) +add for f in glob.glob(d+'/x_*.blend')]+([val('--with')] if val('--with') else []):
        for k,o in open_file(f).items():
            for q in('sys','line','role'):
                if k in use and q in use[k]:o[q]=use[k][q]
            use[k]=o
            if o.name not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(o)     # or it has no place yet
    bpy.context.view_layer.update();c=graph.Car(add,use)
    need={x for i,j in c.J.items() for x in(j['a'],j['b'])};P={}
    for k,o in use.items():
        if re.search(r'_off(_r)?$',k):continue                        # a loose copy of a part, shown in the hand
        p=Part(o);p.name=k;p.g,p.k=pieces(p);P[k]=p
    F=[];wait=[]
    soft={k for k in P if c.soft(k)}
    hangs=set(json.load(open(ROOT+'/spec/allowed_contacts.json'))['hangs'])
    for k,p in sorted(P.items()):
        if p.k>1 and not c.is_set(k) and k not in soft:
            L=[(apart(p,i),p.v[np.unique(p.t[p.g==i])]) for i in range(p.k)];F.append(('IN PIECES',k,max(x for x,_ in L),f"{p.k} pieces that don't touch, the gap is the largest between them: "+'; '.join(f'{f3(v.min(0))} to {f3(v.max(0))}' for _,v in L[:5])))
    E=defaultdict(set);why=defaultdict(list);up=set()
    for i,j in c.J.items():
        x,y=j['a'],j['b']
        if x=='body' and y=='engine_block' and not any(j['at']):continue                     # the car axes themselves
        miss=[k for k in(x,y) if k not in P]
        if miss:
            wait.append((i,miss));up|={(k,n) for k in(x,y) if k in P for n in range(P[k].k)};continue
        if j.get('mirror') and any(not k.endswith(('_r','_right')) and P[k].lo[0]>0 for k in(x,y)):continue       # a part that the car has on the driver's side only
        stiff=c.holds(i) and not any(c.fastener(k) or k in soft or P[k].role in('line','clamp') for k in(x,y));shown=stiff and not any(P[k].role=='fitting' for k in(x,y))
        if (P[x].lo>P[y].hi+2).any() or (P[y].lo>P[x].hi+2).any():
            why[x].append(i+' (apart)');why[y].append(i+' (apart)')
            if shown:F.append(('NO SEAT',i,seat_gap(P[x],P[y]),f'{y} stands beside {x}, they should meet at {f3(j["pos"])}'))
            continue
        m=meet(P[x],P[y],j,NEAR.get(c.type(i),.13))
        if c.type(i) in('face','rest'):
            d,who=deep(P[x],P[y],j)
            if d>DEEP:F.append(('POKES IN',i,d,f'{who} goes {d:.2f} into {y if who==x else x}'))
        if not c.holds(i):why[y].append(i+' (only rests)');continue
        if shown and not m:
            g=seat_gap(P[x],P[y]);F.append(('NO SEAT',i,g,f'{y} stands beside {x}, they should meet at {f3(j["pos"])}') if g>.13 else ('JOINT OFF',i,max(P[k].dist(V(j['pos'])) for k in(x,y)),f'{x} and {y} meet, but not where the joint says, {f3(j["pos"])}'))
        elif shown and c.type(i) in('bore','plug') or stiff and m and c.type(i)=='bore':      # what sits in a bore is looked at on the fittings of a line too, such as an injector
            g=off_axis(P[x],P[y],j)
            if g is not None and g>.3:F.append(('NO SEAT',i,g,f'{y} sits beside the opening of {x} at {f3(j["pos"])}'))
        if not m:why[x].append(i+' (no contact)');why[y].append(i+' (no contact)')
        for s,t in m:E[x,s].add((y,t));E[y,t].add((x,s))
    def touch(x,i,y):
        """pieces of y that piece i of x touches anywhere"""
        v=P[x].v[np.unique(P[x].t[P[x].g==i])];v=v[((v>=P[y].lo-.13)&(v<=P[y].hi+.13)).all(1)];S=set()
        for q in v[np.linspace(0,len(v)-1,min(len(v),400)).astype(int)] if len(v) else []:
            h=P[y].bvh.find_nearest(V(q),.13)
            if h[0] is None and P[y].inside(q):h=P[y].bvh.find_nearest(V(q))
            if h[0] is not None and P[y].g[h[2]]>=0:S.add((y,int(P[y].g[h[2]])))
        return S
    for k,p in P.items():                                            # one joint is enough for a whole set, but each piece of it has to touch a part the set is joined to. A line holds its own fittings
        own=k[:-9] if k.endswith('_fittings') and k[:-9] in P else None;N={x for x in c.next(k) if x in P and any(c.holds(i) for i in c.of[k] if c.other(i,k)==x)}|({own} if own else set())
        if not c.is_set(k):continue
        for i in range(p.k):
            if any(m[0]!=own for m in E[k,i]):continue
            for y in N:
                for m in touch(k,i,y):E[k,i].add(m);E[m].add((k,i))
    if 'body' in P:
        b=P['body'];up.add(('body',max(range(b.k),key=lambda i:(b.g==i).sum())))
    st=list(up)
    while st:
        k=st.pop()
        for m in E[k]:
            if m in up or k[0] in soft and m[0] not in soft and m[0] not in hangs and k[0]!=m[0]+'_fittings':continue
            up.add(m);st.append(m)
    # what floats, one line for everything that hangs together: the joint that fails is the one that would tie it to the car
    lost={(k,i) for k,p in P.items() for i in range(p.k)}-up;seen=set();told=set()
    for s_ in sorted(lost):
        if s_ in seen:continue
        g=[s_];seen.add(s_)
        for k in g:
            for m in E[k]:
                if m in lost and m not in seen:seen.add(m);g.append(m)
        if len(g)==1 and s_[0] in told:continue
        told|={k for k,_ in g}
        if len(g)==1:g=[(s_[0],i) for i in range(P[s_[0]].k) if (s_[0],i) in lost and not any(m in lost for m in E[s_[0],i])]
        v=np.concatenate([P[k].v[np.unique(P[k].t[P[k].g==i])] for k,i in g]);names=sorted({k for k,_ in g},key=lambda k:-np.ptp(P[k].v,0).max());k=names[0];n=sum(1 for q,_ in g if q==k)
        bad=[w for q in names for w in why[q] if any(x not in names or P[x].k>1 for x in(c.J[w.split(' (')[0]]['a'],c.J[w.split(' (')[0]]['b']))];soft_on=sorted({m[0] for q in g for m in E[q] if m in up})
        F.append(('FLOATS',k,len(names),(f'{n} of its {P[k].k} pieces ' if n<P[k].k else '')+(f'and {len(names)-1} parts on it ('+', '.join(names[1:5])+(' ...' if len(names)>5 else '')+') ' if len(names)>1 else '')+f'at {f3((v.min(0)+v.max(0))/2)}. '+('failing joints: '+', '.join(sorted(set(bad))[:5]) if bad else 'no joint to the rest of the car')+(f'. Only held by {", ".join(soft_on[:3])}' if soft_on else '')))
    for k,p in sorted(P.items()):                                    # solid parts, looked at one by one
        L=[i for i in c.of[k] if c.J[i]['b']==k and k!='engine_block']
        if L and k not in soft and p.role=='solid' and not any(c.by(i)[0] not in(None,'rests') for i in L):F.append(('NOT HELD',k,0,f'no joint says what holds it (`by`): {", ".join(L[:4])}'))
    worst={}                                                         # one line for two parts, the joint with the largest gap
    for f in F:
        if f[0]=='NO SEAT':
            k=c.J[f[1]]['a'],c.J[f[1]]['b']
            if k not in worst or f[2]>worst[k][2]:worst[k]=f
    F=sorted(worst.values(),key=lambda f:-f[2])+[f for f in F if f[0]!='NO SEAT']
    w=val('--only')
    for f in F:
        if not w or any(w in str(x) for x in f):print(f'{f[0]} | {f[1]} | {f[2]:.2f} | {f[3]}')
    q=sorted({m for _,L in wait for m in L});print('waiting for:',', '.join(q) or 'nothing')
    if val('--json'):json.dump(dict(fail=[list(map(str,f)) for f in F],waiting=wait),open(val('--json'),'w'),indent=0)
    print('--',len(P),'parts,',', '.join(f'{k} {sum(f[0]==k for f in F)}' for k in('NO SEAT','IN PIECES','FLOATS','JOINT OFF','POKES IN','NOT HELD')),f'| {len(wait)} joints waiting | {time.time()-t0:.0f} s');sys.stdout.flush();os._exit(bool(F))
if __name__=='__main__':main()
