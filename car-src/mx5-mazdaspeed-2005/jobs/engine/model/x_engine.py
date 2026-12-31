"""What moves inside the engine: crankshaft, connecting rods, pistons, camshafts, valves, springs and spark plugs, with cylinder 1 at the top of its power stroke.
Run: ./b.sh jobs/engine/model/x_engine.py      writes work/x_engine.blend and jobs/engine/anchors.json. Export: ./b.sh model/export_area.py -- engine - 16 0
Everything below is written in the app's axes, cm (x driver's side, y up, z forward), and turned into the car's axes by A()."""
import os,sys;ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))));sys.path[:0]=[ROOT+'/model',ROOT+'/jobs/engine/model']
import json,math
import bpy,numpy as np
import anchors,fuel,gears,ports,starter
from csg import paint,union,cut,rod,pipe,loft,make
turned=lambda x,y,z:(x,-z,y)
OFF=[0,0,0];GROUP=['']
A=lambda x,y,z:turned(x+OFF[0],y+OFF[1],z+OFF[2])
P=lambda p:A(*p)
# ---- sizes. Manual: bore 83, connecting rod 132.9 between centers, piston pin 20, main journal 50, crank pin 45, lobe 44.8 high. Moss: stroke 85. The rest is estimated or taken off the 3D block, head and sprockets
BORE,STROKE,ROD,PIN,MAIN,CRANKPIN=8.3,8.5,13.29,2.0,5.0,4.5
FIRES={1:0,3:180,4:360,2:540}                                        # firing order 1-3-4-2, degrees of the crankshaft
PEAK=dict(i=470,e=250);LIFT,NOSE=.88,.8                               # when a valve is wide open after its cylinder fired; lift and tip of a lobe
CROWN,ROOF=3.8,.3                                                     # piston: from the pin to the top; roof of the cylinder above the face of the head
# ---- where everything hangs. These joints are written by hand in jobs/engine/anchors.json, all others follow from them and from spec/anchors.json
KIND=dict(i='intake',e='exhaust')
# HOME: groups that are drawn in numbers measured from one joint, which stood here then. The whole group goes along with the joint. None: read from joints in the script
HOME={'pwr_starter.starter_armature':(None,None,-44.8),'crankshaft.flywheel':(None,None,-40.8),'gearbox.gear_bearings':(None,None,-54.8),'clutch_release_cylinder.clutch_release_rod':(-18.8,-48.4,-54.4),'fuel_tank.fuel_pump':(13.6,-19.6,-212)}
ROOTS=['main_bearings.crankshaft','pwr_starter.starter_winding',*HOME,*[f'cylinder_head.{k}_camshaft' for k in KIND.values()],*[f'cylinder_head.spark_plugs.{n}' for n in FIRES],*[f'cylinder_head.{k}_valves_{n}.{i}' for k in KIND.values() for n in FIRES for i in(1,2)]]
JOBS=ROOT+'/jobs/engine/anchors.json';OLD=json.load(open(JOBS));anchors.add([])
OTHERS=['fuel_pump_relay.bracket']                                    # joints of parts here that hang on a part of another job
def place(i):p=anchors.at(i);return np.array((p.x,p.z,-p.y))            # x, y up, z forward
CRANK=tuple(place(ROOTS[0])[:2]);CAMS={k:place(f'cylinder_head.{v}_camshaft')[:2] for k,v in KIND.items()}
PLUG={n:place(f'cylinder_head.spark_plugs.{n}') for n in(1,2,3,4)};CYL=[float(PLUG[n][2]) for n in PLUG];BX=float(PLUG[1][0])
def hang(i=''):OFF[:]=[0 if h is None else float(p-h) for p,h in zip(place(i),HOME[i])] if i else [0,0,0];GROUP[0]=i
STARTER,SWITCH=tuple(place('pwr_starter.starter_armature')[:2]),tuple(place('pwr_starter.starter_winding')[:2]+(0,1.6))
GUIDE,HEAD=2.6,dict(i=1.55,e=1.4)                                    # the joint of a valve is in its guide: how far that is above the seat; radius of its head
down=lambda i:np.array((anchors.axis(i).x,anchors.axis(i).z,-anchors.axis(i).y))
SEATS={(k,n):[place(j)+down(j)*GUIDE for i in(1,2) for j in[f'cylinder_head.{v}_valves_{n}.{i}']] for k,v in KIND.items() for n in PLUG};SEAT={k:SEATS[k,1][0][:2] for k in KIND};PAIR=float(SEATS['i',1][0][2]-SEATS['i',1][1][2])/2
BASE=anchors.size('cylinder_head.intake_camshaft')/2+.3;FOOT=3.9;DECK=place('head.deck')[1]      # base circle of a lobe; foot of a spring from the seat of its valve
mats={}
def mat(n,c,metal,rough):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;mats[n]=m
mat('in_forged',(.17,.17,.18),.75,.5);mat('in_ground',(.62,.62,.63),.95,.22);mat('in_alloy',(.6,.6,.6),.75,.42);mat('in_ring',(.07,.07,.075),.6,.45);mat('in_spring',(.3,.34,.42),.8,.35);mat('in_ceramic',(.86,.86,.83),0,.25);mat('in_zinc',(.55,.55,.52),.85,.35)
R=lambda a,b,r,m,n=48,r2=-1:paint(rod(P(a),P(b),r,n,r2),m)
def plate(pts,z0,z1,m):return paint(loft([[A(x,y,z) for x,y in pts] for z in(z0,z1)]),m)
arc=lambda c,r,a,b,n:[(c[0]+r*math.cos(t),c[1]+r*math.sin(t)) for t in np.linspace(a,b,n)]
sc=bpy.context.scene;out={}
def part(n,mt,*g):out[n]=make(n,union(g),mt,sc.collection,mats)
wrap=lambda o:min(o%720,720-o%720)
def lift(kind,n):
    o=wrap(FIRES[n]+PEAK[kind]);return LIFT*math.cos(math.radians(o*.67))**1.5 if o<134 else 0
cx,cy=CRANK
# ---- crankshaft
mains=[-3.6]+[(a+b)/2 for a,b in zip(CYL,CYL[1:])]+[-39.6]
g=[R((cx,cy,z-1.3),(cx,cy,z+1.3),MAIN/2,'in_ground') for z in mains]+[R((cx,cy,-3),(cx,cy,-.2),1.95,'in_ground'),R((cx,cy,-1),(cx,cy,3.2),1.4,'in_ground'),R((cx,cy,-40.8),(cx,cy,-39),4.0,'in_ground')]
for n,z in enumerate(CYL,1):
    q=math.radians(90-FIRES[n]);e=(cx+STROKE/2*math.cos(q),cy+STROKE/2*math.sin(q));g.append(R((*e,z-1.75),(*e,z+1.75),CRANKPIN/2,'in_ground'))
    web=arc(e,2.75,q-1.35,q+1.35,17)+arc((cx,cy),5.2,q+math.pi-1.05,q+math.pi+1.05,25)
    g+=[plate(web,z+a,z+b,'in_forged') for a,b in((-3.2,-1.7),(1.7,3.2))]
part('crankshaft','in_forged',*g)
SHELLS=[(-4.1,.45),*((z,1) for z in mains[1:4]),(-38.85,.45)]      # inside the end walls of the block
part('main_bearings','in_alloy',*[R((cx,cy,z-w),(cx,cy,z+w),3.4,'in_alloy')-rod(A(cx,cy,z-2),A(cx,cy,z+2),MAIN/2+.02,48) for z,w in SHELLS])
# ---- connecting rods and pistons
for n,z in enumerate(CYL,1):
    q=math.radians(90-FIRES[n]);e=np.array((cx+STROKE/2*math.cos(q),cy+STROKE/2*math.sin(q)));t=np.array((cx,cy+STROKE/2*math.sin(q)+ROD));d=(t-e)/ROD;w=np.array((d[1],-d[0]))
    c=lambda a,s:tuple(e+d*a+w*s)
    big=[R((*e,z-1.15),(*e,z+1.15),2.85,'in_forged')]+[plate([c(-1.5,s*2.0),c(-1.5,s*2.75),c(1.5,s*2.75),c(1.5,s*2.0)],z-.95,z+.95,'in_forged') for s in(-1,1)]
    beam=[plate([c(2.4,-1.35),c(2.4,1.35),c(ROD-1.1,.95),c(ROD-1.1,-.95)],z-.8,z+.8,'in_forged'),R((*t,z-1.2),(*t,z+1.2),1.5,'in_forged')]
    slots=[rod(A(0,0,0),A(0,0,.001),.001)]
    body=cut(union(big+beam),[plate([c(3.6,-.85),c(3.6,.85),c(ROD-2.2,.55),c(ROD-2.2,-.55)],z+s*.35,z+s*2,'in_forged') for s in(-1,1)]+[rod(A(*e,z-3),A(*e,z+3),CRANKPIN/2+.02,48),rod(A(*t,z-3),A(*t,z+3),PIN/2+.01,32),plate([c(-.03,-4),c(.03,-4),c(.03,4),c(-.03,4)],z-3,z+3,'in_forged')])
    # the slit is where the cap comes off: the two bolts hold it
    bolts=[R((*c(-2.05,s*2.38),z),(*c(1.35,s*2.38),z),.36,'in_zinc',16) for s in(-1,1)]+[R((*c(-2.1,s*2.38),z),(*c(-1.5,s*2.38),z),.62,'in_zinc',6) for s in(-1,1)]
    part(f'connecting_rods_{n}','in_forged',body,*bolts)
    x=BX-.1;r=BORE/2-.13;top=t[1]+CROWN;pin=t[1]
    p=cut(R((x,pin-1.9,z),(x,top,z),r,'in_alloy',72),[R((x,pin-3,z),(x,top-1.1,z),r-.55,'in_alloy',56),rod(A(x,pin,z-5),A(x,pin,z+5),PIN/2,32)]+[R((x,top-h,z),(x,top-h-.16,z),r+1,'in_ring',72)-rod(A(x,top-h+1,z),A(x,top-h-2,z),r-.16,72) for h in(.55,1.05,1.6)])
    inner=rod(A(x,pin-3,z),A(x,top-.6,z),r-.1,56)
    boss=[(R((x,pin,z+s*1.35),(x,pin,z+s*4.0),1.75,'in_alloy',32)^inner)-rod(A(x,pin,z-5),A(x,pin,z+5),PIN/2,32) for s in(-1,1)]
    rings=[R((x,top-h,z),(x,top-h-.16,z),r+.05,'in_ring',72)-rod(A(x,top-h+1,z),A(x,top-h-2,z),r-.2,72) for h in(.55,1.05,1.6)]
    part(f'pistons_{n}','in_alloy',p,*boss,*rings,R((x,pin,z-3.5),(x,pin,z+3.5),PIN/2,'in_ground',32))
# ---- camshafts, and the valves they press down through a tappet
for k,name in(('i','intake'),('e','exhaust')):
    C=np.array(CAMS[k]);S=np.array(SEAT[k]);L=np.linalg.norm(C-S);u=(C-S)/L
    g=[R((*C,-40),(*C,-3.05),1.15,'in_forged',32)]+[R((*C,z-.9),(*C,z+.9),1.5,'in_ground') for z in(-3.95,*[(a+b)/2 for a,b in zip(CYL,CYL[1:])],-39.2)]
    for n,z in enumerate(CYL,1):
        a=math.atan2(-u[1],-u[0])+math.radians((FIRES[n]+PEAK[k])%720/2);tip=C+(BASE+LIFT-NOSE)*np.array((math.cos(a),math.sin(a)));h=math.acos((BASE-NOSE)/(BASE+LIFT-NOSE))
        lobe=arc(tip,NOSE,a-h,a+h,13)+arc(C,BASE,a+h,a-h+2*math.pi,37);g+=[plate(lobe,z+s*PAIR-.65,z+s*PAIR+.65,'in_ground') for s in(-1,1)]
        l=lift(k,n);v=[];sp=[]
        for s in(-1,1):
            at=lambda h,z=z+s*PAIR:(*(S+u*h),z)
            tap=L-BASE-l
            v+=[R(at(-l),at(-l+.16),HEAD[k],'in_ground'),R(at(-l+.15),at(-l+.95),HEAD[k],'in_ground',48,.32),R(at(-l+.3),at(tap-.2),.3,'in_ground',20)]
            v.append(R(at(tap-1.5),at(tap),1.45,'in_ground')-rod(P(at(tap-2)),P(at(tap-.28)),1.28,40))
            lo,hi=np.array(at(FOOT)),np.array(at(tap-.3-.17));f=np.cross((*u,0),(0,0,1.));T=np.linspace(0,1,5*18+1)
            sp.append(paint(pipe([P(lo+(hi-lo)*t+.98*(f*math.cos(2*math.pi*5*t)+np.array((0,0,1.))*math.sin(2*math.pi*5*t))) for t in T],.17,8,raw=True),'in_spring'))
        part(f'{name}_valves_{n}','in_ground',*v);part(f'{name}_valve_springs_{n}','in_spring',*sp)
    part(f'{name}_camshaft','in_forged',*g)
    print(name,'slide',[round(-float(q),4) for q in u],'spring foot',[round(float(q)/10,4) for q in S+u*FOOT],'long',round((L-BASE-.47-FOOT)/10,4),'peaks',{n:(FIRES[n]+PEAK[k])%720 for n in FIRES})
# ---- spark plugs
g=[]
for z in CYL:
    y=lambda h:(BX,h,z)
    g+=[R(y(-10.6),y(-11.8),.32,'in_zinc',20),R(y(-11.7),y(-16.6),.5,'in_ceramic',28),R(y(-16.5),y(-17.6),.92,'in_zinc',6),R(y(-17.5),y(-21.7),.69,'in_zinc',32),R(y(-21.6),y(-22.1),.24,'in_ceramic',20),R(y(-22),y(-22.25),.13,'in_ground',12)]
    g.append(paint(pipe([A(BX+.55,-21.6,z),A(BX+.55,-22.2,z),A(BX+.4,-22.42,z),A(BX-.12,-22.42,z)],.1,8),'in_zinc'))
part('spark_plugs','in_zinc',*g)
# ---- ports, and cylinder 1 cut open
E=dict(z=CYL[0],pair=PAIR,bore=BX-.1,radius=BORE/2,roof=DECK+ROOF,seat=SEAT,cam={k:np.array(v) for k,v in CAMS.items()},valve=HEAD,foot=FOOT,reach=BASE+LIFT)
WAYS,TIP,MEET=ports.build(part,mat,R,plate,A,E)
INSIDE=starter.build(part,mat,R,plate,A,CRANK,STARTER,SWITCH,hang);fuel.build(part,mat,R,plate,A,hang);BOX=gears.build(part,mat,R,starter.sorted_plate(plate),A,CRANK,hang);hang();print(INSIDE,BOX)
# ---- how the parts hold each other
J={}
def joint(a,b,t,at,d,size,by,src='estimate',id='',on='',**x):
    k=f'{a}.{b}{id}'
    if k in ROOTS:J[k]=OLD[k];return
    on=on or GROUP[0]
    J[k]={'a':a,'b':b,'type':t,**({'on':on} if on else {}),'at':[round(float(v-w),3) for v,w in zip(P(at),anchors.at(on) if on else (0,0,0))],'dir':[round(float(v),4) for v in turned(*d)],'size':size,'src':src,'by':by,**x}
Z=(0,0,1);[joint('engine_block','main_bearings','face',(cx,cy+3.45,z),(0,-1,0),2,'itself',id=f'.{i}',on='engine_block.crank_pulley_lock_bolt',open=False) for i,(z,_) in enumerate(SHELLS,1)];joint('main_bearings','crankshaft','bore',(cx,cy,mains[2]),Z,MAIN,'itself','manual overhaul')
for n,z in enumerate(CYL,1):
    q=math.radians(90-FIRES[n]);e=(cx+STROKE/2*math.cos(q),cy+STROKE/2*math.sin(q));joint('crankshaft',f'connecting_rods_{n}','bore',(*e,z),Z,CRANKPIN,'itself','manual overhaul',on=ROOTS[0]);joint(f'connecting_rods_{n}',f'pistons_{n}','bore',(cx,e[1]+ROD,z),Z,PIN,'itself','manual overhaul',on=ROOTS[0])
for k,name in(('i','intake'),('e','exhaust')):
    C=np.array(CAMS[k]);S=np.array(SEAT[k]);u=(C-S)/np.linalg.norm(C-S);joint('cylinder_head',f'{name}_camshaft','bore',(*C,(CYL[0]+CYL[1])/2),Z,3.0,'itself')
    for n,z0 in enumerate(CYL,1):
     for i,z in((1,z0+PAIR),(2,z0-PAIR)):joint(f'{name}_camshaft',f'{name}_valves_{n}','rest',(*(C-u*(BASE+lift(k,n))),z),(*-u,0),1.5,'itself',id=f'.{i}',on=f'cylinder_head.{name}_camshaft');joint('cylinder_head',f'{name}_valves_{n}','bore',(*S,z),(*-u,0),0,'itself',id=f'.{i}');joint(f'{name}_valves_{n}',f'{name}_valve_springs_{n}','rest',(*(C-u*(BASE+lift(k,n)+.3)),z),(*-u,0),2.0,'itself',id=f'.{i}',on=f'cylinder_head.{name}_valves_{n}.{i}')
[joint('cylinder_head','spark_plugs','thread',(BX,-17.6,z),(0,-1,0),1.4,'itself',id=f'.{n}') for n,z in enumerate(CYL,1)]
ports.joints(joint,E,TIP);starter.joints(joint,CRANK,STARTER,SWITCH,hang);fuel.joints(joint,hang);gears.joints(joint,CRANK,hang);hang()
J.update({k:OLD[k] for k in OTHERS})
json.dump(J,open(ROOT+'/jobs/engine/anchors.json','w'),indent=1)
json.dump({'solid':[n for n in out if n.startswith(('crankshaft','connecting','pistons','flywheel')) or n.endswith('camshaft')],'set':[n for n in out if 'valve' in n or n in('main_bearings','spark_plugs') or n.startswith(('starter_','clutch_','fuel_','gear_'))]},open(ROOT+'/jobs/engine/kinds.json','w'),indent=1)
for o in out.values():o['sys']='engine'
os.makedirs(ROOT+'/work',exist_ok=True);bpy.data.libraries.write(ROOT+'/work/x_engine.blend',set(out.values()),fake_user=True,compress=True)
# ---- the same places for the app: dm from the middle of the crankshaft
q=lambda p:[round(float(p[0]-cx)/10,4),round(float(p[1]-cy)/10,4)]
def valve(k):C,S=E['cam'][k],SEAT[k];L=np.linalg.norm(C-S);u=(C-S)/L;return dict(slide=[*(round(-float(v),4) for v in u),0],foot=[*q(S+u*FOOT),0],long=round((L-BASE-.47-FOOT)/10,4),high=LIFT/10,peak=PEAK[k])
port=lambda k:dict(pair=round(PAIR/10,4),way=[[*q(w),round(w[2]/10,3),w[3]] for w in WAYS[k]])
D=dict(at=[round(cx/10,4),round(cy/10,4),0],cylinders=[round(z/10,4) for z in CYL],counter=[*map(float,BOX['counter']),0],idler=[*map(float,BOX['idler']),0],shift=BOX['moves'],starter=[round(float(v)/10,4) for v in STARTER]+[0],fork=[round(float(v)/10,4) for v in(SWITCH[0],INSIDE['fork_pivot'],place('pwr_starter.starter_armature')[2]+6.95)],cams={KIND[k]:[round(float(v)/10,4) for v in CAMS[k]]+[0] for k in KIND},valves={KIND[k]:valve(k) for k in KIND},burn=dict(x=round((BX-.1-cx)/10,4),radius=round(BORE/20,4),crown=CROWN/10,roof=q((0,DECK+ROOF))[1],plug=q((0,DECK-.2))[1],**{'in':dict(port('i'),tip=q(TIP),meet=q(MEET)),'out':port('e')}))
APP=os.environ.get('CAR') or ROOT.replace('car-src','cars');open(APP+'/data/engine/inside.js','w').write('// Written by jobs/engine/model/x_engine.py from the joints of the 3D model. Change it there. dm: driver\'s side, up\nexport default '+json.dumps(D,indent=1)+';\n')
print(len(out),'objects',sum(len(o.data.polygons) for o in out.values()),'triangles')
