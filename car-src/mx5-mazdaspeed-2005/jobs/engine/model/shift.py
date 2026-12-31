"""From the shift lever to the four forks of the 6-speed transmission. gears.py builds this with the gears, in its axes: cm from the middle of the mainshaft, x driver's side, y up, z forward.
What is joined to what, and which way it goes, is from the drawings in the 2005 manual, pages 2517 to 2534. Where the rods run is measured in two of them, with the distance between the two shafts as the scale: the upper rod in the open clutch housing on page 2531 (from behind: passenger side, as high as the mainshaft), the lower two in the assembled shafts on page 2532. They have no sizes: every size here is an estimate."""
import math
import numpy as np
import anchors
from csg import cut,rod,ball,paint

UPPER,LOWER,THIRD=(-6.15,.85),(-3.55,-6.7),(-3.25,-9.2)            # the shift rods
FORKS={'5r':UPPER,'12':UPPER,'34':LOWER,'6':THIRD}                 # which fork is on which rod
F=-69.4;STEP=18                                                   # the finger, and how many degrees it swings from one fork to the next
LANES={'12':290-STEP,'34':290,'5':290+STEP,'r':290+2*STEP};TIP=2.25 # where it finds each fork or arm, in degrees around the upper rod, and how long it is
MIDDLE=LANES['34'];FRONT=-96.5;INNER=2.2                           # neutral: the notch of 3rd and 4th (page 2532, "view from A"). Where the two levers meet, and how long the one on the upper rod is
TURN=-5.6;PIVOT=-4.1;REACH=3.0                                     # the counter lever: how far to the side, how high, and from its pivot to each end


def places(crank):
    """the ball at the lower end of the shift lever, and the rod below it"""
    p=anchors.at('gearbox.shifter');b=np.array((p.x-.12,p.z-2.4,-p.y-.1));return b,(b[0]-crank[0],2.0)


def build(part,R,flat,A,crank,forks):
    cx,cy=crank;Q=lambda p:(cx+p[0],cy+p[1]);out=lambda a,r,c=UPPER:(c[0]+r*math.cos(math.radians(a)),c[1]+r*math.sin(math.radians(a)))
    hole=lambda c,z0,z1,r:rod(A(*Q(c),z0),A(*Q(c),z1),r,40)
    bar=lambda c,z0,z1,r,m='tr_shaft':R((*Q(c),z0),(*Q(c),z1),r,m,28)
    def limb(way,z,w=.42,t=.25,m='tr_fork'):
        """a flat arm through these places, round at every corner"""
        g=[bar(p,z-t,z+t,w,m) for p in way]
        for p,q in zip(way,way[1:]):
            d=np.array(q)-np.array(p);n=np.array((-d[1],d[0]))/np.linalg.norm(d)*w;g.append(flat([Q(np.array(e)+s*n) for e,s in((p,1),(q,1),(q,-1),(p,-1))],z-t,z+t,m))
        return g
    hub=lambda c,z,w,r=.62:cut(bar(c,z-w,z+w,r,'tr_fork'),[hole(c,z-w-1,z+w+1,.37)])
    def gate(k,m='tr_fork',lip=1.6):
        """the notch that the finger goes into: two prongs and what joins them behind the tip. `lip`: where the prongs begin. The one for reverse also moves in 5th, so it has to pass the interlock sleeve"""
        a=LANES[k];n=np.array((-math.sin(math.radians(a)),math.cos(math.radians(a))))*.2;box=lambda r0,r1,z0,z1:flat([Q(np.array(out(a,r))+s*n) for r,s in((r0,1),(r1,1),(r1,-1),(r0,-1))],z0,z1,m)
        return [box(lip,2.8,F+.36,F+.86),box(lip,2.8,F-.86,F-.36),box(2.4,2.8,F-.86,F+.86)]
    tail=lambda k,z:bar(out(LANES[k],2.75),F,z,.27,'tr_fork')
    side=((-4.9,-3.6),)
    # forks: half ring in the sleeve, arm to the rod, and for two of them the notch for the finger
    on=lambda c,g:[cut(q,[hole(c,-50,-96,.37)]) for q in g]
    part('gear_fork_12','tr_fork',*forks['12'],hub(UPPER,-78.8,1.3),*gate('12'),tail('12',-78.8),*on(UPPER,limb([out(LANES['12'],2.75),UPPER],-78.8,.35)))
    part('gear_fork_34','tr_fork',*forks['34'],hub(LOWER,F,1.0),*gate('34'),*on(LOWER,limb([out(LANES['34'],2.75),*side,LOWER],F)))
    # 5th and reverse: from the counter lever
    part('gear_fork_5r','tr_fork',*forks['5r'],hub(UPPER,-60.2,1.3),*on(UPPER,limb([UPPER,(TURN-.5,PIVOT+REACH)],-60.2)),R((*Q((TURN-.6,PIVOT+REACH)),-60.2),(*Q((TURN+.3,PIVOT+REACH)),-60.2),.26,'tr_shaft',20))
    part('gear_counter_lever','tr_fork',*[R((*Q((TURN-.2,PIVOT+s*REACH)),-60.2),(*Q((TURN+.2,PIVOT+s*REACH)),-60.2),.55,'tr_fork',28)-rod(A(*Q((TURN-1,PIVOT+s*REACH)),-60.2),A(*Q((TURN+1,PIVOT+s*REACH)),-60.2),.42,24) for s in(-1,1)],
        *[flat([Q((TURN-.2,PIVOT+s*(REACH-.45))),Q((TURN+.2,PIVOT+s*(REACH-.45))),Q((TURN+.2,PIVOT)),Q((TURN-.2,PIVOT))],-60.6,-59.8,'tr_fork') for s in(-1,1)],R((*Q((TURN-.35,PIVOT)),-60.2),(*Q((TURN+.35,PIVOT)),-60.2),.7,'tr_fork',28),R((*Q((TURN+.5,PIVOT)),-60.2),(*Q((TURN-1.2,PIVOT)),-60.2),.3,'tr_shaft',20))
    # the lower rod with the arm for reverse, and the arm for 5th and 6th, which takes this rod one way and the third rod the other way
    part('gear_shift_rod_lower','tr_shaft',bar(LOWER,-59,-77,.36),bar(LOWER,F+2.2,F+3.0,.62,'tr_fork'),*gate('r',lip=2.02),tail('r',F+2.6),*limb([out(LANES['r'],2.75),*side,LOWER],F+2.6),*limb([LOWER,(TURN+.5,PIVOT-REACH)],-60.2),R((*Q((TURN+.6,PIVOT-REACH)),-60.2),(*Q((TURN-.3,PIVOT-REACH)),-60.2),.26,'tr_shaft',20))
    part('gear_shift_arm','tr_fork',*[q-hole(LOWER,-50,-90,.37)-hole(THIRD,-50,-90,.37) for q in[*gate('5'),tail('5',F-2.6),*limb([out(LANES['5'],2.75),*side,LOWER,THIRD],F-2.6),bar(LOWER,F-2.9,F-2.3,.62,'tr_fork'),bar(THIRD,F-2.9,F-2.3,.62,'tr_fork')]])
    part('gear_fork_6','tr_fork',*forks['6'],bar(THIRD,-70.4,-93.5,.36),bar(THIRD,-91.3,-89.3,.62,'tr_fork'))
    # upper rod with the finger, and the sleeve around it: it turns with the finger, but stays when the finger goes to the front or the back, and its rim keeps the other notches where they are
    a=MIDDLE;n=np.array((-math.sin(math.radians(a)),math.cos(math.radians(a))))
    b,C=places(crank);C=np.array(C);d=np.array(UPPER)-C;L=float(np.linalg.norm(d));d/=L;meet=np.array(UPPER)-d*INNER
    part('gear_shift_rod_upper','tr_shaft',bar(UPPER,-57,FRONT-.6,.36),bar(UPPER,F-.3,F+.3,.6),flat([Q(np.array(out(a,r))+s*n*w) for r,s,w in((.3,1,.3),(TIP,1,.15),(TIP,-1,.15),(.3,-1,.3))],F-.28,F+.28,'tr_shaft'),
        *limb([UPPER,meet],FRONT,.36,.25,'tr_shaft'),paint(ball(A(*Q(meet),FRONT),.42,20),'tr_shaft'))
    rim=[flat([Q(out(a+t0,.75)),Q(out(a+t0,1.95)),Q(out(a+t1,1.95)),Q(out(a+t1,.75))],F-.26,F+.26,'tr_brass') for s in(-1,1) for t0,t1 in[(s*q,s*(q+12)) for q in(11,22,33,44,55)]]
    part('gear_interlock','tr_brass',*rim,*[cut(bar(UPPER,F+s*1.65,F+s*1.95,.95,'tr_brass'),[hole(UPPER,-60,-80,.37)]) for s in(-1,1)],*[flat([Q(out(a+t0,.7)),Q(out(a+t0,.95)),Q(out(a+t1,.95)),Q(out(a+t1,.7))],F-1.9,F+1.9,'tr_brass') for t0,t1 in((20,38),(-38,-20))])
    # control rod: a cup for the lever at the back, and a fork at the front that takes the ball on the upper rod
    top=(C[0],b[1]-cy);up=np.array((C[0],top[1]));cup=cut(bar(up,b[2]-.8,b[2]+.8,1.02,'tr_shaft'),[rod(A(b[0],b[1],b[2]),A(b[0],b[1]+3,b[2]),.72,28),ball(A(*b),.74,24)])
    e=meet-d*.2;part('gear_control_rod','tr_shaft',bar(C,b[2]-.7,FRONT+.5,.42),cup,cut(paint(rod(A(*Q(meet-d*.8),FRONT),A(*Q(meet+d*.25),FRONT),.72,28),'tr_shaft'),[ball(A(*Q(meet),FRONT),.45,20),rod(A(*Q(meet),FRONT),A(*Q(meet+d*2),FRONT),.5,24)]),*limb([C,meet-d*.75],FRONT,.4,.3,'tr_shaft'))
    dm=lambda p:[round((cx+float(p[0]))/10,4),round((cy+float(p[1]))/10,4)];p=anchors.at('gearbox.shifter')
    # for the app: when the finger swings to the next fork, the control rod and the lever turn by this much
    arm=L-INNER;c=math.degrees(math.asin(math.sin(math.radians(STEP))*INNER/arm));lean=math.degrees(math.asin((top[1]-C[1])*math.sin(math.radians(c))/2.4))
    return dict(upper=[*dm(UPPER),0],control=[*dm(C),0],counter=[*dm((TURN,PIVOT)),-6.02],lever=[round(p.x/10,4),round(p.z/10,4),round(-p.y/10,4)],swing=[STEP,round(-c,2),round(lean,2)])


def joints(joint,crank):
    cx,cy=crank;back=(0,0,-1);q=lambda p,z:(cx+p[0],cy+p[1],z);b,C=places(crank)
    joint('dash_shift_lever','gear_control_rod','rest',tuple(b),(0,-1,0),1.4,'itself','manual 2521');joint('gear_control_rod','gear_shift_rod_upper','rest',q((np.array(UPPER)-(np.array(UPPER)-C)/np.linalg.norm(np.array(UPPER)-C)*(INNER+.42)),FRONT),back,.8,'itself','manual 2521')
    joint('gear_shift_rod_upper','gear_interlock','bore',q((UPPER[0]+.36,UPPER[1]),F-1.8),back,.72,'itself','manual 2521')
    for f,z in(('gear_fork_5r',-60.2),('gear_fork_12',-78.8)):joint('gear_shift_rod_upper',f,'bore',q((UPPER[0]+.2,UPPER[1]),z),back,.72,'itself','manual 2521',id='.rod')
    for f,z in(('gear_fork_34',F),('gear_shift_arm',F-2.6)):joint('gear_shift_rod_lower',f,'bore',q((LOWER[0]+.2,LOWER[1]),z),back,.72,'itself','manual 2521',id='.rod')
    joint('gear_shift_arm','gear_fork_6','bore',q(THIRD,F-2.6),back,.72,'itself','manual 2521',id='.rod')
    joint('gear_shift_rod_lower','gear_counter_lever','bore',q((TURN,PIVOT-REACH-.29),-60.2),(1,0,0),.56,'itself','manual 2521');joint('gear_counter_lever','gear_fork_5r','bore',q((TURN,PIVOT+REACH+.29),-60.2),(1,0,0),.56,'itself','manual 2521')
