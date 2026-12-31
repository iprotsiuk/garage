"""Turbo oil pipes, dipstick tube, power steering lines, A/C lines."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
from anchors import at,axis
begin('oil_ps_ac')
mat('capgrey',(158,156,142),.5)
# ---------------- helpers: everything is cut from one dense centre line per register line. The way of each line is in spec/lines.json, its ends are joints of spec/anchors.json
class Way(Run):
    def hol(s,a,b,r,m,step=.4,seg=18,**k):return hol('h',s.cut(a,b,step),r,m,raw=True,seg=seg,**k)
    def crimp(s,q,r,m='zinc',w=2.5):   # pressed sleeve with two grooves, centred at q
        a,b=s.at(q-w/2),s.at(q+w/2);h=(b-a).length;pr=[(0,0),(r-.06,0),(r,.06)]
        for c in(.3,.52,.74):pr+=[(r,c*h-.16),(r-.09,c*h-.06),(r-.09,c*h+.06),(r,c*h+.16)]
        return lathe('c',pr+[(r,h-.06),(r-.06,h),(0,h)],a,b-a,m,24)
def oval(n,p,d,ref,half,re,rc,h,m,bore):
    """two-bolt flange with a hole for its pipe: seated at p, thickness h along d, ears at +-half along ref"""
    z=U(d);x=U(V(ref)-z*V(ref).dot(z));y=z.cross(x);pts=[]
    f=math.acos(max(-1,min(1,(rc-re)/half)))
    for c,r,a0,a1 in((half,re,-f,f),(0,rc,f,math.pi-f),(-half,re,math.pi-f,math.pi+f),(0,rc,math.pi+f,2*math.pi-f)):
        for k in range(9):a=a0+(a1-a0)*k/8;pts.append((c+r*math.cos(a),r*math.sin(a)))
    pts=[q for i,q in enumerate(pts) if math.dist(q,pts[i-1])>1e-4];N=len(pts);inn=[(bore*math.cos(a),bore*math.sin(a)) for a in(math.atan2(v,u) for u,v in pts)]
    vs=[V(p)+x*u+y*v+z*w for w in(0,h) for l in(pts,inn) for u,v in l];fs=[]
    for i in range(N):j=(i+1)%N;fs+=[(i,i+N,j+N,j),(i+2*N,j+2*N,j+3*N,i+3*N),(i,j,j+2*N,i+2*N),(i+N,i+3*N,j+3*N,j+N)]
    return fin(obj(n,vs,fs,m),.05,1),x
def ribbon(n,pts,th,w,ax,m,bev=.04):
    """bent sheet strip: centre points, thickness, width along ax"""
    pts=[V(p) for p in pts];ax=U(ax);L=[];R=[]
    for i,p in enumerate(pts):
        a=U(p-pts[i-1]) if i else None;b=U(pts[i+1]-p) if i<len(pts)-1 else None;t=U((a or b)+(b or a));nn=ax.cross(t);k=th/2/max(.4,nn.dot(ax.cross(a or b)));L.append(p+nn*k);R.append(p-nn*k)
    q=L+R[::-1];k=len(q);vs=[p+ax*s for s in(-w/2,w/2) for p in q];fs=[]
    for i in range(len(pts)-1):a,b,c,d=i,i+1,k-2-i,k-1-i;fs+=[(a,b,c,d),(d+k,c+k,b+k,a+k)]
    fs+=[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]
    o=obj(n,vs,fs,m);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return fin(o,bev,1)
def whole(i,parts):return tag(join(i,parts),i)
def rubber(i,wall=None):line(i,pts=Way(i).cut(0),raw=True,wall=wall,bore=(3,3))

# ================= turbo oil feed
i='turbo_oil_feed_pipe';A=at('turbocharger.turbo_oil_feed_pipe_fittings');B=at('block.turbo_oil_feed');R=Way(i)
whole(i,[R.hol(0,None,.4,'steel',.35,16,bore=(0,0))])
fittings(i,[banjo('b',A,(0,0,1),.8,'steel'),banjo('b',B,(1,0,0),.8,'steel'),lathe('w',[(0,-.32),(1.1,-.32),(1.1,-.1),(0,-.1)],B,(1,0,0),'steel',24)])
# ================= turbo oil drain
i='turbo_oil_drain_pipe';A=at('turbocharger.turbo_oil_drain_pipe_fittings');B=at('engine_block.turbo_oil_drain_pipe_fittings');R=Way(i)
whole(i,[R.hol(0,None,rings(.95,[(1.9+.75*k,.36,.36) for k in range(5)]),'steel',.11,24,wall=.11,bore=(1.5,1.5))])
f1,x1=oval('f',A,(0,0,-1),(1,0,0),1.65,.62,1.3,.45,'steel',.85);f2,x2=oval('f',B,(1,0,0),(0,0,1),1.75,.62,1.3,.45,'steel',.85)
fittings(i,[f1,f2]+[bolt(A+x1*s*1.65+V((0,0,-.45)),(0,0,-1),.9,'zinc') for s in(-1,1)]+[bolt(B+x2*s*1.75+V((.45,0,0)),(1,0,0),.9,'zinc') for s in(-1,1)])
# ================= dipstick tube
i='dipstick_tube';B=at('engine_block.dipstick_tube_fittings.1');K=at('cylinder_head.dipstick_tube_fittings.2');R=Way(i)      # K: bracket on the back of the block
whole(i,[R.hol(0,None,.5,'steel',.4,16,wall=.08,bore=(2,0))])
c,d=spot(i,'dipstick_tube.fittings.2')
fittings(i,[collar(c,d,.49,.62,1.5),ribbon('s',[(K.x-1.23,K.y+.09,c.z),(K.x+1.17,K.y+.09,c.z),(K.x+2.07,K.y+.47,c.z),(c.x-.35,c.y-.45,c.z)],.18,1.4,(0,0,1),'steel'),bolt((K.x-.33,K.y+.17,c.z),(0,1,0),1.0,'zinc'),
 lathe('c',[(.5,-.35),(.95,-.35),(1.0,-.2),(1.0,.35),(.62,.6),(.5,.6)],B+V((.1,0,0)),(1,0,0),'steel',24),collar(B-V((.05,0,0)),(1,0,0),.6,1.08,.3,'rubbersh')])
# ================= power steering: reservoir to pump
def stub(p,d,s0,s1,r,m='steel'):   # outlet pipe of the reservoir, bead near the tip
    return lathe('n',[(0,s0),(r,s0),(r,s1-.65),(r+.05,s1-.45),(r,s1-.25),(r*.94,s1),(r*.7,s1),(r*.7,s1-.6),(0,s1-.6)],p,d,m,24)
i='ps_suction_hose';j='power_steering_reservoir.'+i;rubber(i,.34)
fittings(i,[stub(at(j),axis(j),-1.4,1.9,.72)]);clamps(i,{1:((0,0,1),1.1),2:((0,0,1),1.1)})
# ================= power steering: pressure side
i='ps_pressure_pipe';A=at('power_steering_pump.ps_pressure_pipe_fittings.1');K=at('power_steering_pump.ps_pressure_pipe_fittings.2');R=Way(i)
whole(i,[R.hol(0,None,.5,'steel',.35,18,bore=(0,0))]);c,d=spot(i,'ps_pressure_pipe.fittings')
fittings(i,[collar(A+V((0,0,.55)),(0,0,1),.5,1.1,1.0),lathe('w',[(0,1.0),(1.0,1.0),(1.0,1.12),(0,1.12)],A,(0,0,1),'zinc'),bolt(A+V((0,0,1.1)),(0,0,1),1.5,'zinc',.9),lathe('s',[(.5,-.1),(.5,1.1)],A,(0,0,1),'zinc'),
 collar(c,d,.49,.64,1.2),ribbon('s',[K+V((-1.11,-.04,.08)),K+V((1.09,-.04,.08)),K+V((2.19,-.04,-.3)),(c.x-.4,K.y-.04,c.z+.42)],.18,1.3,(0,1,0),'steel'),bolt(K+V((-.31,-.04,.16)),(0,0,1),1.0,'zinc')])
i='ps_pressure_hose';B=at('steering_gear.ps_pressure_hose_fittings');R=Way(i)
s1=R.len-4.9
whole(i,[R.hol(.5,s1+.6,.95,'rubber',.5,22,bore=(0,0)),R.crimp(1.25,1.05),R.crimp(s1,1.05),R.hol(s1+.4,None,.5,'steel',.35,18,bore=(0,0))])
fittings(i,[banjo('b',B-V((0,0,.09)),(0,0,1),1.0,'zinc')])
# ================= power steering: return, cooler loop
i='ps_return_hose';A=at('ps_return_hose_fittings.hose');rubber(i)
fittings(i,[lathe('n',[(.9,-.1),(.9,.06),(.5,.06),(.5,1.5),(.55,1.7),(.5,1.95),(.35,1.95),(.35,1.4),(0,1.4)],A,(0,0,1),'steel',24)]);clamps(i,{2:((1,.3,0),.85),1:((0,-.3,1),.85)})
c='ps_cooler_pipe';C=Way(c)
whole(c,[C.hol(0,None,.5,'steel',.5,16,bore=(1.2,1.2))])
i='ps_reservoir_return_hose';j=i+'_fittings.hose';rubber(i)
fittings(i,[stub(at(j),axis(j),-2.5,1.8,.545)]);clamps(i,{1:((-.6,0,1),.85),2:((-.5,-.3,.6),.85)})
fs=[]
for k,rs in((3,(1,6)),(2,(4,5)),(1,(2,3))):      # flat clip on the lower crossmember round both runs of the pipe
    S=at(f'subframe.ps_cooler_pipe_fittings.{k}')
    fs+=[ribbon('s',[S+V((0,y,z)) for y,z in((-.09,1.0),(-.09,-.5),(-.79,-.9),(-4.59,.2),(-6.29,1.5),(-6.29,5.65))],.18,1.5,(1,0,0),'steel'),bolt(S+V((0,-.19,.4)),(0,-1,0),.9,'zinc')]+[collar(at(f'{c}.fittings.{r}'),(1,0,0),.49,.62,1.5) for r in rs]
fittings(c,fs)
# ================= A/C
def jblock(p,d,ref,off,w,h,th,bo=True,af=1.0):
    """joint block: seated at p, thickness th along d; pipe hole at p, bolt at off along ref"""
    z=U(d);x=U(V(ref)-z*V(ref).dot(z));y=z.cross(x);o=poly('b',[(a+off/2,b) for a,b in rrect(off+w,h,min(w,h)*.42,4)],th,'alu',.1,Matrix((x,y,z)).transposed(),p)
    return [o]+([bolt(V(p)+x*off+z*th,z,af,'zinc')] if bo else [])
i='ac_flexible_hose_hi';A=at('ac_compressor.'+i)+V((0,0,.1));B=at('ac_condenser.'+i)+V((0,.1,0));R=Way(i)
a,b=R.near((24.6,1.25,-39.3)),R.len-6
whole(i,[R.hol(0,a,.65,'alu',.35,20,bore=(0,0)),R.crimp(a,.98,'alu'),R.hol(a+.3,b-.3,.8,'rubber',.5,20,bore=(0,0)),R.crimp(b,.98,'alu'),R.hol(b,None,.65,'alu',.35,20,bore=(0,0))])
fittings(i,jblock(A,(0,0,1),(-.12,1,0),1.9,2.0,2.2,1.15)+jblock(B,(0,1,0),(1,0,0),1.7,1.8,1.5,.9,af=.9))
i='ac_high_side_charging_pipe';A=at('ac_condenser.'+i);cd=U((.038,.215,.976));Bv=at(i+'.fittings.2')+cd*1.2;R=Way(i)
whole(i,[R.hol(0,None,.5,'alu',.4,18,bore=(0,0))])
xx=U(V((1,0,0))-cd*cd.x);yy=cd.cross(xx)
fittings(i,[lathe('v',[(.48,-1.5),(.8,-1.35),(1.08,-1.2),(1.08,-.45),(.9,-.35),(.9,-.05),(1.0,.0),(0,.0)],Bv,cd,'alu',28),lathe('v',[(1.0,-.0),(1.1,.04),(1.1,2.0),(1.05,2.14),(.99,2.2),(0,2.2)],Bv,cd,'capgrey',36,lobes=lambda a,r,h:1+(.012*math.cos(24*a) if .05<h<1.95 else 0)),text('t','H',Bv+cd*2.2,1.45,Matrix((xx,yy,cd)).transposed(),'capgrey',FA,.05,1.1),
 lathe('n',[(.5,0),(.78,0),(.78,.45),(.62,.6),(.5,.6)],A,(0,0,1),'alu',24)])
# joints on the front bracket: liquid (pipes 3 + 1) on its sloping front tab, gas (LO hose + pipe 2) on the level rear one
L1=at('ac_cooler_pipe_1.3');L2=at('ac_cooler_pipe_2.ac_flexible_hose_lo')
i='ac_flexible_hose_lo';A=L2;B=at('ac_compressor.'+i)+V((.1,0,0));R=Way(i)
a,b=13.2,R.len-6
whole(i,[R.hol(0,a,.8,'alu',.35,20,bore=(0,0)),R.crimp(a,1.05,'alu'),R.hol(a+.3,b-.3,.95,'rubber',.7,20,bore=(0,0)),R.crimp(b,1.05,'alu'),R.hol(b,None,.8,'alu',.35,20,bore=(0,0))])
v,_=spot(i,i+'.fittings.1');vd=axis(i+'.fittings.1')
fittings(i,jblock(A,(0,0,1),(-1,0,0),1.3,1.6,1.7,1.4,af=.8)+jblock(B,(1,0,0),(0,1,0),1.7,1.9,2.0,1.0)+[lathe('v',[(.7,.4),(.7,1.0),(.5,1.1),(.5,1.35),(0,1.35)],v,vd,'alu',20),lathe('v',[(.3,1.3),(.78,1.3),(.82,1.35),(.82,2.55),(.74,2.7),(0,2.7)],v,vd,'capgrey',28),text('t','L',v+vd*2.7,1.0,Matrix((V((0,0,1)).cross(vd),V((0,0,1)),vd)).transposed(),'capgrey',FA,.04)])
i='ac_cooler_pipe_2';R=Way(i)
def coupling(i,r):  # spring-lock: cage over the coiled spring, plastic clamp ring
    return [R.hol(R.near(i+'.fittings.2'),R.near(i+'.fittings.3'),rings(r+.28,[(.35,.3,.22),(1.0,.3,.12),(1.55,.3,.12),(2.1,.3,.12),(2.7,.3,.22)]),'alu',.1,24,bore=(0,0))]
whole(i,[R.hol(0,None,.85,'alu',.5,20,bore=(0,1.5))]);fittings(i,jblock(L2,(0,0,-1),(-1,0,0),2.85,1.9,1.9,1.25,bo=False)+coupling(i,.85))
nj=axis('front_bracket.ac_cooler_pipe_3_fittings');N1=at('front_bracket_bolts.ac_cooler_pipe_1_fittings');bj=N1-nj*.95-L1      # from the pipe to the nut that holds both blocks
i='ac_cooler_pipe_3';A=at('ac_condenser.'+i)+V((0,.2,0));R=Way(i)
whole(i,[R.hol(0,None,.475,'alu',.45,16,bore=(0,0)),lathe('p',[(0,-.8),(.64,-.8),(.64,.1),(0,.1)],A+V((0,.2,0)),(0,1,0),'alu',20)]);fittings(i,jblock(A+V((0,.75,0)),(0,1,0),(1,0,0),1.35,1.6,1.4,.7,bo=False)+[bolt(A+V((1.35,1.45,0)),(0,1,0),.9,'zinc'),lathe('p',[(0,.1),(.6,.1),(.6,.8),(0,.8)],A+V((0,.2,0)),(0,1,0),'alu',20)]+jblock(L1,-nj,bj,bj.length,1.9,2.1,.95,bo=False))
i='ac_cooler_pipe_1';R=Way(i)
sw=at('ac_cooler_pipe_1_fittings.pressure_switch');top=sw.z;zi=lambda y:L1.z-(y-L1.y)*nj.y/nj.z+.04       # height of the sloping face between the blocks
y0,y1=sw.y-1.05,sw.y+1.15;F=Matrix(((0,0,1),(1,0,0),(0,1,0)))
body=poly('b',[(y0,zi(y0)),(y1,zi(y1)),(y1,top),(y0,top)],3.3,'alu',.16,F,(sw.x-1.75,0,0))                        # block with the thread for the switch
whole(i,[R.hol(0,None,.475,'alu',.45,16,bore=(0,1.5))]);fittings(i,jblock(L1,nj,bj,bj.length,1.9,2.2,.95,bo=False)+[body]+coupling(i,.475)+
 [nut('s',sw,(0,0,1),1.75,.3,'zinc',hole=False),lathe('s',[(0,.25),(.95,.25),(1.0,.3),(1.0,.5),(.88,.56),(.8,.6),(.8,.78),(0,.78)],sw,(0,0,1),'alu',28)])
end()
