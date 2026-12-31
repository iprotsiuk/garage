"""Engine computer wiring: every wire from terminal to terminal -> x_engine-wiring.blend and anchors.json, one folder up.
Run after ./check_all.sh has built the car:  python3 routes.py [rounds of the solver, 240]
Ends come from the joints and connectors of the parts they plug into. The way between them is looked for in the free space of the car (way.py), each wire gets
its own place in the bundle from ../../lights/model/zones/bay/solve.py, and mesh.py there makes wires, tape and clips. cm, car axes."""
import os,sys,json,pickle
HERE=os.path.dirname(os.path.abspath(__file__));R_=HERE+'/../../..';Z=HERE+'/../../lights/model/zones'
sys.path[:0]=[HERE,R_+'/model',Z,Z+'/bay']
import numpy as np,anchors,way
from mathutils.bvhtree import BVHTree
A_=lambda *v:np.array(v,float);un=lambda v:np.array(v,float)/np.linalg.norm(v)
at=lambda i:np.array(anchors.at(i));axis=lambda i:np.array(anchors.axis(i))
W=json.load(open(HERE+'/wiring.json'));LINES={l['id']:np.array(l['path'],float) for l in json.load(open(R_+'/spec/lines.json'))}
NB=way.car();TREE={}
def tree(n):
    if n not in TREE:TREE[n]=BVHTree.FromPolygons(NB[n][0].tolist(),NB[n][1].tolist())
    return TREE[n]
def closed(s,n):
    """cells of a space inside a closed part, seen from above: between the first and the last wall"""
    w=np.zeros(s.N,bool);v=NB[n][0];lo,hi=v.min(0),v.max(0)
    for i in range(s.N[0]):
        for j in range(s.N[1]):
            x,y=s.lo[:2]+(np.array([i,j])+.5)*s.h
            if not(lo[0]<x<hi[0] and lo[1]<y<hi[1]):continue
            a=tree(n).ray_cast((x,y,hi[2]+1),(0,0,-1))[0];b=tree(n).ray_cast((x,y,lo[2]-1),(0,0,1))[0]
            if a is not None and b is not None:k0,k1=[int((q-s.lo[2])/s.h) for q in(b[2],a[2])];w[i,j,max(k0,0):max(k1+1,0)]=True
    return w
def onto(part,p,d):
    """where a ray from p along d meets a part, and the way out of the metal there"""
    h,n,_,_=tree(part).ray_cast(list(map(float,p)),list(map(float,d)),30.)
    if h is None:raise SystemExit(f'{part} is not where it was: {p}')
    n=np.array(n);return np.array(h),n if n@np.array(d)<0 else -n
# ================================================================ places on the parts
P={};K=np.r_[[at('body.engine_harness'),at('body.engine_harness')-A_(0,1.5,-.1)],LINES['engine_harness'][1:]];near=lambda L,p:int(np.linalg.norm(L-p,axis=1).argmin())
rail=at('rail')
for k in(1,2,3,4):                                                          # connector of an injector: 2.75 cm from the rail on its axis, as in model/sys_vacuum_fuel.py
    c=at(f'head.injector.{k}');u=axis(f'head.injector.{k}');P[f'socket{k}']=c+u*((A_(rail[0],c[1],rail[2])-c)@u-2.75)
bend=K[near(K,K[-1]+A_(0,6.4,4))];P['x14']=bend+A_(-.35,.3,-3.4);P['x15']=bend+A_(1.1,-3.3,-5.7)         # both hang below the front end of the engine harness
P['g5'],P['g5n']=onto('intake_manifold',bend+A_(-4.85,3.55,-7),(0,0,1));P['g9'],P['g9n']=onto('cylinder_head',at('head.injector.4')+A_(4.8,11,.9),(0,-1,0))
v=NB['fuel_pump_relay'][0];rl=(v.min(0)+v.max(0))/2;P['relay_tab']=A_(rl[0],v[v[:,2]>v[:,2].max()-.1][:,1].max(),v[:,2].max()-.85);P['relay_seat'],P['relay_seat_n']=onto('pedal_column_support',rl+A_(-.1,8.4,7),(0,0,-1))
# ================================================================ connectors of others: hole = .3 behind the mouth
CAV={}
def cav(n,out,**c):CAV.setdefault(n,{'out':out,'cavities':{}})['cavities'].update({k.replace('_','/'):list(v) for k,v in c.items()})
G4=dict(L_R=(84.06,-4.45),L_O=(84.06,-1.98),W_R=(83.4,-3.45),B_W=(85.26,-3.73),R_W=(84.78,-3.73),W_L=(86.95,-3.45))        # X-04, manual 3577: our cells of its grid
J=json.load(open(HERE+'/../../power/anchors.json'));mate=A_(*J['cabin.pwr.x04.plug']['at']);x8=A_(*J['bay.pwr_x08.plug']['at']);pcm={k:A_(*J[f'cabin.pwr.pcm_plug.{k}']['at']) for k in(2,3,4)}
for n,s in(('pwr_x04_f',-1),('pwr_x04_em',1)):cav(n,[s,0,0],**{k:(mate[0]+2.4*s,y,z) for k,(y,z) in G4.items()})
G8=dict(W_R=(.24,1.18),W_L=(-.24,1.18),L_O=(-.24,-2.1))                                                                                   # X-08, manual 3578
for n,s in(('pwr_x08_f',-1),('pwr_x08_e',1)):cav(n,[0,s,0],**{k:(x8[0]+x,x8[1]+2.5*s,x8[2]+z) for k,(x,z) in G8.items()})
def pin(c,col,row,cols):return pcm[c]+A_(-(.42-.42*row),1.4,-(col-(cols-1)/2)*.3)                                                       # engine computer, manual 2337: column from the right, row from the top
for k,(c,col,row,cols) in dict(R_W=(2,1,0,6),Y_G=(2,2,0,6),Y_R=(2,3,0,6),V_G=(2,4,0,6),Y_B=(2,5,0,6),B=(3,8,0,9),V_W=(3,0,1,9),GY_L=(3,1,1,9),L_O=(3,6,1,9),B_R=(3,8,1,9),B_Y=(3,6,2,9),BR_W=(3,7,2,9),W_R=(4,0,0,12),B_L=(4,11,0,12),L_R=(4,0,1,12),P=(4,3,1,12),B_W=(4,5,1,12)).items():cav('pwr_pcm_plug',[0,1,0],**{k:pin(c,col,row,cols)})
cz=json.load(open(Z+'/cabin/cavities.json'));fb=cz['wire_fuse_block']['cavities'];cav('wire_fuse_block',[0,-1,0],L_R=A_(*fb['L/R'])+A_(-.24,0,0),B_W=A_(*fb['O'])+A_(2.66,0,0))   # ROOM and ENGINE fuses, manual 3576
x7=cz['wire_x07_f']['cavities'];q=(A_(*x7['L/R'])+A_(*x7['G']))/2;cav('wire_x07_f',[0,-1,0],R_L=q);cav('wire_x07_rear',[0,1,0],R_L=q+A_(0,5.0,0))
f0=v=NB['fuse_box'][0];o=A_(-58.25,35.75);z0=onto('fuse_box',(o[0],o[1]+.6,-14),(0,0,1))[0][2];cav('fuse_box',[0,0,-1],L_O=(o[0]-.9,o[1]+.9,z0),W_R=(o[0]-.35,o[1]+.95,z0),W_L=(o[0]+.2,o[1]+.95,z0))
zr=NB['fuel_pump_relay'][0][:,2].min();cav('fuel_pump_relay',[0,0,-1],W_L=(rl[0]-.75,rl[1]-.6,zr),W_L2=(rl[0]+.75,rl[1]-.6,zr),R_W=(rl[0]-.75,rl[1]+.6,zr),R_L=(rl[0]+.75,rl[1]+.6,zr))
v=NB['fuel_pump_cover'][0];cav('fuel_pump_cover',[1,0,0],R_L=(12.1,209.28,-18.33),B=(12.1,209.7,-18.33));cav('maf_sensor',[-1,0,0],W_R=(24.5,-.35,-3.3),P=(24.5,.05,-3.3),B_L=(24.5,.5,-3.3))
cr=json.load(open(Z+'/back/cavities.json'))['lamp_ground_rear'];cav('lamp_ground_rear',cr['out'],B=(A_(*cr['cavities']['B@lamp_rear_ground_left'])+A_(*cr['cavities']['B@lamp_trunk_switch_ground']))/2+.3*A_(*cr['stud_out']))
# ================================================================ ways
NODE={};SEC={}
def sec(n,pts,first=None,last=None):
    """name the points of a stretch; first and last = names of points it shares with another one"""
    k=[first or f'{n}0']+[f'{n}{i}' for i in range(1,len(pts)-1)]+[last or f'{n}{len(pts)-1}']
    for a,p in zip(k,pts):NODE.setdefault(a,np.array(p,float))
    SEC[n]=k;return k
F_='engine_harness|ignition_harness|throttle_sensor_branch|cam_sensor_lead|crank_sensor_lead'
bay=way.Space(NB,(-70,22,-26),(-46,66,0),.35);cab=way.Space(NB,(-70,50,-45),(70,100,2),.5)
m8f=x8+A_(0,-3.8,0);m8e=x8+A_(0,3.6,.6);g=at('body.engine_harness');GR=A_(-61.05,54,-17.4)                    # beside the finished wires in the passenger's grommet
sec('A',bay.way([A_(o[0]-.35,o[1]+.9,z0-1.),m8e],(.6,.4),name='A'));sec('B',bay.way([m8f,GR+A_(0,-4.,.1),GR+A_(0,4.5,0)],(.8,.6,.35),name='B'))
te=mate+A_(-4.,-.6,.1);bar=lambda x,y,z:tuple(BAR+A_(x,y,z));q=J['cabin.pwr.x04_bracket.bar'];BAR=(A_(*q['at'])-1.9*A_(*q['dir']))*A_(0,1,1)                       # middle of the crossbar
sec('B2',cab.way([GR+A_(0,4.5,0),bar(-51,-8.2,.8),bar(19,-7.2,1.8),bar(47,-6.2,3.2),te],(.9,.7,.5,.35),name='B2'),first=SEC['B'][-1],last='TE');cab.block(np.array([NODE[k] for k in SEC['B2']][:-2]),.7)
fuse=A_(*CAV['wire_fuse_block']['cavities']['B/W'])+A_(-1.6,-1.5,-2.2);sec('C',cab.way([fuse,te],(.6,.45,.35),name='C'),last='TE')
r0=A_(rl[0],rl[1],zr-1.6);sec('D',cab.way([r0,te],(.8,.6,.45),name='D'),last='TE')
kd=next(k for k in SEC['D'] if NODE[k][1]>75);kc=[k for k in SEC['C'] if NODE[k][2]<-19][-1];sec('E',cab.way([NODE[kd],NODE[kc]],(.6,.45,.35),name='E'),first=kd,last=kc)
for s_,r in(('C',.55),('D',.5),('E',.4)):cab.block(np.array([NODE[k] for k in SEC[s_]][1:-2]),r)
sill=way.Space(NB,(60,64,-49),(72,197,-14),.2);a_,b_=sill.i((66.7,84,-49)),sill.i((71.9,172,-15));sill.w[a_[0]:b_[0],a_[1]:b_[1],a_[2]:b_[2]]=True;sill.D=way.edt(~sill.w)*sill.h
x7f=A_(*CAV['wire_x07_f']['cavities']['R/L'])+A_(0,-1.3,0);sec('S',sill.way([NODE[kc],(65.95,130,-47.0),x7f],(.4,.3,.2),name='S'),first=kc)
# emission harness: X-04 and the engine computer to the firewall, along the crossbar
g0=g+A_(0,3.4,0);tr=[g0,bar(10,-10.2,-1.2),bar(38.8,-7,-3.6),bar(58.4,-9.4,-4.6)];sec('T',cab.way(tr,(1.2,1.0,.8,.6),name='T'),first='G0',last='J');cab.block(np.array([NODE[k] for k in SEC['T']][:-1]),.8)
em=mate+A_(4.,-.3,.1);sec('V',cab.way([em,NODE['J']],(.8,.6,.45,.35),name='V'),last='J')
pc=pcm[2]+A_(0,4.3,-.3);sec('U',cab.way([NODE['J'],pc],(1.,.8,.6,.45,.35),name='U'),first='J',last='PC2')
for c in(3,4):NODE[f'PC{c}']=pcm[c]+A_(0,4.3,1.2)
SEC['U']+=['PC3','PC4']
cab.block(np.array([NODE[k] for k in SEC['U']]),.7)
# joint connector X-16: the nearest free place beside the harness behind the dash
c=np.argwhere(cab.D>1.3)*cab.h+cab.lo+cab.h/2;j_=NODE['J'];t=(c[:,0]<j_[0]-3)&(c[:,0]>j_[0]-22);c=c[t];d=np.linalg.norm(c-(j_+A_(-9,0,0)),axis=1);c=c[d.argsort()];P['x16']=c[0]-A_(.9,0,0);P['x16_out']=(1,0,0);x16n=c[0]+A_(1.6,0,0);jt=SEC['T'][int(np.argmin([np.linalg.norm(NODE[k]-x16n) for k in SEC['T']]))];print('X-16 at',P['x16'],'joins',jt,NODE[jt])
sec('X',[x16n,NODE[jt]],last=jt)
# engine bay: inside the finished engine harness and its branches, then on their own
i9=near(K,LINES['ignition_harness_branch'][0]);KT=np.r_[K[:1],way.thin(K[1:],.3)];kn=sec('K',KT[1:],first='K0');near_=lambda p:SEC['K'][int(np.argmin([np.linalg.norm(NODE[k]-p) for k in SEC['K']]))]
NODE['KI']=K[i9];kb=[k for k in SEC['K'] if NODE[k][1]>K[i9][1]+.5]
ig=way.thin(LINES['ignition_harness_branch'],.15);sec('I',ig[1:-1]);EF=way.thin(LINES['engine_harness_front'],.25);sec('F',EF)
cm=LINES['cam_sensor_lead'];ck=LINES['crank_sensor_lead'];sec('CM',way.thin(cm,.15)[::-1][:-1]);sec('CK',way.thin(ck,.15)[::-1][:-1])
fx=lambda x:[k for k in SEC['F'] if NODE[k][0]<=x]
eng=way.Space(NB,(-30,-14,-34),(36,54,4),.35,exc=F_);maf=A_(23.,-.0,-3.5);ma=fx(15.)[-1]
sec('M',eng.way([NODE[ma],maf],(.8,.6,.45,.35),name='M'),first=ma)
x14,x15=P['x14'],P['x15'];kx=near_(bend+A_(0,1.8,0));ex=eng;ex2=way.Space(NB,(-30,-14,-34),(4,54,4),.35)
box=lambda s,o,b:s.mark(np.stack(np.meshgrid(*[np.arange(p-q,p+q+.01,s.h/2) for p,q in zip(o,b)],indexing='ij'),-1).reshape(-1,3))
for s_ in(ex,ex2):
    box(s_,x14,(1.8,1.25,.8));box(s_,x15,(1.8,.75,.75));s_.D=way.edt(~s_.w)*s_.h
sec('Q',ex.way([NODE[kx],x14+A_(2.7,0,0)],(.5,.35),name='Q'),first=kx);sec('Q5',ex.way([NODE[SEC['K'][-3]],x15+A_(2.6,0,0)],(.4,.3),name='Q5'),first=SEC['K'][-3])
sec('G5',ex2.way([P['g5']+.5*P['g5n']+3*un(np.cross(np.cross(P['g5n'],(1,0,0)),P['g5n'])),x14+A_(-2.6,1.6,1.9)],(.5,.35,.25),name='G5'))
sec('G5k',ex.way([NODE[SEC['G5'][-1]],NODE[kx]],(.4,.3,.2),name='G5k'),first=SEC['G5'][-1],last=kx)
low=A_(-4.3,0,-2.65);v0=x14+A_(-2.7,0,0);inj=[P[f'socket{k}']+low for k in(1,2,3,4)];lm=ex2.way([v0,inj[0]],(.7,.5,.35),name='N0');sec('N',lm,last='IN1')
for k in(2,3,4):sec(f'N{k}',ex2.way([inj[k-2],inj[k-1]],(.8,.6,.45),name=f'N{k}'),first=f'IN{k-1}',last=f'IN{k}')
g9=P['g9']+A_(-3.,.4,.2);sec('N9',ex2.way([inj[3],g9],(.6,.45,.35,.25),name='N9'),first='IN4');sec('Q9',ex2.way([x15+A_(-2.6,0,0),v0],(.5,.35,.25),name='Q9'),last=SEC['N'][0])
rear=way.Space(NB,(-45,190,-45),(75,240,0),.6);rear.w|=closed(rear,'fuel_tank');rear.D=way.edt(~rear.w)*rear.h;xr=A_(*CAV['wire_x07_rear']['cavities']['R/L'])+A_(0,1.4,0);pu=A_(*CAV['fuel_pump_cover']['cavities']['B'])+A_(1.6,0,0);gr=A_(*CAV['lamp_ground_rear']['cavities']['B'])+1.6*un(cr['out'])
sec('R',rear.way([xr,pu],(.8,.5,.3),name='R'));rear.block(np.array([NODE[k] for k in SEC['R']][:-2]),.5);sec('Y',rear.way([pu,gr],(.6,.5,.35),name='Y'),first=SEC['R'][-1])
# ================================================================ connectors, then every wire
import parts as PT
OBJ,JO,CV=PT.make(at,axis,P);CAV.update(CV)
STR=[]
def s(w,c,a,b,*ways,**k):
    wy=[]
    for q in ways:
        for n in(q if isinstance(q,list) else [q]):
            if not wy or wy[-1]!=n:wy.append(n)
    STR.append(dict(w=w,c=c,od=W[w]['od'],a=a,b=b,way=' '.join(wy),**k))
def upto(L,k):return L[:L.index(k)+1]
rv=lambda L:L[::-1];S_=SEC;ends=lambda n,c,o,out:('at',f'{n}:{c}',tuple(o),tuple(out))
s('ecu_relay_coil_e','L/O','fuse_box:L/O','pwr_x08_e:L/O',S_['A'],exa=.8,exb=1.);s('ecu_relay_out_e','W/R','fuse_box:W/R','pwr_x08_e:W/R',S_['A'],exa=.8,exb=1.);s('ecu_fuel_power_e','W/L','fuse_box:W/L','pwr_x08_e:W/L',S_['A'],exa=.8,exb=1.)
front=S_['B']+S_['B2']
for w,c in(('ecu_relay_coil_f','L/O'),('ecu_relay_out_f','W/R'),('ecu_fuel_power_f','W/L')):s(w,c,'pwr_x08_f:'+c,'pwr_x04_f:'+c,front,exa=1.,exb=1.4)
D_=S_['D'];ED=upto(D_,kd);sp=lambda w,i,n,d=1:('splice',(w,i),tuple(NODE[n]) if isinstance(n,str) else tuple(n),d)
s('ecu_fuel_power_f','W/L',sp('ecu_fuel_power_f',0,S_['B2'][-2],1),'fuel_pump_relay:W/L',rv(D_)[1:],exb=1.);s('ecu_fuel_power_f','W/L',sp('ecu_fuel_power_f',1,D_[1],1),'fuel_pump_relay:W/L2',D_[0],exb=.8)
s('ecu_pump_control_f','R/W','pwr_x04_f:R/W','fuel_pump_relay:R/W',rv(D_),exa=1.4,exb=1.)
for w,c in(('ecu_memory_f','L/R'),('ecu_ignition_f','B/W')):s(w,c,'wire_fuse_block:'+c,'pwr_x04_f:'+c,S_['C'],exa=.8,exb=1.4)
s('ecu_pump_power_f','R/L','fuel_pump_relay:R/L','wire_x07_f:R/L',ED,S_['E'],S_['S'],exa=1.,exb=.9,kb=.35)
s('ecu_pump_power_r','R/L','wire_x07_rear:R/L','fuel_pump_cover:R/L',S_['R'],exb=1.2);s('ecu_pump_ground','B','fuel_pump_cover:B','lamp_ground_rear:B',S_['Y'],exa=1.2,exb=1.1)
V_,U_,T_=S_['V'],S_['U'],rv(S_['T']);p2,p3,p4=U_[:-2],U_[:-1],U_
for w,c,p in(('ecu_relay_coil_em','L/O',p3),('ecu_relay_out_em','W/R',p4),('ecu_memory_em','L/R',p4),('ecu_ignition_em','B/W',p4),('ecu_pump_control_em','R/W',p2)):s(w,c,'pwr_x04_em:'+c,'pwr_pcm_plug:'+c,V_,p,exa=1.4,exb=1.4)
def bayto(k):return T_+kb+[n for n in S_['K'] if n not in kb][:0]+S_['K'][len(kb):S_['K'].index(k)+1]
Kf=T_+S_['K'];U3=rv(p3);U2=rv(p2);U4=rv(p4);co=un(ig[-2]-ig[-1]);ax=un(np.cross(co,(0,0,1)));ay=np.cross(ax,co)
def coil(c,i):return ends('ignition_coils',c,ig[-1]+co*.1+(ax*np.cos(i*np.pi/2)+ay*np.sin(i*np.pi/2))*.24,co)
KI=T_+kb+['KI']+S_['I']
for w,c,i in(('ecu_coil_1','BR/W',0),('ecu_coil_2','B/Y',1)):s(w,c,'pwr_pcm_plug:'+c,coil(c,i),U3,KI,exa=1.4,exb=.8)
s('ecu_coil_power','B/W',sp('ecu_ignition_em',0,'J',-1),coil('B/W',2),T_[1:],kb,'KI',S_['I'],exb=.8)
s('ecu_coil_ground','B',coil('B',3),'ecu_x15_em:B',rv(S_['I']),'KI',[n for n in S_['K'] if n not in kb][:-2],S_['Q5'],exa=.8,exb=1.)
toQ=T_+upto(S_['K'],kx)+S_['Q']
s('ecu_injector_power_em','W/L','pwr_x04_em:W/L','ecu_x14_em:W/L',V_,toQ,exa=1.4,exb=1.)
for k,c,p in((1,'Y/B',U2),(2,'V/G',U2),(3,'Y/R',U2),(4,'Y/G',U2)):
    s(f'ecu_injector_{k}_em',c,'pwr_pcm_plug:'+c,'ecu_x14_em:'+c,p,toQ,exa=1.4,exb=1.)
    s(f'ecu_injector_{k}',c,'ecu_x14_inj:'+c,f'ecu_injector_plug_{k}:'+c,S_['N'],*[S_[f'N{j}'] for j in range(2,k+1)],exa=1.,exb=.8)
s('ecu_injector_power','W/L','ecu_x14_inj:W/L','ecu_injector_plug_4:W/L',S_['N'],S_['N2'],S_['N3'],S_['N4'],exa=1.,exb=.8)
for k in(1,2,3):s('ecu_injector_power','W/L',sp('ecu_injector_power',0,NODE[f'IN{k}']+A_(0,-1.6,0),1),f'ecu_injector_plug_{k}:W/L','',exb=.8,sig=1.)
s('ecu_coil_ground_inj','B','ecu_x15_inj:B','ecu_ground_9:B',S_['Q9'],S_['N'],S_['N2'],S_['N3'],S_['N4'],S_['N9'],exa=1.,exb=1.)
cs=lambda c,i:ends('cam_sensor',c,cm[0]+A_((i-1)*.25,0,0),un(cm[1]-cm[0]));cq=lambda c,i:ends('crank_sensor_connector',c,ck[0]+A_((i-1)*.22,.0,0),un(ck[1]-ck[0]))
Fc=lambda p:upto(S_['F'],S_['F'][int(np.argmin([np.linalg.norm(NODE[k]-p) for k in S_['F']]))]);FC=Fc(cm[-1]);FK=Fc(ck[-1]);FM=upto(S_['F'],ma)
s('ecu_cam_signal','GY/L','pwr_pcm_plug:GY/L',cs('GY/L',1),U3,Kf,FC,S_['CM'],exa=1.4,exb=.6);s('ecu_crank_signal','V/W','pwr_pcm_plug:V/W',cq('V/W',1),U3,Kf,FK,S_['CK'],exa=1.4,exb=.6);s('ecu_air_signal','P','pwr_pcm_plug:P','maf_sensor:P',U4,Kf,FM,S_['M'],exa=1.4,exb=.8)
s('ecu_sensor_power','W/R',sp('ecu_relay_out_em',0,'J',-1),'maf_sensor:W/R',T_[1:],S_['K'],FM,S_['M'],exb=.8)
s('ecu_sensor_power','W/R',sp('ecu_sensor_power',0,S_['K'][-1],1),cs('W/R',0),S_['CM'],exb=.6);s('ecu_sensor_power','W/R',sp('ecu_sensor_power',0,FK[-2],1),cq('W/R',0),S_['CK'],exb=.6)
Tx=T_[T_.index(jt):] if jt in T_ else T_
s('ecu_sensor_ground','B/L','ecu_x16:B/L@in','maf_sensor:B/L',S_['X'],Tx,S_['K'],FM,S_['M'],exa=1.,exb=.8)
s('ecu_sensor_ground','B/L',sp('ecu_sensor_ground',0,S_['K'][-1],1),cs('B/L',2),S_['CM'],exb=.6);s('ecu_sensor_ground','B/L',sp('ecu_sensor_ground',0,FK[-2],1),cq('B/L',2),S_['CK'],exb=.6)
Kg=upto(S_['K'],kx)+rv(S_['G5k'])+rv(S_['G5'])
s('ecu_ground_link','B/L','ecu_x16:B/L@out','ecu_ground_5:B/L@x16',S_['X'],Tx,Kg,exa=1.,exb=1.)
for c,p,k in(('B',U3,'B'),('B/R',U3,'B/R'),('B/L',U4,'B/L@pcm')):s('ecu_ground',c,'pwr_pcm_plug:'+c,'ecu_ground_5:'+k,p,T_,Kg,exa=1.4,exb=1.)

