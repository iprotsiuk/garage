"""What moves inside the engine: crankshaft, connecting rods, pistons, camshafts, valves, springs and spark plugs, with cylinder 1 at the top of its power stroke.
Run: ./b.sh jobs/engine/model/x_engine.py      writes work/x_engine.blend and jobs/engine/anchors.json. Export: ./b.sh model/export_area.py -- engine - 16 0
Everything below is written in the app's axes, cm (x driver's side, y up, z forward), and turned into the car's axes by A()."""
import os,sys;ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))));sys.path[:0]=[ROOT+'/model',ROOT+'/jobs/engine/model']
import json,math
import bpy,numpy as np
import fuel,gears,starter
from csg import paint,union,cut,rod,pipe,loft,make
A=lambda x,y,z:(x,-z,y)
P=lambda p:A(*p)
# ---- sizes. Manual: bore 83, connecting rod 132.9 between centers, piston pin 20, main journal 50, crank pin 45, lobe 44.8 high. Moss: stroke 85. The rest is estimated or taken off the 3D block, head and sprockets
BORE,STROKE,ROD,PIN,MAIN,CRANKPIN=8.3,8.5,13.29,2.0,5.0,4.5
CRANK=(.7,-44.5);CAMS=dict(i=(-5.35,-13.65),e=(7.4,-13.6))
CYL=[-8.1,-17.1,-26.1,-35.1];BX=.8                                    # middles of the four bores
FIRES={1:0,3:180,4:360,2:540}                                        # firing order 1-3-4-2, degrees of the crankshaft
PEAK=dict(i=470,e=250);BASE,LIFT,NOSE=1.8,.88,.8                      # when a valve is wide open after its cylinder fired; base circle, lift and tip of a lobe
SEAT=dict(i=(BX-1.95,-22.0),e=(BX+1.95,-22.0));HEAD=dict(i=1.55,e=1.4);PAIR=1.75
CROWN=3.8                                                             # piston: from the pin to the top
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
            lo,hi=np.array(at(2.9)),np.array(at(tap-.3-.17));f=np.cross((*u,0),(0,0,1.));T=np.linspace(0,1,5*18+1)
            sp.append(paint(pipe([P(lo+(hi-lo)*t+.98*(f*math.cos(2*math.pi*5*t)+np.array((0,0,1.))*math.sin(2*math.pi*5*t))) for t in T],.17,8,raw=True),'in_spring'))
        part(f'{name}_valves_{n}','in_ground',*v);part(f'{name}_valve_springs_{n}','in_spring',*sp)
    part(f'{name}_camshaft','in_forged',*g)
    print(name,'slide',[round(-float(q),4) for q in u],'spring foot',[round(float(q)/10,4) for q in S+u*2.9],'long',round((L-BASE-.47-2.9)/10,4),'peaks',{n:(FIRES[n]+PEAK[k])%720 for n in FIRES})
# ---- spark plugs
g=[]
for z in CYL:
    y=lambda h:(BX,h,z)
    g+=[R(y(-10.6),y(-11.8),.32,'in_zinc',20),R(y(-11.7),y(-16.6),.5,'in_ceramic',28),R(y(-16.5),y(-17.6),.92,'in_zinc',6),R(y(-17.5),y(-21.7),.69,'in_zinc',32),R(y(-21.6),y(-22.1),.24,'in_ceramic',20),R(y(-22),y(-22.25),.13,'in_ground',12)]
    g.append(paint(pipe([A(BX+.55,-21.6,z),A(BX+.55,-22.2,z),A(BX+.4,-22.42,z),A(BX-.12,-22.42,z)],.1,8),'in_zinc'))
part('spark_plugs','in_zinc',*g)
print(starter.build(part,mat,R,plate,A,CRANK));fuel.build(part,mat,R,plate,A);print(gears.build(part,mat,R,starter.sorted_plate(plate),A,CRANK))
# ---- how the parts hold each other
J={}
def joint(a,b,t,at,d,size,by,src='estimate',id='',**x):J[f'{a}.{b}{id}']={'a':a,'b':b,'type':t,'at':[round(float(v),3) for v in P(at)],'dir':[round(float(v),4) for v in P(d)],'size':size,'src':src,'by':by,**x}
Z=(0,0,1);[joint('engine_block','main_bearings','face',(cx,cy+3.45,z),(0,-1,0),2,'itself',id=f'.{i}',open=False) for i,(z,_) in enumerate(SHELLS,1)];joint('main_bearings','crankshaft','bore',(cx,cy,mains[2]),Z,MAIN,'itself','manual overhaul')
for n,z in enumerate(CYL,1):
    q=math.radians(90-FIRES[n]);e=(cx+STROKE/2*math.cos(q),cy+STROKE/2*math.sin(q));joint('crankshaft',f'connecting_rods_{n}','bore',(*e,z),Z,CRANKPIN,'itself','manual overhaul');joint(f'connecting_rods_{n}',f'pistons_{n}','bore',(cx,e[1]+ROD,z),Z,PIN,'itself','manual overhaul')
for k,name in(('i','intake'),('e','exhaust')):
    C=np.array(CAMS[k]);S=np.array(SEAT[k]);u=(C-S)/np.linalg.norm(C-S);joint('cylinder_head',f'{name}_camshaft','bore',(*C,(CYL[0]+CYL[1])/2),Z,3.0,'itself')
    for n,z0 in enumerate(CYL,1):
     for i,z in((1,z0+PAIR),(2,z0-PAIR)):joint(f'{name}_camshaft',f'{name}_valves_{n}','rest',(*(C-u*(BASE+lift(k,n))),z),(*-u,0),1.5,'itself',id=f'.{i}');joint(f'{name}_valves_{n}',f'{name}_valve_springs_{n}','rest',(*(C-u*(BASE+lift(k,n)+.3)),z),(*-u,0),2.0,'itself',id=f'.{i}')
[joint('cylinder_head','spark_plugs','thread',(BX,-17.6,z),(0,-1,0),1.4,'itself',id=f'.{n}') for n,z in enumerate(CYL,1)]
starter.joints(joint,CRANK);fuel.joints(joint);gears.joints(joint,CRANK)
json.dump(J,open(ROOT+'/jobs/engine/anchors.json','w'),indent=1)
json.dump({'solid':[n for n in out if n.startswith(('crankshaft','connecting','pistons','flywheel')) or n.endswith('camshaft')],'set':[n for n in out if 'valve' in n or n in('main_bearings','spark_plugs') or n.startswith(('starter_','clutch_','fuel_','gear_'))]},open(ROOT+'/jobs/engine/kinds.json','w'),indent=1)
for o in out.values():o['sys']='engine'
os.makedirs(ROOT+'/work',exist_ok=True);bpy.data.libraries.write(ROOT+'/work/x_engine.blend',set(out.values()),fake_user=True,compress=True)
print(len(out),'objects',sum(len(o.data.polygons) for o in out.values()),'triangles')
