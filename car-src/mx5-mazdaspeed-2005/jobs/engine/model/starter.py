"""What moves in the starter, the flywheel and the clutch. x_engine.py builds them with the rest, in the same axes: cm, x driver's side, y up, z forward."""
import math
import numpy as np
from csg import paint,union,cut,rod,loft

# starter shaft and magnetic switch stand where their joints in `pwr_starter` are. From the distance to the crankshaft and the number of teeth follows their size
TEETH,RING=9,126
GO,PULL=1.8,1.1                       # how far the drive pinion and the plunger go
DISC=10.75                            # clutch disc, 215 mm across


def sorted_plate(flat):
    # corners counterclockwise and from back to front, else the piece comes out inside out
    def plate(p,z0,z1,m):
        turned=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,[*p[1:],p[0]]))<0;return flat(p[::-1] if turned else p,min(z0,z1),max(z0,z1),m)
    return plate


def build(part,mat,R,flat,A,crank,shaft,switch,hang):
    mat('in_copper',(.72,.33,.16),.85,.35);mat('in_facing',(.23,.17,.12),0,.85);mat('in_steel',(.36,.36,.38),.85,.38)
    (cx,cy),(sx,sy),(mx,my)=crank,shaft,switch;reach=math.hypot(cx-sx,cy-sy);M=2*reach/(TEETH+RING);to=math.atan2(sy-cy,sx-cx)
    plate=sorted_plate(flat)
    hole=lambda x,y,z0,z1,r,n=48:rod(A(x,y,z0),A(x,y,z1),r,n)
    tube=lambda x,y,z0,z1,r,q,m,n=48:R((x,y,z0),(x,y,z1),r,m,n)-hole(x,y,z0+1,z1-1,q,n) if z0>z1 else None
    def gear(x,y,n,z0,z1,m,at):
        rp=n*M/2;p=[]
        for i in range(n):
            for r,h,s in((rp-M,.235*math.pi*M+.364*M,-1),(rp+.8*M,.235*math.pi*M-.291*M,-1),(rp+.8*M,.235*math.pi*M-.291*M,1),(rp-M,.235*math.pi*M+.364*M,1)):
                t=at+2*math.pi*i/n+s*h/r;p.append((x+r*math.cos(t),y+r*math.sin(t)))
        return plate(p,z0,z1,m)
    around=lambda n,r,at=0:[(cx+r*math.cos(at+2*math.pi*i/n),cy+r*math.sin(at+2*math.pi*i/n),at+2*math.pi*i/n) for i in range(n)]
    # ---- starter
    hang('pwr_starter.starter_armature')
    slots=[plate([(sx+a*math.cos(t)-b*math.sin(t),sy+a*math.sin(t)+b*math.cos(t)) for a,b in((2.2,-.1),(3,-.1),(3,.1),(2.2,.1))],-26,-33,'in_copper') for t in np.linspace(0,2*math.pi,19)[:-1]]
    slits=[plate([(sx+a*math.cos(t)-b*math.sin(t),sy+a*math.sin(t)+b*math.cos(t)) for a,b in((1.35,-.04),(2,-.04),(2,.04),(1.35,.04))],-24,-26,'in_ring') for t in np.linspace(0,2*math.pi,25)[:-1]]
    part('starter_armature','in_forged',R((sx,sy,-22.6),(sx,sy,-45),.5,'in_ground',32),cut(R((sx,sy,-26.6),(sx,sy,-32.6),2.6,'in_steel',72),slots),R((sx,sy,-25.8),(sx,sy,-33.4),2.05,'in_copper',48),cut(R((sx,sy,-24.2),(sx,sy,-25.9),1.5,'in_copper',48),slits))
    part('starter_brushes','in_ring',*[plate([(sx+a*math.cos(t)-b*math.sin(t),sy+a*math.sin(t)+b*math.cos(t)) for a,b in((1.52,-.4),(2.7,-.4),(2.7,.4),(1.52,.4))],-24.5,-25.6,'in_ring') for t in(.79,2.36,3.93,5.5)])
    part('starter_pinion','in_ground',cut(union([gear(sx,sy,TEETH,-40.8,-42.4,'in_ground',to+math.pi+math.pi/TEETH),R((sx,sy,-38.8),(sx,sy,-40.7),1.65,'in_forged',48),R((sx,sy,-40.6),(sx,sy,-40.9),1.2,'in_ground',32),
        R((sx,sy,-37.2),(sx,sy,-39),.85,'in_ground',32),R((sx,sy,-37.2),(sx,sy,-37.45),1.35,'in_ground',40),R((sx,sy,-38.45),(sx,sy,-38.7),1.35,'in_ground',40)]),[hole(sx,sy,-30,-46,.52,32)]))
    # the winding is cut open, so that the plunger can be seen
    wind=union([tube(mx,my,-31.3,-35.3,2.15,1.05,'in_copper'),tube(mx,my,-31.1,-31.35,2.4,1.05,'in_ring'),tube(mx,my,-35.25,-35.5,2.4,1.05,'in_ring')])
    part('starter_winding','in_copper',cut(wind,[plate([(mx-4,my-.2),(mx,my-.2),(mx,my+4),(mx-4,my+4)],-30,-37,'in_copper')]))
    part('starter_plunger','in_steel',R((mx,my,-32.6),(mx,my,-37),.95,'in_steel',40),R((mx,my,-30.8),(mx,my,-32.7),.25,'in_steel',20),R((mx,my,-30.7),(mx,my,-30.95),1.6,'in_copper',48),*[plate([(mx+s*.42-.13,my-.55),(mx+s*.42+.13,my-.55),(mx+s*.42+.13,my+.55),(mx+s*.42-.13,my+.55)],-36.9,-38.3,'in_steel') for s in(-1,1)],R((mx-.65,my,-37.8),(mx+.65,my,-37.8),.2,'in_ground',20))
    part('starter_contacts','in_copper',*[R((mx,y,-29.2),(mx,y,-29.6),.75,'in_copper',32) for y in(-29.4,-31.35)])
    y0=my-(my-sy)*PULL/(PULL+GO)
    # corners go round the middle of a plate, so a fork is put together from plain bars
    bar=lambda a,b,w,z0,z1:(lambda n:plate([(a[0]+n[0],a[1]+n[1]),(a[0]-n[0],a[1]-n[1]),(b[0]-n[0],b[1]-n[1]),(b[0]+n[0],b[1]+n[1])],z0,z1,'in_steel'))((-(b[1]-a[1])*w/2/math.dist(a,b),(b[0]-a[0])*w/2/math.dist(a,b)))
    chain=lambda w,z0,z1,*p:[bar(a,b,w,z0,z1) for a,b in zip(p,p[1:])]+[R((*q,z0),(*q,z1),w/2,'in_steel',20) for q in p[1:-1]]
    neck=(mx,y0-.6);part('starter_fork','in_steel',*chain(.5,-37.65,-38.05,(mx,my+.5),neck),*[q for t in(-1,1) for q in chain(.5,-37.65,-38.05,neck,(sx+t*1.15,sy+1.3),(sx+t*1.15,sy-.5))],R((mx-.9,y0,-37.85),(mx+.9,y0,-37.85),.3,'in_ground',24))
    # ---- flywheel with its ring gear
    hang('crankshaft.flywheel')
    f='in_steel';ring=cut(gear(cx,cy,RING,-42.7,-44.1,'in_ground',to),[hole(cx,cy,-40,-46,14.9,120)])
    body=cut(union([R((cx,cy,-41.4),(cx,cy,-43.6),14.93,f,120),R((cx,cy,-40.8),(cx,cy,-42.5),5,f,64)]),[hole(cx,cy,-42.2,-45,5.8,64),hole(cx,cy,-40,-46,1.4,32),(R((cx,cy,-40.5),(cx,cy,-42.1),13.2,f,96)-hole(cx,cy,-40,-43,6.4,64))])
    part('flywheel',f,body,ring,*[R((x,y,-42.1),(x,y,-42.9),.85,'in_zinc',6) for x,y,_ in around(6,3)])
    # ---- clutch
    disc=[tube(cx,cy,z,z-.32,DISC,7.4,'in_facing',96) for z in(-43.62,-44.06)]
    grooves=[plate([(cx+a*math.cos(t)-b*math.sin(t),cy+a*math.sin(t)+b*math.cos(t)) for a,b in((7,-.07),(11,-.07),(11,.07),(7,.07))],z,z-1,'in_facing') for t in np.linspace(0,2*math.pi,21)[:-1] for z in(-42.75,-44.25)]
    springs=[R((x+.95*math.sin(t),y-.95*math.cos(t),-44),(x-.95*math.sin(t),y+.95*math.cos(t),-44),.62,'in_spring',20) for x,y,t in around(6,4)]
    part('clutch_disc',f,cut(union(disc),grooves),R((cx,cy,-43.9),(cx,cy,-44.1),8,f,72)-hole(cx,cy,-43,-46,1.06,32),R((cx,cy,-42.9),(cx,cy,-45.6),1.75,f,40)-hole(cx,cy,-42,-47,1.06,32),*springs)
    part('clutch_pressure_plate',f,tube(cx,cy,-44.39,-45.9,DISC+.1,7.2,f,96))
    shell=cut(union([R((cx,cy,-43.6),(cx,cy,-43.9),13.2,'in_forged',96),R((cx,cy,-43.7),(cx,cy,-47.5),12.2,'in_forged',96,11.6)]),[R((cx,cy,-43),(cx,cy,-47.2),11.95,'in_forged',96,11.3),hole(cx,cy,-46,-49,7.3,72)]+[R((cx+13*math.cos(t),cy+13*math.sin(t),-45.4),(cx+9*math.cos(t),cy+9*math.sin(t),-45.4),1.2,'in_forged',24) for t in np.radians(range(30,390,60))])
    part('clutch_cover','in_forged',shell,*[R((x,y,-43.8),(x,y,-44.5),.6,'in_zinc',6) for x,y,_ in around(6,12.55)])
    # a cone of fingers. It leans on the edge of the cover (z -47.2): the bearing pushes their tips forward, and the outer edge goes back
    N=18;fing=[]
    for i in range(N):
        t=2*math.pi*i/N;q=[]
        for r,z,w in((10.6,-46.0,1.62),(7.4,-47.05,1.1),(2.5,-48.4,.36)):q.append([A(cx+r*math.cos(t)-b*math.sin(t),cy+r*math.sin(t)+b*math.cos(t),z+d) for b,d in((-w,0),(w,0),(w,.22),(-w,.22))])
        fing.append(q)
    part('clutch_diaphragm','in_spring',*[paint(loft(q),'in_spring') for q in fing])
    part('clutch_release_bearing','in_ground',tube(cx,cy,-48.5,-49.7,3.2,1.95,'in_ground',56),tube(cx,cy,-49.6,-51.6,2.4,1.95,'in_forged',48),tube(cx,cy,-50.1,-50.4,3.3,1.95,'in_forged',48))
    split=(cx-4.2,cy-1);part('clutch_fork_arm','in_steel',*chain(1.5,-50.5,-51.1,(-9,-47.9),split),*[q for t in(-1,1) for q in chain(1.1,-50.5,-51.1,split,(cx-1.9,cy+t*3.1),(cx+1.6,cy+t*3.1))])
    # push rod of the release cylinder. The whole rod is in its boot until the pedal goes down
    hang('clutch_release_cylinder.clutch_release_rod');part('clutch_release_rod','in_steel',tube(-18.8,-48.4,-51.2,-54.95,.42,.05,'in_steel',20))
    return dict(reach=round(reach,3),pinion=round(TEETH*M/2,3),ring=round(RING*M/2,3),fork_pivot=round(y0,3),fork_turn=round(math.degrees(math.atan(PULL/(my-y0))),1))


def joints(joint,crank,shaft,switch,hang):
    """how they hold each other: a, b, type, place, direction, size, what holds them"""
    (cx,cy),(sx,sy),(mx,my)=crank,shaft,switch;back=(0,0,-1);side=(0,1,0)
    for a,b,t,at,d,size in(('crankshaft','flywheel','face',(cx+3.6,cy,-40.8),back,1),('flywheel','clutch_disc','rest',(cx+9,cy+.5,-43.61),back,1.5),('clutch_disc','clutch_pressure_plate','rest',(cx+9,cy+.5,-44.385),back,1.5),
        ('flywheel','clutch_cover','face',(cx+12.6,cy+2.6,-43.6),back,1),('clutch_cover','clutch_diaphragm','rest',(cx+7.6,cy,-47.1),back,1),('clutch_diaphragm','clutch_release_bearing','rest',(cx+2.7,cy,-48.45),back,.8),
        ('clutch_release_cylinder','clutch_release_rod','bore',(-18.8,-48.4,-54.4),back,.8),('clutch_release_bearing','clutch_fork_arm','rest',(cx,cy+3.1,-50.45),back,.8),('clutch_fork_arm','clutch_release_fork','weld',(-8.5,-47.9,-51.5),back,1.5),
        ('starter_armature','starter_pinion','bore',(sx,sy,-39.5),back,1),('starter_armature','starter_brushes','rest',(sx+1.51*.7071,sy+1.51*.7071,-25),(.7071,.7071,0),.7),
        ('starter_pinion','starter_fork','rest',(sx+1.15,sy,-37.85),back,.6),('starter_plunger','starter_fork','rest',(mx,my+.1,-37.85),back,.4),('pwr_starter','starter_armature','bore',(sx,sy,-44.8),back,1),
        ('pwr_starter','starter_winding','face',(mx,my-1.6,-35.5),back,1),('pwr_starter','starter_contacts','face',(mx,-29.4,-29.2),back,1),('starter_winding','starter_plunger','bore',(mx,my,-34),back,1.9)):hang(next((k for k in('clutch_release_cylinder.clutch_release_rod',) if k==a+'.'+b),'pwr_starter.starter_armature' if 'starter' in a else 'crankshaft.flywheel'));joint(a,b,t,at,d,size,'itself')
