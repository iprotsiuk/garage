"""Bolts, nuts and small parts for the second set of jobs: discs, shocks, stabilizer links, alternator, starter, doors, seats, console and hardtop.
Which ones there are and what they hold: the 2006 MX-5 2.0 workshop manual. Places are set to the parts around them. Nothing here was measured on the car."""
from lib import *
def make():
    up=(0,1,0); down=(0,-1,0); fwd=(0,0,1); aft=(0,0,-1); zinc=M('zinc',(.6,.58,.5),.85,.35); alu=M('service_alloy',(.5,.51,.52),.7,.4); grey=M('connector_grey',(.2,.2,.21),0,.6); red=M('cap_red',(.6,.05,.04),0,.5); galv=M('galvanized',(.5,.52,.53),.7,.45); cone=M('speaker_cone',(.03,.03,.033),0,.9)
    hexa=lambda c,d,r,h,mat=zinc:lathe(c,d,[(0,r),(h*.85,r),(h,r*.85),(h,.001)],mat,6,a=20); shaft=lambda c,d,r,h,mat=zinc:lathe(c,d,[(0,r),(h,r),(h,.001)],mat,12)
    def bolt(c,d,r=.1,h=.1,L=.35): c,k=np.array(c,float),axis(d)[0]; return [lathe(tuple(c),d,[(-.02,r*1.5),(.02,r*1.5),(.02,.001)],zinc,16),hexa(tuple(c+k*.02),d,r,h),shaft(tuple(c),tuple(-k),r*.6,L)]
    nut=lambda c,d,r=.11,h=.12:[lathe(c,d,[(0,r*1.4),(.03,r*1.4),(.03,.001)],zinc,16),hexa(tuple(np.array(c,float)+axis(d)[0]*.03),d,r,h)]
    screw=lambda c,d,r=.09,L=.3:[lathe(c,d,[(-.01,r),(.02,r),(.05,r*.7),(.05,.001)],zinc,16),shaft(c,tuple(-np.array(d,float)),r*.4,L)]
    NOW[0]='service'
    for s,e in ((1,''),(-1,'_r')):
        # ---- brakes
        for w,z0,sg,th,xo in (('front',0,-1,.22,8.42),('rear',-23.3,1,.1,8.45)):
            u=xo-.82; A=math.pi/2*sg+.15*sg; join(f'{w}_bracket_bolts{e}',[k for t in (-.42,.42) for k in bolt((s*(u-th-.52),3+.78*math.cos(A+t),z0+.78*math.sin(A+t)),(-s,0,0),.12,.12,.4)])
        join('front_disc_screws'+e,[k for a in (.63,.63+math.pi) for k in screw((s*7.975,3+.53*math.cos(a),.53*math.sin(a)),(s,0,0),.07,.2)])
        # ---- suspension
        join('front_shock_nuts'+e,[k for t in (.9,2.9,4.8) for k in nut((s*5.05+.79*math.cos(t),6.46,-.45+.79*math.sin(t)),up,.13,.12)])
        join('front_shock_bolt'+e,bolt((s*5.35,2.38,.02),fwd,.13,.13,.8)); join('front_upper_arm_bolts'+e,bolt((s*4.35,4.95,1.05),fwd,.12,.12,.45)+bolt((s*4.35,4.95,-1.45),aft,.12,.12,.45))
        join('front_upper_joint_nut'+e,nut((s*5.68,4.42,-.15),down,.12,.13))
        join('rear_shock_nuts'+e,[k for z in (-.6,.6) for k in nut((s*5.27,6.2,-23.95+z),up,.13,.12)]); join('rear_shock_bolt'+e,bolt((s*5.45,2.52,-24.1),aft,.13,.13,.8))
        join('rear_upper_link_bolt'+e,bolt((s*3.2,4.3,-24.32),aft,.12,.12,.45))
        for w,p,q in (('front',(5.75,2.75,.55),(5.8,3.95,.35)),('rear',(5.6,3.6,-24.5),(5.85,2.75,-24.2))):
            p,q=[np.array((s*k[0],k[1],k[2])) for k in (p,q)]; join(f'{w}_link{e}',[tube([tuple(p),tuple((p+q)/2),tuple(q)],.05,steel,10,1)]+[lathe(tuple(k-np.array((s*.11,0,0))),(s,0,0),[(0,.12),(.04,.15),(.2,.15),(.24,.1),(.24,.001)],rubber,18) for k in (p,q)])
            join(f'{w}_link_nuts{e}',[j for k in (p,q) for j in nut(tuple(k-np.array((s*.12,0,0))),(-s,0,0),.09,.1)])
        # ---- doors
        join('door_woofer'+e,[lathe((s*6.98,4.45,-9.1),(-s,0,0),[(-.5,.35),(-.4,.4),(-.38,.55),(0,.86),(.06,.95),(.12,.95),(.12,.84),(.08,.8),(-.08,.3),(-.06,.001)],cone,40)]+[k for a in (.8,2.4,3.95,5.5) for k in screw((s*6.86,4.45+.9*math.cos(a),-9.1+.9*math.sin(a)),(-s,0,0),.06,.2)])
        join('door_tweeter'+e,[lathe((s*6.98,6.32,-9.35),(-s,0,0),[(-.2,.25),(0,.4),(.1,.4),(.1,.33),(.03,.1),(.04,.001)],cone,28)]); join('door_speaker_plugs'+e,[box(sorted((s*7.0,s*7.2)),(5.35,5.5),(-9.2,-9.0),grey,.02,.02),box(sorted((s*7.0,s*7.2)),(6.72,6.84),(-9.45,-9.25),grey,.02,.02)])
        o=[(-10.25,3.75),(-10.25,7.9),(-12.6,8.15),(-16.6,8.05),(-16.75,5.4),(-15.9,3.75)]
        join('door_module'+e,[loft([[(s*x,y,z) for z,y in rounded(o,.4,5)] for x in (7.0,7.05)],galv,a=30)]+[tube([(s*6.99,y,z) for y,z in q],.04,galv,8,1) for q in (((4.3,-10.8),(6,-13),(7.6,-15.8)),((7.4,-10.9),(6,-13),(4.3,-15.6)))]); join('door_module_screws'+e,[k for z,y in ((-10.4,4.2),(-10.4,7.4),(-12.6,7.95),(-15.0,7.9),(-16.45,7.6),(-16.55,5.6),(-15.7,3.95),(-13.2,3.95)) for k in screw((s*6.98,y,z),(-s,0,0),.08,.2)])
        join('glass_nuts'+e,[k for z in (-11.25,-14.6) for k in nut((s*7.12,6.0,z),(-s,0,0),.08,.09)])
        join('door_trim_screws'+e,[k for x,y,z in ((6.5,7.74,-11.35),(6.35,6.78,-10.86),(6.5,5.38,-11.28)) for k in screw((s*x,y,z),(-s,0,0),.07,.3)])
        join('mirror_bolts'+e,bolt((s*7.45,7.6,-10.3),up,.06,.07,.4)+bolt((s*7.45,7.6,-10.8),up,.06,.07,.4))
        # ---- seats, hardtop
        join('seat_bolts'+e,[k for a in (-1.6,1.6) for z in (-11.75,-15.65) for k in bolt((s*(3.72+a),2.62,z),up,.12,.12,.3)])
        join('side_locks'+e,[box(sorted((s*6.1,s*6.45)),(8.55,9.15),(-18.35,-17.95),black,.06,.05),tube([(s*6.05,9.05,-18.15),(s*5.98,8.8,-18.1),(s*6.0,8.5,-18.1)],.055,chrome,10,2),lathe((s*6.05,9.05,-18.35),fwd,[(0,.07),(.4,.07),(.4,.001)],chrome,14)])
    # ---- starter and alternator
    join('starter_bolts',[k for x,y in ((1.0,4.15),(1.72,4.2)) for k in (lathe((x,y,-3.45),fwd,[(0,.15),(.2,.15),(.2,.001)],cast,18),*bolt((x,y,-3.24),fwd,.1,.11,.4))])
    a=(-1.79,5.58); ears=((-1.18,6.12),(-1.22,5.02),(-2.38,5.05)); join('alternator_bolts',[k for x,y in ears for k in (lathe((x,y,-.15),fwd,[(0,.13),(.7,.13),(.7,.001)],cast,18),*bolt((x,y,.57),fwd,.09,.1,.9))])
    join('alternator_terminals',[*nut((-2.15,5.85,-.34),aft,.07,.09),lathe((-2.15,5.85,-.4),aft,[(0,.1),(.1,.13),(.2,.12),(.22,.001)],red,18),box((-1.65,-1.35),(5.7,5.85),(-.55,-.33),grey,.03,.02)])
    join('alternator_duct',[loft([[(x,y,z) for x,z in rounded([(-3.0,-.95),(-1.9,-.95),(-1.9,-.62),(-3.0,-.62)],.08,4)] for y in (5.0,6.15)],black)])
    # ---- cabin
    join('console_screws',[k for x,y,z in ((.7,4.98,-10.1),(-.7,4.98,-10.1),(.55,5.8,-17.35),(-.55,5.8,-17.35)) for k in screw((x,y,z),up,.08,.3)]); join('amplifier_bolts',[k for x,y in ((3.6,6.98),(5.2,6.98),(3.6,6.4),(5.2,6.5)) for k in bolt((x,y,-18.93),fwd,.06,.07,.15)]); join('amplifier_plug',[box((3.3,3.55),(6.55,6.85),(-19.12,-19.0),grey,.03,.02)])
    join('clutch_pushrod',[shaft((4.52,5.2,-6.25),(0,.05,1),.045,.95,steel),hexa((4.52,5.215,-5.9),(0,.05,1),.08,.09),panel((4.52,5.2,-6.3),(1,0,0),(0,1,0),.22,.2,.1,steel,.03)])
    join('horn_bolt',bolt((-1.9,5.08,5.65),fwd,.08,.09,.25))
    w=bpy.data.objects['wipers']; W=np.array([(v.co.x,v.co.z,-v.co.y) for v in w.data.vertices])
    def piv(x,z): k=W[np.argmin(np.hypot(W[:,0]-x,W[:,2]-z))]; return (float(x),float(k[1])+.03,float(z))
    join('wiper_nuts',[k for x,z in ((3.05,-6.63),(-1.32,-6.54)) for k in nut(piv(x,z),up,.1,.12)])
    # ---- radiator, throttle body, tie rods, latches
    join('radiator_lower_brackets',[k for s in (1,-1) for k in (box(sorted((s*2.2,s*2.9)),(2.86,2.96),(4.35,5.0),steel,.05,.03),*bolt((s*2.75,2.85,4.5),down,.09,.1,.25))]); join('radiator_upper_brackets',[k for s in (1,-1) for k in (box(sorted((s*2.35,s*2.85)),(6.3,6.38),(4.4,4.85),steel,.05,.03),*bolt((s*2.6,6.39,4.55),up,.07,.08,.2))])
    join('throttle_bolts',[k for a in (.78,2.35,3.93,5.5) for k in bolt((2.75+.5*math.cos(a)+.02,6.35+.5*math.sin(a),-.5),(.12,0,1),.06,.07,.3)])
    for s,e in ((1,''),(-1,'_r')):
        join('tie_rod_end'+e,[lathe((s*6.05,2.5,.93),up,[(0,.1),(.03,.15),(.2,.15),(.26,.07),(.45,.05),(.45,.001)],M('chassis_black',(.03,.031,.034),.3,.6),16),lathe((s*5.55,2.735,.985),(s,-.035,-.13),[(0,.1),(.4,.12),(.4,.001)],steel,14)]); join('tie_rod_nut'+e,nut((s*6.05,2.86,.92),up,.1,.11)); join('tie_rod_locknut'+e,[hexa((s*5.42,2.74,1.0),(s,-.035,-.13),.13,.12)])
        join('door_latch_screws'+e,[k for x,y in ((7.12,5.75),(7.3,6.05),(7.12,6.35)) for k in screw((s*x,y,-17.62),aft,.07,.25)])
    join('trunk_latch',[box((-.4,.4),(7.35,7.85),(-30.32,-30.05),black,.05,.04),box((-.12,.12),(7.2,7.4),(-30.25,-30.12),zinc,.03,.02)]+[k for x in (-.52,.52) for k in bolt((x,7.7,-30.03),fwd,.07,.08,.2)])
