"""Connectors, ground rings and the relay holder of the engine computer wiring. Every one sits on a joint of the part that carries it.
make(at, axis) -> (objects, joints, cavities). Sizes are estimates, colors and number of terminals from the manual."""
import os,sys,math
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE+'/../../../model',HERE+'/../../lights/model/zones/cabin']
import h
from h import *
mat('ecu_grey',(118,120,122),.5)
A3=lambda *v:np.array(v,float);un=lambda v:np.array(v,float)/np.linalg.norm(v);r3=lambda v:[round(float(x),3) for x in v]
J={};CAV={}
def joint(i,a,b,t,at,d,s,by='itself',src='estimate'):J[i]={'a':a,'b':b,'type':t,'at':r3(at),'dir':r3(d),'size':s,'src':src,'by':by}
def cells(cols,rows,p):return [((c-(cols-1)/2)*p,((rows-1)/2-r)*p) for r in range(rows) for c in range(cols)]
def plug(name,o,d,u,w,hh,l,names,cols,rows,mt,collar=0,p=.44):
    """connector: o = middle of the mating face, d = the way the wires leave, u = up. names: one per hole, row by row, None = closed"""
    d,u=un(d),un(u);r=np.cross(u,d);F=FR(o,r,u,d);g=[sl(rr(w,hh,.18),0,l,F,mt,.05)]
    if collar:g.append(sl(rr(w+.24,hh+.24,.24),-collar,.55,F,mt,.04))
    g.append(sl(rr(w*.34,.2,.06,c=(0,hh/2+.06)),.1,l*.8,F,mt,.04));g=union(g)
    if collar:g=g-sl(rr(w+.03,hh+.03,.18),-collar-.1,0,F,mt,0)
    c={}
    for q,n in zip(cells(cols,rows,p),names):
        q3=np.array(o)+r*q[0]+u*q[1]
        if n:g=g-paint(rod(q3+d*(l-.45),q3+d*(l+.2),.15,10),'w_hole');c[n]=r3(q3+d*(l+.1))
    done(name,g,mt);CAV[name]={'out':r3(d),'cavities':c}
def ring(name,part,o,n,out,names,bolt,i):
    """ring terminals under one bolt: o = bolt hole on the metal, n = out of the metal, out = the way the wires leave"""
    n=un(n);out=un(out-n*(np.array(out)@n));s=np.cross(n,out);k=len(names);t=.1;w=.36*k;F=FR(np.array(o),out,s,n);g=[turn([(0,0),(.62,0),(.62,t),(0,t)],np.array(o),n,'w_tin',24),sl([(.3,-w/2),(1.35,-w/2),(1.35,w/2),(.3,w/2)],0,t,F,'w_tin',.02)];c={}
    for j,m in enumerate(names):
        q=np.array(o)+s*(j-(k-1)/2)*.38+n*.2;g.append(paint(rod(q+out*1.15,q+out*1.95,.2,12),'w_tin'));c[m]=r3(q+out*2.05)
    done(name,union(g),'w_tin');CAV[name]={'out':r3(out),'cavities':c};done(name+'_bolt',fbolt(np.array(o)+n*t,n,.8,.28,1.1,h=.5,fl=.7),'w_zinc')
    joint(i+'.ring',part,name,'face',o,n,1.2,[name+'_bolt']);joint(i+'.thread',part,name+'_bolt','thread',o,n,.55);joint(i+'.head',name,name+'_bolt','rest',np.array(o)+n*t,n,1.1,'rests')
def make(at,axis,P):
    """P: places found on the parts, see routes.py"""
    # ---- injectors: a plug on the socket of each one (their axis is the joint head.injector.N)
    for k,cy in((1,'Y/B'),(2,'V/G'),(3,'Y/R'),(4,'Y/G')):
        d=-np.array(axis(f'head.injector.{k}'));n=np.cross(A3(0,1,0),d);q=np.array(P[f'socket{k}']);o=q+n*.98;e=un(n-d);y=A3(0,1,0);N=f'ecu_injector_plug_{k}'
        F=FR(o,y,np.cross(n,y),n);g=[sl(rr(1.62,.92,.16),-.3,.72,F,'ecu_grey',.05)-sl(rr(1.53,.83,.1),-.5,0,F,'ecu_grey',0),sl(rr(1.3,.62,.2),0,1.25,FR(o+n*.3,y,np.cross(e,y),e),'ecu_grey',.06),sl(rr(.6,.2,.05,c=(0,-.5)),-.25,.5,F,'ecu_grey',.04)];g=union(g);c={}
        for s,m in((-.3,cy),(.3,'W/L')):p=o+n*.3+y*s+e*1.25;g=g-paint(rod(p-e*.4,p+e*.1,.15,10),'w_hole');c[m]=r3(p+e*.1)
        done(N,g,'ecu_grey');CAV[N]={'out':r3(e),'cavities':c};joint(f'ecu.injector_plug.{k}','fuel_distributor_fittings',N,'plug',o,n,[1.5,.8],src='manual 2337')
    # ---- X-14 (black, 8 terminals) and X-15 (gray, 4 terminals) between the emission harness and the injection harness, below the front end of the engine harness
    for x,o,w,hh,cols,rows,nm,mt in(('ecu_x14',P['x14'],2.4,1.5,4,2,['Y/B','V/G',None,'Y/R','W/L',None,None,'Y/G'],'w_black'),('ecu_x15',P['x15'],1.4,1.4,2,2,['B',None,None,None],'ecu_grey')):
        plug(x+'_em',o,(1,0,0),(0,0,1),w,hh,1.75,nm,cols,rows,mt);m=[None]*len(nm)
        for i,q in enumerate(nm):m[(i//cols)*cols+cols-1-i%cols]=q            # the other half, seen from its own wire side
        plug(x+'_inj',o,(-1,0,0),(0,0,1),w,hh,1.75,m,cols,rows,mt,.5);joint(f'{x}.plug',x+'_em',x+'_inj','plug',o,(-1,0,0),[w,hh],src='manual 3579')
    # ---- X-16, joint connector of the sensor grounds, on the harness behind the dash
    plug('ecu_x16',P['x16'],P['x16_out'],(0,0,1),1.5,1.05,1.7,[None,None,None,'B/L@out','B/L@in',None],3,2,'w_white')
    # ---- grounds 5 and 9
    ring('ecu_ground_5','intake_manifold',P['g5'],P['g5n'],(1,0,0),['B','B/R','B/L@pcm','B/L@x16'],1,'ecu.ground_5');ring('ecu_ground_9','cylinder_head',P['g9'],P['g9n'],(-1,0,0),['B'],1,'ecu.ground_9')
    # ---- holder of the fuel pump relay: strap from its tab to the steering column support
    a,b=P['relay_tab'],np.array(P['relay_seat']);t=.12;zt=b[2]+t;x0,x1=a[0]-.6,a[0]+.6
    g=union([bx(x0,x1,a[1],a[1]+t,b[2]+.02,a[2]+.75,'w_sheet',.02),bx(x0,x1,a[1],b[1]+.75,b[2]+.02,zt+.02,'w_sheet',.02)]);g=cut(g,[rod(b-A3(0,0,1),b+A3(0,0,1),.24,16)]);done('ecu_pump_relay_bracket',g,'w_sheet');done('ecu_pump_relay_bracket_screw',fbolt(b+A3(0,0,t+.02),(0,0,1),.8,.22,.9,h=.45,fl=.65),'w_zinc')
    joint('ecu.pump_relay_bracket','pedal_column_support','ecu_pump_relay_bracket','face',b,P['relay_seat_n'],1.2,['ecu_pump_relay_bracket_screw']);joint('ecu.pump_relay_bracket.screw','pedal_column_support','ecu_pump_relay_bracket_screw','thread',b,(0,0,1),.45);joint('ecu.pump_relay_bracket.head','ecu_pump_relay_bracket','ecu_pump_relay_bracket_screw','rest',b+A3(0,0,t),(0,0,1),1.,'rests');joint('fuel_pump_relay.bracket','ecu_pump_relay_bracket','fuel_pump_relay','plug',a,(0,-1,0),[1.,.8])
    return dict(h.PARTS),J,CAV
