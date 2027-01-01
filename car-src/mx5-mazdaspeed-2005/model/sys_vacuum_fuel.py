"""Vacuum, boost signal, vapour and fuel lines.  ./b.sh model/sys_vacuum_fuel.py  ->  work/sys_vacuum_fuel.blend"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
import base
from anchors import at,axis,bolts
begin('vacuum_fuel')
OBJ={'wastegate_pressure_hose':'idle_air_hose','air_bypass_vacuum_hose':'vacuum_hose'}
A={i:Run(i,.3) for i,l in REG.items() if l['owner']=='vacuum_fuel'}
def mid(i,j,h=.1):
    """distance along line i of the middle of a joiner, whose collar (half width h) the mouth of the hose at joint j lies against"""
    a=A[i];s=a.near(j);return s-h if a.dir(s).dot(axis(j))>0 else s+h
def name(i):return OBJ.get(i,i)
def hose_(i,gaps=(),r=None,m=None,**k):
    """rubber hose of line i; gaps [(distance along the line, half width)] are the spots where a joiner or valve sits between two pieces"""
    a=A[i];od=REG[i]['od'];g=sorted(gaps);e=[0]+[x for s,w in g for x in(s-w,s+w)]+[a.len];q=[]
    R=r or od/2;mm=m or 'rubber';k.setdefault('seg',max(12,int(14+od*5)))
    for s,t in zip(e[::2],e[1::2]):q.append(hol('h',a.cut(s,t,.3),(lambda x,L,s=s:R(x+s)) if callable(R) else R,mm,raw=True,bore=(1.6,1.6),wall=wallof(od),**k))
    return tag(join(name(i),q),i)
def clamps(i,cs,n=None,**k):
    """as in base.py; thin hoses have narrower clamps, and some objects are named after the part and not the line"""
    k.setdefault('w',min(.95,.55+.25*REG[i]['od']));return base.clamps(i,cs,n or name(i)+'_clamps',**k)
def joiner(i,s,w=.12,m='plastic'):
    """short plastic tube inside two hose ends, with a collar between them"""
    p,d=A[i].at(s),A[i].dir(s);od=REG[i]['od'];r=od/2-wallof(od)-.015;return lathe('j',[(0,-1.1),(r*.8,-1.1),(r,-.9),(r,-w),(od/2-.03,-w),(od/2-.03,w),(r,w),(r,.9),(r*.8,1.1),(0,1.1)],p,d,m,20)
def fit(i,parts):return fittings(i,parts,name(i)+'_fittings')
def band(p,d,r,w,m='plastic',t=.18):return collar(p,d,r+.03,r+t,w,m)
UP=(0,0,1)
# ================= wastegate boost signal: air pipe No.6 -> tee -> actuator and regulating valve -> air pipe No.1
i='wastegate_pressure_hose';a=A[i];LW=a.len
def sl(s):   # thicker sleeve on the last 8 cm, ends 2 cm before the tee
    x=LW-s;k=lambda v:min(1,max(0,v));return .7+.2*k((10-x)/.12+.5)*k((x-2.2)/.12+.5)
hose_(i,r=sl,seg=22);clamps(i,{2:(0,-.4,1),1:(0,-.9,.5)})
p,d=a.on('idle_air_hose.fittings');q,e=A['air_bypass_vacuum_hose'].on('vacuum_hose.idle_air_hose_fittings');x=U(q-p);R=rot(d,x)
fit(i,[band(p,d,.7,1.7),band(q,e,.65,1.7),box('b',(p+q)/2,(.5,max(.3,(q-p).length-1.35+.25),1.5),'plastic',.06,R),box('b',p-x*.9+d*.35,(.9,.35,.45),'plastic',.06,R),box('b',p-x*.9-d*.45,(.9,.35,.45),'plastic',.06,R)])
i='wastegate_actuator_hose';JA=mid(i,i+'_fittings.hose')
hose_(i,[(JA,.1)]);clamps(i,{1:(.2,-1,.3),2:(.3,-.8,.6),3:(1,0,.2)})
p,d=A[i].on(i+'.fittings');c=at('air_pipe_1.wastegate_actuator_hose_fittings')-p;c=(c-d*c.dot(d)).normalized();R=rot(d,c)
fit(i,[joiner(i,JA),band(p,d,.7,1.2),box('b',p+c*1.03,(1.16,.4,1.1),'plastic',.06,R)])
i='wastegate_valve_hose';hose_(i);clamps(i,{2:(.3,-.2,1),1:(1,-.2,.2)})
p,d=A[i].on(i+'.fittings');fit(i,[band(p,d,.7,1.1),box('b',p+V((-1.05,.05,0)),(.55,1.0,1.0),'plastic',.1)])
i='wastegate_vent_hose';hose_(i);clamps(i,{1:(0,-.3,1),2:(-.3,-.3,1)})
# ================= dynamic chamber -> air bypass valve
i='air_bypass_vacuum_hose';JB=mid(i,'vacuum_hose_fittings.vacuum_hose');hose_(i,[(JB,.1)],m='braidhose',seg=22)
clamps(i,{'vacuum_hose.clamp':(1,0,-.1)},'vacuum_hose_clamp');clamps(i,{'vacuum_hose.clamps_rear.3':UP,'vacuum_hose.clamps_rear.1':(0,-.3,1),'vacuum_hose.clamps_rear.2':(0,-.3,1)},'vacuum_hose_clamps_rear')
fit(i,[joiner(i,JB)])
# ================= PCV valve and hose
i='pcv_hose';hose_(i,seg=26);clamps(i,{1:(-.3,-.5,1),2:(-.2,.5,1)})
# ================= evaporative hoses
i='purge_tank_hose';JT=mid(i,i+'_fittings.hose');hose_(i,[(JT,.1)]);clamps(i,{4:(0,.2,1),3:(-.5,-.6,.6),2:(-.9,-.6,.2),1:(-.6,-.8,0)})
fit(i,[joiner(i,JT)])
i='purge_intake_hose';JP=mid(i,i+'_fittings.hose');hose_(i,[(JP,.1)]);clamps(i,{3:(0,.2,1),1:(-.7,0,.7),2:UP})
fit(i,[joiner(i,JP)])
i='purge_check_valve_hose';hose_(i);clamps(i,{'purge_check_valve_hose.clamps':UP})
i='canister_vapor_hose';hose_(i);clamps(i,{2:(.3,1,0),1:(-.6,-1,0)})
i='canister_vapor_pipe';line(i,bore=(1.2,1.2),bead=(.06,.06),seg=16)                # the hose of the pipe under the car goes over its rear end
# ================= thin vacuum hoses of the EGR boost sensor valve and the tumble control
i='boost_sensor_solenoid_hose';hose_(i);clamps(i,{i+'.clamps':(0,.2,1)})
i='vtcs_switch_hose';hose_(i)
i='vtcs_control_hose';TEE,DV=A[i].near(i+'.fittings.2'),A[i].near(i+'.fittings.1');hose_(i,[(TEE,.66),(DV,.75)])      # tee, delay valve
p,d=A[i].at(TEE),A[i].dir(TEE);s=-ends_of('vtcs_switch_hose')[1][1];rr=.21
def barb(p,d,n,r=rr,m='plastic'):return lathe('t',[(0,0),(r,0),(r,n*.6),(r*1.08,n*.75),(r*.85,n),(0,n)],p,d,m,14)
q,e=A[i].at(DV),A[i].dir(DV);f=[barb(p,d,1.2),barb(p,-d,1.2),barb(p,s,1.2)]+[lathe('t',[(0,-.38),(.34,-.33),(.34,.33),(0,.38)],p,x,'plastic',16) for x in(d,s)]
f+=[lathe('t',[(0,-1.4),(rr*.85,-1.4),(rr,-1.1),(rr,-.72),(.55,-.7),(.65,-.6),(.65,-.05),(.6,0),(.6,.05),(.65,.1),(.65,.6),(.55,.7),(rr,.72),(rr,1.1),(rr*.85,1.4),(0,1.4)],q,e,'plastic',22),lathe('t',[(.655,.15),(.665,.17),(.665,.5),(.655,.52)],q,e,'white',22)]
fit(i,f)
i='vtcs_supply_hose';hose_(i)
i='vtcs_check_valve_hose';s=A[i].near(i+'.fittings');q,e=A[i].at(s),A[i].dir(s);hose_(i,[(s,.75)]);r=REG[i]['od']/2-wallof(.8)-.015
fit(i,[lathe('t',[(0,-1.4),(r*.85,-1.4),(r,-1.1),(r,-.72),(.6,-.7),(.7,-.6),(.7,-.08),(.78,-.06),(.78,.06),(.7,.08),(.7,.6),(.6,.7),(r,.72),(r,1.1),(r*.85,1.4),(0,1.4)],q,e,'plastic',24)])
clamps(i,{1:(-.7,.2,.7),2:UP,3:UP})   # spring clips at the chamber nipple and on both sides of the valve
# ================= brake booster vacuum
i='brake_vacuum_hose_engine';hose_(i);clamps(i,{1:(1,-.3,.4),2:(-1,-.6,0)})
i='brake_vacuum_pipe';line(i,m='zinc',bore=(1.2,1.2),bead=(.07,.07),seg=20)
f=[]
for c,g in((2,3),(1,1),(3,2)):   # clip round the pipe, strap back to the front face of the firewall, foot flat on it with one bolt
    p,d=spot(i,f'{i}.fittings.{c}');B=at(f'body.{i}_fittings.{g}');w=1.5;z=p.z-.68;b=lambda y0,y1,z0,z1:box('k',(p.x,(y0+y1)/2,(z0+z1)/2),(w,abs(y1-y0)+.1,abs(z1-z0)+.1),'zinc',.03)
    f+=[band(p,d,.6,w,'zinc',.14),b(p.y,B.y-.06,z,z),b(B.y-.06,B.y-.06,z,B.z-.75),bolt((p.x,B.y-.1,B.z),(0,-1,0),.8,'zinc',.4)]
fit(i,f)
i='brake_vacuum_hose_booster';hose_(i,m='braidhose');clamps(i,{2:UP,1:(.8,-.8,.3)})
# ================= fuel
def quick(p,d):
    """quick connector on a plastic hose end: d points along the hose"""
    d=U(d);R=rot(d,(1,0,0));return [lathe('q',[(.47,-.35),(.72,-.35),(.8,-.2),(.8,1.0),(.66,1.15),(.66,1.6),(.47,1.75)],p,d,'plastic',24),box('q',V(p)+d*.4,(1.9,1.0,.7),'plastic',.12,R)]
i='fuel_feed_hose_rear';line(i,m='plastic',bore=(1.6,1.6));f=[]
for e in(0,1):p,o=ends_of(i)[e];f+=quick(p,-o)
fit(i,f)
i='fuel_feed_hose_front';line(i,m='plastic',bore=(1.6,1.6));f=[]
for e in(0,1):p,o=ends_of(i)[e];f+=quick(p,-o)
fit(i,f)
i='fuel_distributor';P0_,P1_=path(i);line(i,bore=(0,0),seg=24);p,o=ends_of('fuel_feed_hose_front')[1];o0,o1=ends_of(i)[0][1],ends_of(i)[1][1]
f=[lathe('i',[(.95,-.5),(.95,.25),(.8,.35),(0,.35)],P0_,o0,'steel',24),hol('i',[P0_+V((0,.4,0)),P0_+V((0,-.7,-.05)),P0_+V((-.3,-1.9,-.75)),p+V((0,.05,1)),p,p-o*.9],.28,'steel',bore=(0,.5),seg=14),lathe('i',[(.95,-.5),(.95,.1),(0,.1)],P1_,o1,'steel',24),nut('i',P1_+o1*.1,o1,1.3,.6)]
D=at('rail.damper');n=axis('rail.damper');f+=[poly('i',rrect(4.2,1.8,.8),.25,'steel',.05,rot(n,(1,0,0)),D,2),lathe('i',[(0,-.5),(.75,-.5),(.75,.2),(1.35,.3),(1.45,.4),(1.45,1.5),(1.3,1.65),(0,1.65)],D,n,'zinc',28)]
f+=[bolt(q+n*.25,n,.7,'zinc',.4) for q in bolts('rail.damper')]                                            # pulsation damper No. 2, two bolts
for k in(1,2,3):   # legs of the rail: tab on a plastic spacer on the head, strap running out to the rail
    A_=f'head.rail_bolt.{k}';q=at(A_);d=axis(A_);w=d.cross(V((0,1,0)));w=w if w.z>0 else -w;R=Matrix((d,V((0,1,0)),d.cross(V((0,1,0))))).transposed();h=(P0_-q).dot(w);L=(P0_-q).dot(d)
    f+=[lathe('i',[(0,.02),(.88,.02),(.88,.9),(0,.9)],q,d,'dark',24),box('i',q+d*1.02+w*((h+1.2)/2),(.24,1.8,.5-h),'steel',.05,R),box('i',q+d*(1.0+L)/2+w*(h+.45),(L-1.0+.2,1.5,.24),'steel',.05,R),bolt(q+d*1.14,d,1.0,'zinc',.55),lathe('i',[(0,-.7),(.36,-.7),(.36,1.2)],q,d,'zinc',14)]
for k in(1,2,3,4):   # injector: insulator on the seat in the head, nozzle in the port, O-ring end in the cup of the rail
    A_=f'head.injector.{k}';c=at(A_);u=axis(A_);L=(P0_-c).dot(u);b=c+u*L;d=-u;Lb=L-.45
    f+=[lathe('i',[(.5,.02),(.6,.02),(.6,.3),(.58,.4),(.5,.5)],c,u,'dark',24),lathe('i',[(0,-2.0),(.2,-2.0),(.36,-1.9),(.36,-.3),(.55,-.2),(.55,.3),(0,.3)],c,u,'plastic',20),lathe('i',[(0,.4),(.92,.4),(.92,1.15),(.85,1.25),(.5,1.25)],b,d,'steel',24),lathe('i',[(.5,1.2),(.62,1.2),(.62,1.36),(.5,1.36)],b,d,'dark',20),
        lathe('i',[(0,1.0),(.45,1.0),(.45,1.5),(.7,1.6),(.7,2.2),(.62,2.3),(.62,3.7),(.45,3.95),(.45,4.6),(.58,4.7),(.58,Lb),(.4,Lb+.05),(.4,L+.55),(0,L+.55)],b,d,'plastic',20),box('i',b+d*2.75+V((0,1,0)).cross(d)*.5,(1.5,1.0,.8),'plastic',.12,rot(-d))]
fit(i,f)
end()
