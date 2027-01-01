"""The passages in the head, and cylinder 1 cut open to look into them. Every place comes from the joints: manifold flange, tip of the injector, valve seats, camshafts.
x_engine.py builds them with the rest, in the same axes: cm, x driver's side, y up, z forward."""
import math
import numpy as np
import manifold3d as m
from csg import paint,union,cut,rod
from anchors import at,axis,size

GAP=.35                                # metal between a port and what stands above it
TIP=2.0                                # how far the nozzle reaches into the head from the seat of the injector


def flat(v):
    """a place or direction of the car, seen from the front: x, y up"""
    return np.array((v.x,v.z))


def way(face,seat,u,out,cam,foot,reach):
    """middle of a port from the manifold to a pair of valves, as (x, y, radius, how far apart the two halves are: 0 to 1). It runs under the foot of the spring and clear of the lobe.
    u: from the valve to its camshaft, out: across that, towards the manifold, reach: how far a lobe comes from the middle of its camshaft"""
    r=1.05;down=.35*out-u;low=seat+u*foot+out*1.15+down/np.linalg.norm(down)*(r+GAP)
    to=cam-low;d=np.linalg.norm(to);R=reach+GAP+r;a=math.asin(R/d)*(1 if out[0]<0 else -1);c,s=math.cos(a),math.sin(a);dir_=np.array((c*to[0]-s*to[1],s*to[0]+c*to[1]))/d;under=low+dir_*math.sqrt(d*d-R*R)
    return [(*face,1.45,.3),(*under,1.15,.45),(*low,r,.9),(*(seat+u*1.15),1.1,1),(*(seat+u*.15),1.2,1)]


def smooth(pts,n=8):
    """points on a soft curve through pts"""
    p=np.array(pts,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=False):a,b,c,d=q[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])


def tunnel(A,pts):
    """solid through (x, y, z, radius)"""
    s=[m.Manifold.sphere(float(r),24).translate(A(x,y,z)) for x,y,z,r in pts];return union([m.Manifold.batch_hull([a,b]) for a,b in zip(s,s[1:])])


def build(part,mat,R,plate,A,E):
    """E: sizes and places of x_engine.py. -> the ports for the app, (x, y, radius, apart)"""
    W={}
    for k,face in(('i','head.intake.1'),('e','cylinder_head.exhaust_manifold')):
        S,C=E['seat'][k],E['cam'][k];u=(C-S)/np.linalg.norm(C-S);out=np.array((-u[1],u[0]))*(1 if k=='i' else -1);W[k]=way(flat(at(face)),S,u,out,C,E['foot'],E['reach'])
    seat=flat(at('head.injector.1'));iz=-at('head.injector.1').y;d=-flat(axis('head.injector.1'));tip=seat+d*TIP
    # where the fuel waits: in front of the two valves, on the line of the spray
    meet=tip+d*(np.dot(np.array(W['i'][2][:2])-tip,d)-1)
    # ---- cylinder 1 cut open: through the rear pair of valves, and at both flanges through the middle of the port
    mat('in_section',(.50,.50,.49),.55,.6);mat('in_cut',(.52,.24,.17),.1,.75)
    mid=E['z'];cz=mid-E['pair'];back=cz-3.1;hind=mid-5.3;fx,ex=W['i'][0][0],W['e'][0][0];deck=at('head.deck').z;top={k:E['cam'][k][1] for k in'ie'};wx,vx=E['cam']['i'][0]-E['reach']-.35,E['cam']['e'][0]+E['reach']+.35
    def block(p,z0,deep=hind):                                     # the face where it is cut has its own color
        return cut(plate(p,deep,z0+.5,'in_section'),[paint(m.Manifold.cube((80,2,80),True).translate(A(0,p[0][1],z0+1)),'in_cut')])
    hi=seat[1]+1.3;ho=W['e'][0][1]+2.4
    body=union([block([(fx,deck),(ex,deck),(ex,top['e']),(fx,top['i'])],cz),block([(fx,deck),(wx,deck),(wx,hi),(fx,hi)],mid),block([(vx,deck),(ex,deck),(ex,ho),(vx,ho)],mid)])
    holes=[rod(A(E['bore'],deck-1,mid),A(E['bore'],E['roof'],mid),E['radius'],72)]
    for k in'ie':
        S,C=E['seat'][k],E['cam'][k];u=(C-S)/np.linalg.norm(C-S);P=lambda h:A(*(S+u*h),cz);w=smooth(W[k])
        holes+=[tunnel(A,[(x,y,mid-E['pair']*q,r) for x,y,r,q in w]),tunnel(A,[(x,y,mid,r*.98) for x,y,r,q in w[:10]]),rod(P(E['foot']-.25),P(20),1.47,48),rod(P(0),P(E['foot']),.32,24),rod(P(-1),P(.3),E['valve'][k]+.04,48),rod(A(*C,5),A(*C,mid-3.5),E['reach']+.12,64),rod(A(*C,5),A(*C,-60),1.56,48)]   # the lobes, and behind them the bearing of the camshaft
    q=lambda h:(*(seat+d*h),iz)
    holes+=[rod(A(*q(-4)),A(*q(.45)),.75,32),rod(A(*q(.4)),A(*q(TIP+.1)),.46,24),tunnel(A,[(*q(TIP),.4),(*meet,mid,.75)])]
    head=cut(body,[paint(h,'in_section') for h in holes])
    x0,x1,low=E['bore']-6.9,E['bore']+6.9,deck-13
    wall=cut(block([(x0,low),(x1,low),(x1,deck-.12),(x0,deck-.12)],cz,back),[paint(rod(A(E['bore'],low-1,mid),A(E['bore'],deck+1,mid),E['radius'],72),'in_section')])
    part('head_section','in_section',head);part('block_section','in_section',wall)
    return W,tip,meet


def joints(joint,E,tip):
    x,mid=E['bore'],E['z'];cz=mid-E['pair'];deck=at('head.deck').z
    joint('cylinder_head','head_section','weld',(W0(E),deck,cz-1),(0,-1,0),1,'itself',on='head.deck')
    joint('head_section','block_section','face',(x+5.5,deck-.06,cz-1),(0,-1,0),1,'itself',on='head.deck',open=False)
    joint('head_section','fuel_distributor_fittings','bore',(*tip,-at('head.injector.1').y),-flat3(axis('head.injector.1')),.8,'itself','manual 5729',on='head.injector.1',id='.tip')


def W0(E):return E['bore']-5.5
def flat3(v):return np.array((v.x,v.z,-v.y))
