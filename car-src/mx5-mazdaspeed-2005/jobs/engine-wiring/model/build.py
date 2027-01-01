"""python3 build.py [rounds of the solver, 110; 0 = keep the places of the last run]. Takes the ways of routes.py, gives every wire its place, makes wires, tape, clips and joints
-> ../x_engine-wiring.blend, ../anchors.json"""
import sys,json,re
N=int(sys.argv[1]) if len(sys.argv)>1 else 110
from routes import *
WORK=R_+'/work/';PARTS_TMP=WORK+'ecu_parts.blend';way.bpy.data.libraries.write(PARTS_TMP,set(OBJ.values()),fake_user=True);BODY={}
for n,o in OBJ.items():
    if n in('ecu_x14_em','ecu_x14_inj','ecu_x15_em','ecu_x15_inj','ecu_x16'):o.data.calc_loop_triangles();BODY['+'+n]=(np.array([v.co[:] for v in o.data.vertices]),np.array([t.vertices[:] for t in o.data.loop_triangles]))
import solve as S,mesh as M                                   # they start with an empty scene
# finished wires that share a cover with ours, and the covers ours run in, are no obstacle
INSIDE=re.compile('^(engine_harness|ignition_harness|throttle_sensor_branch|cam_sensor_lead|crank_sensor_lead|ignition_coils$|cam_sensor$|crank_sensor_connector$|wire_firewall_grommet|ecu_)')
nb={n:q for n,q in NB.items() if not INSIDE.match(n)}
nb.update(BODY)
Q=[(CAV[o]['cavities'][k],.45) for o in CAV for k in CAV[o]['cavities']]
if N:U,O=S.solve(dict(STR=STR,NODE=NODE,CAV=CAV,NB=nb,ROOT=[],SIG=1.3,HOLES=Q+[(tuple(g),2.4)]),IT=N,clear=.12);pickle.dump((U,O),open(WORK+'ecu_solved.pkl','wb'))
else:U,O=pickle.load(open(WORK+'ecu_solved.pkl','rb'))
def name(E):return 'splice:'+E[1][0] if E[0]=='splice' else E[1] if E[0]=='at' else E
wires={}
for n,u in U.items():wires.setdefault(n[0],[]).append(dict(color=u['c'],od=u['od'],pts=[[round(float(x),3) for x in q] for q in u['Q']],a=name(u['a']),b=name(u['b']),splice_len=1.4))
pt=lambda n:[round(float(x),2) for x in NODE[n]]
def tape(w,i,a,b,tuck=(0,0),style='tape',**k):return dict(guide=[w,i],**{'from':pt(a) if isinstance(a,str) else a,'to':pt(b) if isinstance(b,str) else b},style=style,tuck=list(tuck),**k)
SG=[SEC['B'][-1],SEC['B2'][-1]];OWN={n for n in wires}
looms={
 'ecu_loom_front':[tape('ecu_relay_out_f',0,2.4,(GR+A_(0,-1.8,0)).tolist()),tape('ecu_relay_out_f',0,(GR+A_(0,2.6,0)).tolist(),-2.2),tape('ecu_ignition_f',0,1.8,-2.8,(0,1)),tape('ecu_pump_control_f',0,3.4,-1.8,(1,0)),tape('ecu_pump_power_f',0,ED[-1],-2.2,(1,0))],
 'ecu_loom_em':[tape('ecu_crank_signal',0,4.5,(g+A_(0,1.6,0)).tolist()),tape('ecu_injector_power_em',0,2.2,'J',(0,1)),tape('ecu_memory_em',0,-6.,-1.8,(1,0)),tape('ecu_sensor_ground',0,1.4,jt,(0,1))],
 'ecu_loom_engine':[tape('ecu_injector_power_em',0,SEC['Q'][1],-1.6,(.6,0)),tape('ecu_coil_ground',0,SEC['Q5'][1],-1.4,(.6,0)),tape('ecu_ground',0,SEC['G5k'][-2],-1.6,(.6,0)),tape('ecu_air_signal',0,SEC['M'][1],-1.6,(.6,0))],
 'ecu_loom_injectors':[tape('ecu_coil_ground_inj',0,2.0,-1.8)],
 'ecu_loom_rear':[tape('ecu_pump_power_r',0,1.6,-2.),tape('ecu_pump_ground',0,2.,-1.9)]}
# ---------------------------------------------------------------- clips: every 20 to 25 cm where sheet metal is near, square to it, away from holes and edges
import bmesh
def clip(l,i,near_,parts):
    p=np.array(wires[looms[l][i]['guide'][0]][looms[l][i]['guide'][1]]['pts']);best=None
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];s0=L[np.linalg.norm(p-np.array(near_,float),axis=1).argmin()]
    for ds in np.arange(-5,5.1,1.):
        j=min(len(p)-1,int(np.searchsorted(L,s0+ds)));q=p[j]
        for n in parts:
            h,m,_,d=tree(n).find_nearest(q.tolist(),6)
            if d is None or d>5.6 or d<.75:continue
            h=np.array(h);m=un(q-h)
            x=un(np.cross(m,(0,0,1.) if abs(m[2])<.8 else (0,1.,0)));y=np.cross(m,x);bad=0
            for a in range(8):
                o=h+.5*(x*np.cos(a*.7854)+y*np.sin(a*.7854))+m*.5;k=tree(n).ray_cast(o.tolist(),(-m).tolist(),2.);bad+=k[0] is None or abs(k[3]-.5)>.2
            for nn,(vv,tt) in nb.items():                      # nothing between the wire and the metal
                if nn==n or (vv.max(0)<np.minimum(q,h)-.3).any() or (vv.min(0)>np.maximum(q,h)+.3).any():continue
                k=tree(nn).ray_cast(q.tolist(),(-m).tolist(),d-.05) if nn in NB else (None,)
                if k[0] is not None:bad+=40
            c=bad*3+abs(ds)*.2+d*.6
            if best is None or c<best[0]:best=(c,q,h,m,n,d,bad)
    if best is None or best[6]>3:print('NO CLIP',l,i,near_,best and best[4:]);return None
    print('clip',l,i,best[4],best[2].round(1).tolist(),round(best[5],2));return dict(loom=[l,i],at=[round(float(v),3) for v in best[1]],foot=[round(float(v),3) for v in best[2]],normal=[round(float(v),3) for v in best[3]],body=best[4],hole=.62)
def along(l,i,step,parts,a=6.,b=6.):
    w,j=looms[l][i]['guide'];p=np.array(wires[w][j]['pts']);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];f,t=[float(np.interp(F if F>=0 else L[-1]+F,L,L)) if np.isscalar(F) else L[np.linalg.norm(p-np.array(F),axis=1).argmin()] for F in(looms[l][i]['from'],looms[l][i]['to'])];n=max(1,int((t-f-a-b)/step)+1);return [q for q in(clip(l,i,p[int(np.searchsorted(L,s))],parts) for s in np.linspace(f+a,t-b,n)) if q]
METAL=['body','dash_crossbar','inner_fender_right','front_pillar_left','sill_left','rear_floor','rear_quarter_inner_left','rear_bulkhead','trunk_floor','firewall','cowl','fuel_tank','rear_quarter_left']
METAL=[n for n in METAL if n in NB]
C1=along('ecu_loom_front',0,14,METAL,4,6)+along('ecu_loom_front',1,24,METAL)+along('ecu_loom_front',4,28,METAL)+along('ecu_loom_front',3,24,METAL);C2=along('ecu_loom_em',0,22,METAL,8,4);C3=along('ecu_loom_rear',0,22,METAL)+along('ecu_loom_rear',1,22,METAL)
clips={'ecu_loom_front_clips':C1,'ecu_loom_em_clips':C2,'ecu_loom_rear_clips':C3}
D=dict(wires=wires,looms=looms,clips={k:v for k,v in clips.items() if v})
import bpy
def extra(LM):
    with bpy.data.libraries.load(PARTS_TMP) as (a,b):b.objects=a.objects
    o={}
    for q in b.objects:
        o[q.name.split('.')[0]]=q
        for s_ in q.material_slots:
            m=s_.material.name.split('.')[0]
            if m!=s_.material.name and m in bpy.data.materials:s_.material=bpy.data.materials[m]
    for w in wires:                                           # the finished harnesses the wires run in, and parts they lie on
        for n in NB:
            if not re.match('(engine|ignition)_harness|(throttle_sensor|cam_sensor|crank_sensor|wastegate_valve)_(branch|lead)|pwr_loom_cabin$|wire_firewall_grommet$',n):continue
            lo,hi=NB[n][0].min(0)-.3,NB[n][0].max(0)+.3;best=None
            for s_ in wires[w]:
                for q in np.array(s_['pts']):
                    if (q<lo).any() or (q>hi).any():continue
                    h_,m_,_,d=tree(n).find_nearest(q.tolist(),s_['od']/2+.05)
                    if h_ is not None and (best is None or d<best[0]):best=(d,h_,m_,s_['od'])
            if best:JO[f'ecu.{w}.in.{n}']=dict(a=n,b=w,type='rest',at=[round(float(v),3) for v in best[1]],dir=[round(float(v),3) for v in best[2]],size=round(best[3],2),src='estimate',by='rests')
    return o,JO
M.PITCH=2.6
objs,LM,MM=M.run(D,HERE+'/../x_engine-wiring.blend',HERE+'/../anchors.json',extra,prefix='ecu')
for n,L in LM.items():
    for i,l in enumerate(L):
        r=l.R.mean(1);k=int(r.argmax());print(n,i,'len',round(l.len),'radius mean',round(float(np.median(r)),2),'max',round(float(r[k]),2),'at',round(k/len(r),2),l.c[k].round(1).tolist(),len(l.sets[k]),'wires, middle',len(l.sets[len(r)//2]))
print('tightest bends',sorted((round(S.bend(np.array(q['pts']))[0],2),n,i,S.bend(np.array(q['pts']))[1].round(1).tolist()) for n,L in wires.items() for i,q in enumerate(L) if len(q['pts'])>8)[:14])
