"""Shafts, gears, sleeves and forks of the 6-speed transmission. x_engine.py builds them with the rest, in the same axes: cm, x driver's side, y up, z forward.
Which gear sits where is from the drawings in the 2005 manual: 5th is straight through, 3rd, 4th and 6th are shifted on the countershaft. `goes` in cars/.../data/start.js holds the same numbers of teeth."""
import math
import numpy as np
import shift
from csg import paint,union,cut,rod,loft

APART,ASIDE=6.4,.7                    # from the mainshaft to the countershaft, and how far that is off to the side: from the open clutch housing on page 2531
# teeth of each pair: on the mainshaft or the input shaft, on the countershaft. Front and back of the pair
PAIRS=dict(drive=(22,32,-55.6,-57.8),four=(25,29,-65.4,-67.2),three=(26,23,-71.6,-73.4),two=(28,18,-74.6,-76.6),one=(31,12,-81.0,-83.2),six=(18,31,-86.3,-88.1))
REVERSE=(32,15,13,-62.6,-64.4);RM=.25    # mainshaft, idler, countershaft, and millimeters of pitch radius a tooth takes, in cm / 2
HUBS={'5r':(0,-60.2,2.9,3.75),'12':(0,-78.8,2.9,3.75),'34':(1,-69.4,2.6,3.45),'6':(1,-90.3,2.6,3.45)}   # on which shaft, middle, radius of the splines and of the sleeve
SPLINES=36


def build(part,mat,R,flat,A,crank,hang):
    hang('gearbox.gear_bearings')
    mat('tr_gear',(.5,.5,.52),.9,.3);mat('tr_shaft',(.62,.62,.63),.95,.24);mat('tr_brass',(.72,.5,.2),.9,.32);mat('tr_sleeve',(.3,.31,.33),.85,.35);mat('tr_fork',(.42,.42,.43),.7,.5)
    cx,cy=crank;lx,ly=cx+ASIDE,cy-math.sqrt(APART**2-ASIDE**2);to=math.atan2(ly-cy,lx-cx);S=[(cx,cy),(lx,ly)]
    hole=lambda c,z0,z1,r,n=48:rod(A(*c,z0),A(*c,z1),r,n)
    tube=lambda c,z0,z1,r,q,m,n=56:R((*c,z0),(*c,z1),r,m,n)-hole(c,z0+1,z1-1,q,n)
    def teeth(c,n,r,h,z0,z1,m,at,twist=0,steps=1):
        """a gear: pitch radius r, half the height of a tooth h, first tooth at `at` in its middle, turned by `twist` for every cm to the front"""
        rings=[];p=math.pi*r/n
        for z in np.linspace(z1,z0,steps+1):
            q=[]
            for i in range(n):
                for rr,w,s in((r-1.15*h,.5*p+.36*h,-1),(r+h,.5*p-.36*h,-1),(r+h,.5*p-.36*h,1),(r-1.15*h,.5*p+.36*h,1)):
                    t=at+2*math.pi*i/n+s*w/rr+twist*(z-(z0+z1)/2);q.append(A(c[0]+rr*math.cos(t),c[1]+rr*math.sin(t),z))
            rings.append(q)
        return paint(loft(rings),m)
    def pair(a,b,z0,z1):
        """two gears that mesh: a tooth of the first one stands in a gap of the second"""
        m=2*APART/(a+b);ra,rb=a*m/2,b*m/2;k=math.tan(math.radians(24))
        return teeth(S[0],a,ra,m*.92,z0,z1,'tr_gear',to,k/ra,4),teeth(S[1],b,rb,m*.92,z0,z1,'tr_gear',to+math.pi+math.pi/b,-k/rb,4),ra-m*1.3,rb-m*1.3
    def dog(hub,front):
        """the teeth a sleeve slides over, on the side of the gear"""
        s,z,r,_=HUBS[hub];a,b=(z+2.42,z+1.55) if front else (z-1.55,z-2.42);return teeth(S[s],SPLINES,r,.1,a,b,'tr_gear',0)
    bored=lambda g,s,r:g-hole(S[s],-50,-96,r)
    g={k:pair(*v) for k,v in PAIRS.items()}
    # what turns with the clutch disc
    c=S[0];part('gear_input','tr_shaft',R((*c,-41.8),(*c,-54),.98,'tr_shaft',40),teeth(c,22,1.0,.06,-42.6,-46.4,'tr_shaft',0),R((*c,-54),(*c,-55.7),1.45,'tr_shaft',40),g['drive'][0],R((*c,-57.7),(*c,-58.6),2.3,'tr_gear',48),dog('5r',1))
    # mainshaft, to the propeller shaft, with the hubs that turn with it
    hub=lambda k,m='tr_shaft':teeth(S[HUBS[k][0]],SPLINES,HUBS[k][2],.1,HUBS[k][1]+.9,HUBS[k][1]-.9,m,0)
    part('gear_mainshaft','tr_shaft',R((*c,-58.7),(*c,-66),1.35,'tr_shaft',40),R((*c,-66),(*c,-74.2),1.7,'tr_shaft',40),R((*c,-74.2),(*c,-85.6),1.45,'tr_shaft',40),R((*c,-85.6),(*c,-121),1.3,'tr_shaft',40),teeth(c,24,1.36,.07,-114,-121,'tr_shaft',0),hub('5r'),hub('12'))
    c=S[1];part('gear_countershaft','tr_shaft',R((*c,-53.4),(*c,-59),1.1,'tr_shaft',40),R((*c,-59),(*c,-84),1.45,'tr_shaft',40),R((*c,-84),(*c,-91.9),1.1,'tr_shaft',40),hub('34'),hub('6'))
    # gears that are fixed on a shaft
    for n,k,s in(('gear_counter_drive','drive',1),('gear_main_4','four',0),('gear_main_3','three',0),('gear_counter_2','two',1),('gear_counter_1','one',1),('gear_main_6','six',0)):part(n,'tr_gear',bored(g[k][s],s,.9))
    # gears that turn freely until a sleeve locks them
    for n,k,s,h,front in(('gear_1','one',0,'12',0),('gear_2','two',0,'12',1),('gear_3','three',1,'34',0),('gear_4','four',1,'34',1),('gear_6','six',1,'6',1)):part(n,'tr_gear',bored(union([g[k][s],dog(h,front)]),s,1.4 if k!='six' else 1.05))
    # reverse: a third gear between the two turns the other way around
    a,i,b,z0,z1=REVERSE;ra,ri,rb=(n*RM/2 for n in(a,i,b));da,db=ra+ri,rb+ri;u=(da*da-db*db+APART**2)/2/APART;w=math.sqrt(da*da-u*u);D=np.array((math.cos(to),math.sin(to)));P=np.array(S[0])+D*u+np.array((-D[1],D[0]))*w
    if P[0]<cx:P=np.array(S[0])+D*u-np.array((-D[1],D[0]))*w
    I=tuple(P);t1=math.atan2(P[1]-ly,P[0]-lx);t2=math.atan2(cy-P[1],cx-P[0]);h=RM*.92;first=t1+math.pi+math.pi/i
    # the tooth of the idler closest to the mainshaft gear, and so the gap of that one
    off=(t2-first+math.pi/i)%(2*math.pi/i)-math.pi/i
    part('gear_counter_r','tr_gear',teeth(S[1],b,rb,h,z0,z1,'tr_gear',t1)-hole(S[1],-50,-96,.9))
    part('gear_idler','tr_gear',teeth(I,i,ri,h,z0,z1,'tr_gear',first)-hole(I,-50,-96,.6),R((*I,-60.5),(*I,-64.9),.58,'tr_shaft',24))
    part('gear_r','tr_gear',bored(union([teeth(S[0],a,ra,h,z0,z1,'tr_gear',t2+math.pi+math.pi/a+off*ri/ra),dog('5r',0)]),0,1.4))
    # synchronizer rings, sleeves and forks
    for n,h,front in(('5','5r',1),('r','5r',0),('2','12',1),('1','12',0),('4','34',1),('3','34',0),('6','6',1)):
        s,z,r,_=HUBS[h];a,b=(z+1.45,z+1.0) if front else (z-1.0,z-1.45);part(f'gear_ring_{n}','tr_brass',teeth(S[s],SPLINES,r,.1,a,b,'tr_brass',0)-hole(S[s],-50,-96,r-.5))
    forks={}
    for k,(s,z,r,o) in HUBS.items():
        c=S[s];x,y=c;part(f'gear_sleeve_{k}','tr_sleeve',cut(R((*c,z+1.1),(*c,z-1.1),o,'tr_sleeve',72),[teeth(c,SPLINES,r+.03,.12,z+2,z-2,'tr_sleeve',0),R((*c,z+.4),(*c,z-.4),o+1,'tr_sleeve',72)-hole(c,-50,-96,o-.3,72)]))
        # a half ring in the groove, and from there to the rod it is on
        to_=np.array(shift.FORKS[k])+(cx-x,cy-y);far=float(np.hypot(*to_));mid=math.atan2(to_[1],to_[0]);arc=np.linspace(mid-1.45,mid+1.45,15);u=to_/far;w=np.array((-u[1],u[0]))*.6
        forks[k]=[flat([(x+q*math.cos(t),y+q*math.sin(t)) for q,t in((o-.22,a),(o+.4,a),(o+.4,b),(o-.22,b))],z-.34,z+.34,'tr_fork') for a,b in zip(arc,arc[1:])]+[flat([tuple(np.array(c)+u*q+s_*w) for q,s_ in((o+.1,1),(far-.5,1),(far-.5,-1),(o+.1,-1))],z-.34,z+.34,'tr_fork')]
    moves=shift.build(part,R,flat,A,crank,forks)
    part('gear_bearings','tr_shaft',*[q for s,z,r,m in((0,-54.1,1.47,2.7),(1,-53.5,1.12,2.3),(0,-84,1.47,2.9),(1,-84.1,1.47,2.4)) for q in(tube(S[s],z,z-1.4,m,m-.42,'tr_shaft'),tube(S[s],z,z-1.4,r+.35,r,'tr_shaft'),*[R((S[s][0]+(r+m)/2*math.cos(t)-.02,S[s][1]+(r+m)/2*math.sin(t),z-.25),(S[s][0]+(r+m)/2*math.cos(t)-.02,S[s][1]+(r+m)/2*math.sin(t),z-1.15),(m-r)/2-.32,'tr_gear',14) for t in np.linspace(0,2*math.pi,12)[:-1]])])
    return dict(moves=moves,counter=(round(lx/10,4),round(ly/10,4)),idler=tuple(round(float(v)/10,4) for v in I))


def joints(joint,crank,hang):
    hang('gearbox.gear_bearings')
    cx,cy=crank;lx,ly=cx+ASIDE,cy-math.sqrt(APART**2-ASIDE**2);back=(0,0,-1);S=[(cx,cy),(lx,ly)]
    joint('clutch_disc','gear_input','bore',(cx,cy,-44.5),back,2,'itself');joint('gear_input','gear_mainshaft','bore',(cx,cy,-58.65),back,1.5,'itself')
    for a,b,s,z,d in(('gear_mainshaft','gear_1',0,-82,3),('gear_mainshaft','gear_2',0,-75.6,3),('gear_mainshaft','gear_r',0,-63.5,3),('gear_mainshaft','gear_main_3',0,-72.5,3),('gear_mainshaft','gear_main_4',0,-66.4,3),('gear_mainshaft','gear_main_6',0,-87.2,2.6),('gear_countershaft','gear_counter_drive',1,-56.7,2),('gear_countershaft','gear_counter_r',1,-63.5,2),
        ('gear_countershaft','gear_counter_1',1,-82,2),('gear_countershaft','gear_counter_2',1,-75.6,2),('gear_countershaft','gear_3',1,-72.5,3),('gear_countershaft','gear_4',1,-66.4,3),('gear_countershaft','gear_6',1,-87.2,2.2),('gearbox','gear_bearings',0,-54.8,5.4),('gear_bearings','gear_countershaft',1,-54.2,2.2),('gear_counter_r','gear_idler',1,-63.5,2)):joint(a,b,'bore',(*S[s],z),back,d,'itself')
    def edge(k,s,z,o):u=np.array(shift.FORKS[k])+(cx-S[s][0],cy-S[s][1]);u=u/np.hypot(*u)*(o-.25);return S[s][0]+u[0],S[s][1]+u[1],z+.34
    for k,(s,z,r,o) in HUBS.items():joint('gear_mainshaft' if s==0 else 'gear_countershaft',f'gear_sleeve_{k}','bore',(*S[s],z),back,2*r,'itself');joint(f'gear_sleeve_{k}',f'gear_fork_{k}','rest',edge(k,s,z,o),back,1,'itself')
    for n,h in(('5','5r'),('r','5r'),('2','12'),('1','12'),('4','34'),('3','34'),('6','6')):s,z,r,_=HUBS[h];joint('gear_mainshaft' if s==0 else 'gear_countershaft',f'gear_ring_{n}','rest',(S[s][0]+r-.3,S[s][1],z+(.95 if n in'5246' else -.95)),back,1,'itself')
    shift.joints(joint,crank)
