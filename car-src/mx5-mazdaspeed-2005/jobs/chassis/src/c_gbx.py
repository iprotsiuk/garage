"""6-speed manual gearbox at its real length. The front (bellhousing, first case section, its joint flange with bolts) is the finished bay part, polygon for polygon;
behind it everything is new: ribbed second case section, joint flange, extension housing with cover, shift lever turret, power plant frame pads, bracket bosses, bore for the propeller shaft.
Shapes: manual 535976730, 533696253, 528587353, 533794967; photo ref/ppf.jpg. Positions: hardpoints.py (GBX, PPF)."""
from ch import *
import json
from csg import *
mats=MATS;col=bpy.context.scene.collection;C=m.CrossSection
mat('gbx_mach',(186,185,180),.33,.85,'cast',.06,uvs=.4);mat('gbx_brass',(168,140,84),.36,.85);mat('gbx_plug',(34,35,37),.5)
G,P=hp.GBX,hp.PPF
CX,YE,CZ=G['tail'];BR=G['bore_r'];TX,TY,TZ=G['turret'];TR=2.4                       # shaft axis, end face, bore, turret
GX,GY,(GL,GH)=P['gb_x'],P['gb_y'],P['gb_z'];RB=P['bolt']/2;BB=[(-2.6,GY[1]+8.4),(1.3,GY[1]+8.4)];ZB=-51.6     # bracket bosses: same formula as c_ppf.py
YC=74.95                                                                          # cut through the old mesh just behind its bolt heads
YF0,YJ,YF1=88.6,90.1,91.6                                                         # second joint flange: front face, parting line, rear face
# ================================================================ distance functions of the two housings
ip=np.interp
def ocd(q,ys,hx,hz,hc,k=1.1):
    """distance to a rounded octagon around the shaft axis whose half width, half height and half diagonal change along y"""
    X=np.abs(q[:,0]-CX);Z_=np.abs(q[:,2]-CZ);y=q[:,1];sm=lambda a,b:np.maximum(a,b)+np.maximum(k-np.abs(a-b),0)**2/(4*k)
    return sm(sm(X-ip(y,ys,hx),Z_-ip(y,ys,hz)),(X+Z_)*.7071-ip(y,ys,hc))
def octpts(y,ys,hx,hz,hc,off=0,n=28):
    """points of that outline at y"""
    a=np.linspace(0,2*np.pi,241);d=np.c_[np.cos(a),np.sin(a)*0,np.sin(a)];lo,hi=np.zeros(241),np.full(241,14.)
    for _ in range(26):
        md=(lo+hi)/2;f=ocd(d*md[:,None]+(CX,y,CZ),ys,hx,hz,hc)-off;lo,hi=np.where(f<0,md,lo),np.where(f<0,hi,md)
    p=d*lo[:,None]+(CX,y,CZ);c=C([p[:-1][:,[0,2]].tolist()]).simplify(.03);q=np.array(c.to_polygons()[0]);return q
def f_loop(p,y,r):p=[(a,y,b) for a,b in p];return f_chain(p+p[:1],r)
def f_ring(R,y,r):
    return lambda q:np.hypot(np.hypot(q[:,0]-CX,q[:,2]-CZ)-R,q[:,1]-y)-r
def slab(f,y0,y1):return lambda q:np.maximum(f(q),np.maximum(y0-q[:,1],q[:,1]-y1))
def f_rad(ys,rs):
    """round housing, radius along y"""
    return lambda q:(np.hypot(q[:,0]-CX,q[:,2]-CZ)-ip(q[:,1],ys,rs))*.985
pol=lambda deg,r,y:(CX+r*math.cos(math.radians(deg)),y,CZ+r*math.sin(math.radians(deg)))
def thin(g,n):
    """quadric reduction of a cast body to about n triangles: fewer on flats, more in the fillets"""
    r=g.to_mesh64();me=bpy.data.meshes.new('t');me.from_pydata(np.array(r.vert_properties)[:,:3].tolist(),[],np.array(r.tri_verts).tolist());ob=bpy.data.objects.new('t',me);col.objects.link(ob)
    d=ob.modifiers.new('d','DECIMATE');d.ratio=n/g.num_tri();d.use_collapse_triangulate=True;ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());w=bpy.data.meshes.new_from_object(ev);ob.data=w
    s=solid(ob);bpy.data.objects.remove(ob);print('thinned',g.num_tri(),'->',s.num_tri(),'volume',round(g.volume(),1),round(s.volume(),1));return max(s.decompose(),key=lambda q:q.volume())
# ================================================================ second case section
KY=(74.3,89.0);K=(KY,(6.62,6.15),(7.05,6.3),(8.35,7.5))
kr=lambda deg,y,off:(lambda d:next(np.array((CX+d[0]*r,y,CZ+d[1]*r)) for r in np.arange(4,11,.02) if ocd(np.array([(CX+d[0]*r,y,CZ+d[1]*r)]),*K)[0]>off))((math.cos(math.radians(deg)),math.sin(math.radians(deg))))
it=[(slab(lambda q:ocd(q,*K),KY[0],YF0+.6),1)]
for y in(78.2,81.7,85.2):it.append((f_loop(octpts(y,*K,off=.05).tolist(),y,.27),.16))
for a in(-14,17,39,52,72,108,128,141,163,197,219,232,252,288,308,321):it.append((f_chain([kr(a,75.2,.05),kr(a,YF0+.3,.05)],.25),.16))
# driver's side: pocketed window with a frame round it (manual 533696253), below it a level ledge along the case
w0,w1=kr(6,79,0)[0],kr(6,87,0)[0]
it+=[(f_prism([(79.0,-47.6),(87.0,-47.6),(87.0,-42.9),(79.0,-42.9)],1.4,(w1-1.05,0,0),(1,0,0),(0,1,0),.35),.35),(f_prism([(79.7,-46.95),(86.3,-46.95),(86.3,-43.55),(79.7,-43.55)],1.4,(w1-.28,0,0),(1,0,0),(0,1,0),.3),-.25),(f_chain([(w1-.2,83.2,-47.2),(w1-.2,83.2,-43.2)],.27),.25)]
it.append((f_chain([(CX+5.2,76,-51.7),(CX+4.85,YF0+.3,-51.35)],.62),.7))
it.append((f_chain([(CX-1.2,83.4,-52),(CX-1.2,83.4,-53.65)],1.05),.6))                                                              # boss under the case (seen below the case in the drawing)
case=field(it,(-7.6,KY[0],-55.2),(9.2,YF0+.5,-38.8),.17,.012)
case=thin(case,2250)-Z(-60,-54.35,CX-1.2,83.4,1.6,24)
# ================================================================ extension housing
EY=[91.0,95.5,99.0,101.2,110.5,114.1,124.7,125.3,128.5];ER=[5.75,5.8,5.6,5.05,4.95,4.36,4.36,4.2,4.2];er=lambda y:float(ip(y,EY,ER))
it=[(f_rad(EY,ER),1)]
it.append((slab(lambda q:ocd(q,(91.0,97.8),(6.1,3.6),(6.25,3.8),(7.45,4.6)),91.0,98.2),1.3))                                        # bell: octagon of the flange fades into the round housing
it+=[(f_ring(er(98.6)+.08,98.6,.33),.2),(f_ring(er(104.0)+.1,104.0,.42),.25)]
rib=lambda deg,y0,y1,r=.27:(f_chain([pol(deg,er(y)+.06,y) for y in [y0]+[e for e in EY if y0<e<y1]+[y1]],r),.18)
it+=[rib(-32,92.5,113),rib(-62,92.5,112),rib(-90,92.5,112),rib(-122,92.5,112.5),rib(4,104,119),rib(62,92.5,105),rib(90,92.5,105),rib(118,98.6,105),rib(152,92.5,99.5),rib(180,92.5,98.5)]
rp=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
PZ,HZ=-41.05,-41.35;PX=(-3.7,3.9)
it+=[(f_prism(rp(PX[0],PX[1],106.1,118.5),6,(0,0,PZ-6+.5),(0,0,1),(1,0,0),.5),.8),(f_prism(rp(TX-4.05,TX+4.05,119.5,127.35),6,(0,0,HZ-6+.5),(0,0,1),(1,0,0),.5),.7)]     # raised pads under the cover and under the shift housing
for x in(-3.4,3.4):                                                                                                                   # columns under the four housing bolts
    for y in(-3.0,3.0):it.append((f_chain([(TX+x*.97,TY+y*.95,HZ+.6),(TX+x*.97,TY+y*.95,-43.9)],[.95,.6]),.5))
# power plant frame: cast block with two bolt columns, two pockets, ribs into the housing
cz=(GL+GH)/2;y0,y1=G['pads_y'];px=G['pads_x'][0];c0=[(GX,y) for y in GY];z0,h=GL-1,GH-GL+2
it.append((f_prism(rp(px+.12,-2.5,y0+.12,y1-.12),h,(0,0,z0),(0,0,1),(1,0,0),.3),1.1))
it+=[(f_chain([(x,y,GL-2),(x,y,GH+2)],1.38),.5) for x,y in c0]
it+=[(f_chain([(-7.0,y0+.6,cz),(-5.05,y0-4.6,cz)],[.45,.32]),.8),(f_chain([(-7.0,y1-.6,cz),(-3.75,y1+3.6,cz)],[.45,.32]),.8)]
it+=[(f_prism(rp(px-1.4,-5.9,GY[0]+1.9,GY[1]-1.9),b-a,(0,0,a),(0,0,1),(1,0,0),.3),-.35) for a,b in((GL+.62,cz-.22),(cz+.22,GH-.62))]
it+=[(f_chain([(x,y,-48.6),(x,y,ZB-1)],[1.2,1.05]),.6) for x,y in BB]
# bosses for the switches and the speed sensor: foot at the axis, direction, face distance, boss radius, hole radius
SW=dict(backup_light_switch=(np.array((CX,99.9,CZ+.9)),np.array((1.,0,0)),6.75,1.2,.7),
        neutral_switch=(np.array((CX,103.2,CZ)),np.array((math.cos(math.radians(40)),0,math.sin(math.radians(40)))),6.1,1.15,.7),
        speed_sensor=(np.array((CX,96.4,CZ)),np.array((math.cos(math.radians(133)),0,math.sin(math.radians(133)))),6.7,1.25,.8))
for k,(p,d,f,r,_) in SW.items():it.append((f_chain([p+d*3.5,p+d*(f+1.5)],[r+.12,r]),.6))
p,d,f,_,_=SW['speed_sensor'];EAR=np.array((0,1.95,0.));it.append((f_chain([p+EAR+d*3.5,p+EAR+d*(f+1.2)],.68),.5))
it.append((f_chain([(CX,101.6,CZ+4),(CX,101.6,-40.2)],.62),.4))                                                                        # breather boss
ext=field(it,(-9.0,91.0,-53.2),(9.0,YE+.4,-39.4),.16,.012);ext=thin(ext,3700)
top=lambda z,x0,x1,a,b:M.cube((x1-x0,b-a,6)).translate((x0,a,z))
mach=lambda g:paint(g,'gbx_mach')
ext=cut(ext,[top(PZ,-4.6,4.7,104.7,118.95),top(HZ,-4.7,4.8,118.95,YE+1),mach(M.cube((30,3,30)).translate((-15,YE,-60))),mach(M.cube((8,16.4,9)).translate((-12.0,97.1,GH))),mach(M.cube((8,16.4,9)).translate((-12.0,97.1,GL-9))),mach(M.cube((14,6,9)).translate((-7,BB[0][1]-2.6,ZB-9)))]
    +[rod(p+d*f,p+d*(f+3),2.0 if k!='speed_sensor' else 3.2,16) for k,(p,d,f,_,_) in SW.items()]+[Z(-40.72,-38,CX,101.6,1.2,16)])
# ================================================================ joint flange
def hexb(p,d,r):
    """flange bolt head with few triangles"""
    p=np.array(p,float);d=np.array(d,float);q=lambda h:p+d*h*r
    return paint(union([rod(q(-.05),q(.2),r*1.25,12),rod(q(.18),q(1.12),r,6)]),'zinc')
BP=[(-2.75,6.5),(2.75,6.5),(5.75,4.2),(6.72,0),(5.75,-4.2),(2.75,-6.5),(-2.75,-6.5),(-5.75,-4.2),(-6.72,0),(-5.75,4.2)]                     # 10 bolts like the joint ahead of it
fo=C([octpts(90,(0,200),(6.55,)*2,(6.6,)*2,(7.85,)*2).tolist()]);fo=C.batch_boolean([fo]+[C.circle(.9,12).translate((CX+a,CZ+b)) for a,b in BP],m.OpType.Add).offset(.35,m.JoinType.Round,2,8).offset(-.35,m.JoinType.Round,2,8).simplify(.05)
fp=lambda off,a,b:(fo.offset(off,m.JoinType.Round,2,20).simplify(.02) if off else fo).extrude(b-a).transform(np.array([[1,0,0,0],[0,0,1,a],[0,1,0,0]],float))
fl=union([fp(0,YF0,YJ-.025),fp(0,YJ+.025,YF1-.09),fp(-.09,YJ-.1,YF1)])                                                          # parting line as a fine groove, broken edge behind
fbolts=[hexb((CX+a,YF1,CZ+b),(0,1,0),.62) for a,b in BP]
# ================================================================ cover on top, 4 screws
cv=lambda o,a,b:cs(rrect(PX[1]-PX[0]-.3-2*o,11.9-2*o,.8,4)).extrude(b-a).translate(((PX[0]+PX[1])/2,112.3,a))
cover=union([cv(.06,PZ-.1,PZ+.05),cv(0,PZ+.05,PZ+.42),cv(.09,PZ+.4,PZ+.5),cv(1.35,PZ+.4,PZ+.72)])
cs4=[hexb(((PX[0]+PX[1])/2+a,112.3+b,PZ+.5),(0,0,1),.45) for a in(-2.95,2.95) for b in(-5.25,5.25)]
# ================================================================ shift housing (turret): square foot, round neck, rim with 3 threaded holes
FZ=HZ+.9;ft=lambda o,a,b:cs(rrect(8.2-2*o,7.7-2*o,1.0,4)).extrude(b-a).translate((TX,TY,a))
tur=union([ft(.07,HZ-.1,HZ+.06),ft(0,HZ+.06,FZ-.1),ft(.1,FZ-.12,FZ),rev([(0,FZ-.2),(3.3,FZ-.2),(3.3,FZ),(3.08,FZ+.22),(3.08,TZ-.72),(3.3,TZ-.6),(3.8,TZ-.6),(3.93,TZ-.5),(3.93,TZ-.1),(3.85,TZ),(3.85,TZ+.1),(0,TZ+.1)],(TX,TY,0),(0,0,1),36)])
tur=union([tur]+[hull(Z(FZ-.1,FZ+.02,TX+3.55*math.cos(t),TY+3.55*math.sin(t),.2,8),Z(FZ-.1,TZ-.55,TX+3.0*math.cos(t),TY+3.0*math.sin(t),.2,8)) for t in np.radians([0,90,180,270])])
RIM=[(TX+3.18*math.cos(t),TY+3.18*math.sin(t)) for t in np.radians([90,210,330])]                                                           # manual 533696253: two in front, one behind
SB=[(TX+a,TY+b) for a in(-3.4,3.4) for b in(-3.0,3.0)]
# exact pieces where straight edges and true circles count: frame block with its two pockets, collar at the rear end
rr=lambda a,b,c,d,r:[((a+b)/2+u,(c+d)/2+v) for u,v in rrect(b-a,d-c,r,3)]
block=cut(cs(rr(px,-4.9,y0,y1,.45)).extrude(GH-GL+.4).translate((0,0,GL-.2)),[paint(M.cube((9,20,2)).translate((-12,95.5,z)),'gbx_mach') for z in(GH,GL-2)])
def pocket(a,b):                                                                                                                # opening wider than its floor (draft)
    f=lambda x,o:cs(rr(GY[0]+2.0-o,GY[1]-2.0+o,a-o,b+o,.35)).extrude(.01).transform(np.array([[0,0,1,x],[1,0,0,0],[0,1,0,0]],float))
    return hull(f(-6.0,-.06),f(px-.02,.08))
block=cut(block,[pocket(GL+.75,cz-.35),pocket(cz+.35,GH-.75)])
collar=paint(rev([(3.2,YE-2.7),(4.42,YE-2.7),(4.55,YE-2.55),(4.55,YE-.75),(4.3,YE-.5),(4.3,YE-.1),(4.2,YE),(3.2,YE)],(CX,0,CZ),(0,1,0),40),'cast')^mach(M.cube((20,9,20)).translate((-9,YE-9,-57)))
# ================================================================ all together, then the machined faces, holes and threads
def dk(g):return paint(g,'castdk')
mc=lambda g:paint(g,'gbx_mach')
print('case',case.num_tri(),'flange',fl.num_tri(),'extension',ext.num_tri(),'cover',cover.num_tri(),'turret',tur.num_tri(),'bolt',fbolts[0].num_tri())
new=union([case,fl,ext,cover,tur,block,collar])
cuts=[mc(Y(YE-10.1,YE+1,CX,CZ,BR,36)),mc(Y(YE-.12,YE+.01,CX,CZ,BR,36,BR+.13)),dk(Z(-43.35,TZ-.12,TX,TY,TR,36)),mc(Z(TZ-.13,TZ+.01,TX,TY,TR,36,TR+.13)),mc(Z(TZ,TZ+1,TX,TY,5,8))]
cuts+=[dk(Z(TZ-1.3,TZ+1,x,y,.3,10)) for x,y in RIM]+[dk(Z(HZ-1.6,FZ+1,x,y,.4,10)) for x,y in SB]
cuts+=[dk(Z(GL-1,GH+1,x,y,RB+.03,18)) for x,y in c0]+[mc(rod((x,y,z-s*.03),(x,y,z+s*.12),RB+.18,18,RB+.03)) for x,y in c0 for z,s in((GL,1),(GH,-1))]
cuts+=[dk(Z(ZB-1,ZB+d,x,y,.5,14)) for (x,y),d in zip(BB,(2.1,1.45))]
cuts+=[dk(rod(p+d*(f-1.6),p+d*(f+1),r,14)) for p,d,f,_,r in SW.values()]
p,d,f,_,_=SW['speed_sensor'];cuts.append(dk(rod(p+EAR+d*(f-1.3),p+EAR+d*(f+1),.3,12)))
new=cut(new,cuts)
CUTN=new.num_tri()
gear=lambda T,r0,r1:[(r*math.cos(2*math.pi*(i+u)/T),r*math.sin(2*math.pi*(i+u)/T)) for i in range(T) for u,r in((-.2,r1),(.2,r1),(.4,r0),(.6,r0))]
shaft=paint(union([prism(gear(20,1.0,1.09),5.75,(CX,YE-10.2,CZ),(0,1,0),(0,0,1)),]),'steel')                                                # end of the output shaft, the propeller shaft's yoke slides on it
br=paint(rev([(0,-40.9),(.4,-40.9),(.34,-40.2),(.62,-40.12),(.62,-39.66),(.5,-39.54),(0,-39.54)],(CX,101.6,0),(0,0,1),14),'steel')
new=union([new,shaft,br]+fbolts+cs4)
print('machined body',CUTN);print('new part',new.num_tri(),'triangles')
# ================================================================ join to the old front, whose polygons stay as they are
def gearbox():
    with bpy.data.libraries.load(f'{WORK}/c_bay.blend') as(x,y):y.objects=['gearbox']
    ob=y.objects[0];me=ob.data;me.calc_loop_triangles();n=len(me.vertices)
    for i,q in enumerate(me.materials):
        b=q.name.split('.')[0]
        if b in mats:me.materials[i]=mats[b]
    co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3).astype('d');tri=np.array([t.vertices[:] for t in me.loop_triangles]);tp=np.array([t.polygon_index for t in me.loop_triangles])
    q=m.Mesh64(co,tri.astype('uint64'),face_id=np.arange(len(tri)).astype('uint64'));q.merge();g=M(q)
    r=union([g.trim_by_plane((0,-1,0),-YC),new]);D=r.decompose();print('pieces after joining',[round(s.volume(),2) for s in D]);r=max(D,key=lambda s:s.volume())
    raw=shells(r.to_mesh64()) if len(D)>1 else r.to_mesh64();v=np.array(raw.vert_properties)[:,:3];t=np.array(raw.tri_verts).astype(int);nm=np.empty(len(t),object)
    for i,o in enumerate(raw.run_original_id):nm[raw.run_index[i]//3:raw.run_index[i+1]//3]=COL.get(o,'cast')
    key=lambda p:tuple(np.round(p,4));at={}
    for i,p in enumerate(co):at.setdefault(key(p),i)
    vid=[at.get(key(p),-1) for p in v];can=[at[key(p)] for p in co]
    have={tuple(sorted(vid[i] for i in q)):k for k,q in enumerate(t) if min(vid[i] for i in q)>=0};cnt={}
    for q,p in zip(tri,tp):s=tuple(sorted(can[i] for i in q));cnt.setdefault(p,[]).append(have.get(s,-1) if len(set(s))==3 else -2)
    front={p.index for p in me.polygons if max(co[i][1] for i in p.vertices)<74.0}
    same={p for p,ks in cnt.items() if p in front or all(k>=0 or k==-2 for k in ks) and any(k>=0 for k in ks)};lost=[p for p in front if any(k==-1 for k in cnt[p])]
    used={k for p in same for k in cnt[p] if k>=0};fresh_=[k for k in range(len(t)) if k not in used and v[t[k]][:,1].max()>=74.0]     # ahead of y 74 nothing is taken from the solid
    fy=v[t[fresh_]][:,:,1];print('front polygons',len(front),'not found again in the solid',len(lost),' new triangles begin at y',fy.min().round(3))
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();vs=list(bm.verts);gone=[f for f in bm.faces if f.index not in same]
    bmesh.ops.delete(bm,geom=gone,context='FACES_KEEP_BOUNDARY');uv=bm.loops.layers.uv.active;pos={};bad=0;fr=[];names=[q.name.split('.')[0] for q in me.materials]
    def slot(k):
        if k not in names:names.append(k);me.materials.append(mats[k])
        return names.index(k)
    def vert(i):
        if vid[i]>=0 and vs[vid[i]].is_valid:return vs[vid[i]]
        if i not in pos:pos[i]=bm.verts.new(v[i])
        return pos[i]
    for k in fresh_:
        try:f=bm.faces.new([vert(i) for i in t[k]])
        except ValueError:bad+=1;continue
        f.smooth=True;f.normal_update();f.material_index=slot(nm[k]);u=mats[nm[k]].get('uvs',.18);a=max(range(3),key=lambda i:abs(f.normal[i]))
        for l in f.loops:p=l.vert.co;l[uv].uv=(p[(a+1)%3]*u,p[(a+2)%3]*u)
        fr.append(f)
    for e in {e for f in fr for e in f.edges}:e.smooth=not(e.is_manifold and e.calc_face_angle(0)>math.radians(36))
    bmesh.ops.delete(bm,geom=[q for q in bm.verts if not q.link_faces],context='VERTS');bm.to_mesh(me);bm.free();me.update();print('polygons kept',len(same),'new triangles',len(fr),'refused',bad);col.objects.link(ob)
gearbox()
# ================================================================ separate parts
make('gearbox_shift_housing_bolts',union([union([bolt((x,y,FZ),(0,0,1),.56,washer=1.24),paint(Z(FZ-.95,FZ+.1,x,y,.36,10),'zinc'),thread((x,y,FZ-.9),(x,y,HZ-1.4),.395,.28,'zinc',8)]) for x,y in SB]),'zinc',col,mats)
def switch(name,L):
    """threaded switch: sealing washer, hexagon, black plug body with collar and socket"""
    p,d,f,_,r=SW[name];q=lambda h:p+d*(f+h);hx=rod(q(.14),q(.95),1.1,6)^rev([(0,.1),(1.0,.12),(1.12,.24),(1.12,.84),(1.0,.96),(0,.96)],q(0),d,24)
    b=rev([(0,.8),(.72,.8),(.72,1.35),(.6,1.42),(.6,1.6),(0,1.6)],q(0),d,24);u=np.array((0,1.,0));o=lambda s:rrect(1.5-2*s,1.15-2*s,.25,4)
    pl=cut(prism(o(0),L-1.5,q(1.5),d,u,.06),[prism(o(.13),1,q(L-.75),d,u)]);k=prism([(-.25,-.1),(.25,-.1),(.25,.14),(-.25,.14)],.5,q(L-1.0)+np.cross(d,u)*.62,d,u)
    return union([thread(q(.05),q(-1.35),r-.005,.22,'gbx_brass',12),paint(rod(q(0),q(.15),1.12,24),'steel'),paint(hx,'gbx_brass'),paint(union([b,pl,k]),'gbx_plug')]+[paint(prism([(-.1,-.03),(.1,-.03),(.1,.03),(-.1,.03)],.7,q(L-.85)+u*s,d,u),'steel') for s in(-.3,.3)])
make('backup_light_switch',switch('backup_light_switch',3.3),'gbx_plug',col,mats);make('neutral_switch',switch('neutral_switch',3.1),'gbx_plug',col,mats)
p,d,f,_,r=SW['speed_sensor'];q=lambda h:p+d*(f+h);u=np.array((0,1.,0))
ear=prism(disc_outline([(0,0,1.12),(EAR[1],0,.72)],22),.3,q(0),d,u,.04)
sen=union([paint(rev([(0,-1.5),(.6,-1.5),(.6,-1.0),(r-.02,-.95),(r-.02,-.7),(r-.1,-.66),(r-.1,-.44),(r-.02,-.4),(r-.02,.1),(0,.1)],q(0),d,24),'gbx_plug'),paint(cut(ear,[rod(q(-1)+EAR,q(1)+EAR,.28,10)]),'zinc'),
    paint(rev([(0,.25),(.92,.25),(.92,.9),(.8,1.05),(0,1.05)],q(0),d,24),'gbx_plug'),paint(cut(prism(rrect(1.5,1.15,.25,4),1.45,q(1.0),d,u,.06),[prism(rrect(1.24,.89,.15,4),1,q(1.75),d,u)]),'gbx_plug')]
    +[paint(prism([(-.08,-.03),(.08,-.03),(.08,.03),(-.08,.03)],.6,q(1.65)+u*s,d,u),'steel') for s in(-.38,0,.38)]
    +[bolt(q(.3)+EAR,d,.5,washer=1.25),paint(rod(q(.35)+EAR,q(-.1)+EAR,.285,10),'zinc'),thread(q(-.05)+EAR,q(-1.1)+EAR,.295,.13,'zinc',10)])
make('speed_sensor',sen,'gbx_plug',col,mats)
# ================================================================ joints
J={};rl=lambda a:[round(float(i),3) for i in a]
for k,(p,d,f,_,r) in SW.items():
    J[f'{k}.gearbox']=dict(a='gearbox',b=k,type='bore' if k=='speed_sensor' else 'thread',at=rl(p+d*f),dir=rl(d),size=2*r,src='manual 535976730',by='itself')
J['gearbox_shift_housing_bolts.gearbox']=dict(a='gearbox',b='gearbox_shift_housing_bolts',type='thread',at=rl((*SB[0],HZ)),dir=[0,0,1],size=.8,src='manual 533696253',by='itself')
J['gearbox.shifter']=dict(a='gearbox',b='dash_shift_lever_plate',type='bore',at=rl((TX,TY,TZ)),dir=[0,0,1],size=2*TR,src='photo, place from the scan; manual page 2484',by=['dash_shift_lever_bolts'])
os.makedirs(f'{WORK}/../../joints3',exist_ok=True);json.dump(J,open(f'{WORK}/../../joints3/gbx.json','w'),indent=1)
save('gbx')
