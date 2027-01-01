"""The small parts that jobs need: plugs, filters, bulbs, sensors, pads, and what sits in the doors. And the tools that hold the car up.
Which parts there are, how they join and in what order they come off: the 2006 MX-5 2.0 workshop manual. Places are set to the parts around them. Nothing here was measured on the car."""
from lib import *
def make():
    up=(0,1,0); alu=M('service_alloy',(.5,.51,.52),.7,.4); zinc=M('zinc',(.6,.58,.5),.85,.35); white=M('plug_white',(.82,.82,.8),0,.35); orange=M('filter_orange',(.62,.42,.16),0,.8); blue=M('filter_blue',(.05,.12,.3),.2,.4); red=M('cap_red',(.6,.05,.04),0,.5); pad=M('pad_lining',(.12,.105,.095),0,.95); glass=clear('bulb_glass',(.95,.95,.9),.45); amber=clear('bulb_amber',(1,.45,.05),.7); grey=M('connector_grey',(.2,.2,.21),0,.6)
    hexa=lambda c,d,r,h,mat=zinc:lathe(c,d,[(0,r),(h*.85,r),(h,r*.85),(h,.001)],mat,6,a=20); shaft=lambda c,d,r,h,mat=zinc:lathe(c,d,[(0,r),(h,r),(h,.001)],mat,12)
    def bolt(c,d,r=.1,h=.1,L=.35): c,k=np.array(c,float),axis(d)[0]; return [lathe(tuple(c),d,[(-.02,r*1.5),(.02,r*1.5),(.02,.001)],zinc,16),hexa(tuple(c+k*.02),d,r,h),shaft(tuple(c),tuple(-k),r*.6,L)]
    both=((1,''),(-1,'_r')); X=lambda s,p:[(s*x,y,z) for x,y,z in p]
    NOW[0]='service'
    # ---- ignition: four coils down the middle of the head, a spark plug under each
    CZ=(-.62,-1.58,-2.54,-3.5); cx=-.2
    join('plug_wells',[ring((cx,7.63,z),up,.17,.03,rubber,24,6) for z in CZ])
    join('ignition_coils',[k for z in CZ for k in (lathe((cx,5.95,z),up,[(0,.09),(.3,.12),(1.55,.12),(1.62,.16),(1.68,.16),(1.68,.001)],black,16),box((cx-.2,cx+.2),(7.6,7.76),(z-.16,z+.16),black,.05,.03),box((cx+.18,cx+.42),(7.62,7.72),(z-.1,z+.1),black,.03,.02))])
    join('coil_connectors',[box((cx+.4,cx+.62),(7.6,7.74),(z-.11,z+.11),grey,.03,.02) for z in CZ])
    join('coil_bolts',[k for z in CZ for k in bolt((cx-.28,7.68,z),up,.05,.06,.25)])
    join('spark_plugs',[k for z in CZ for k in (lathe((cx,5.0,z),up,[(0,.055),(.26,.06),(.26,.09),(.34,.1),(.34,.001)],zinc,16),hexa((cx,5.34,z),up,.1,.16),lathe((cx,5.5,z),up,[(0,.06),(.42,.05),(.42,.03),(.55,.03),(.55,.001)],white,16),tube([(cx+.04,5.0,z),(cx+.045,4.94,z),(cx,4.93,z)],.012,zinc,6,2))])
    # ---- oil
    join('oil_filter',[lathe((1.42,3.75,-1.1),(.45,-1,.12),[(-.06,.3),(0,.36),(.08,.38),(.85,.38),(.93,.33),(.95,.001)],blue,40)]+[ring((1.42,3.72,-1.1),(.45,-1,.12),.27,.035,rubber,28,6)])
    d=axis((.45,-1,.12)); join('oil_filter_flutes',[tube([tuple(np.array((1.42,3.75,-1.1))+d[0]*h+.375*(d[1]*math.cos(t)+d[2]*math.sin(t))) for h in (.62,.75,.88)],.02,blue,6,1) for t in T(15)])
    join('oil_filter_seat',[lathe((1.2,3.92,-1.12),(.45,-1,.12),[(-.3,.4),(.18,.4),(.2,.34),(.2,.001)],alu,28)])
    join('oil_drain_plug',bolt((-.35,2.4,-3.55),(0,-1,0),.13,.12,.2)); join('oil_drain_washer',[ring((-.35,2.375,-3.55),up,.15,.03,M('copper',(.65,.32,.16),.9,.3),24,6,.5)])
    # ---- intake: the element between the two halves of its box
    fl=[box((x,x+.045),(5.5,6.66),(2.78,3.0),orange,.01,.005) for x in np.arange(.36,2.86,.085)]
    join('air_filter',fl+[box((.28,2.94),(5.42,5.56),(2.74,3.04),black,.03,.02),box((.28,2.94),(6.6,6.74),(2.74,3.04),black,.03,.02),box((.24,.38),(5.42,6.74),(2.74,3.04),black,.03,.02),box((2.84,2.98),(5.42,6.74),(2.74,3.04),black,.03,.02)])
    # ---- battery
    P={'plus':(-1.3,2.35),'minus':(-2.85,2.35)}
    join('battery_posts',[lathe((x,6.62,z),up,[(0,.12),(.18,.105),(.18,.001)],M('lead',(.3,.3,.32),.6,.6),18) for x,z in P.values()])
    for k,(x,z) in P.items(): join('battery_'+k,[ring((x,6.74,z),up,.13,.05,zinc,24,8,1.2),box((x-.08,x+.08),(6.67,6.81),(z+.12,z+.34),zinc,.02,.02)]+bolt((x+.09,6.74,z+.26),(1,0,0),.055,.06,.22)+([box((x-.2,x+.2),(6.82,6.88),(z-.18,z+.36),red,.06,.03)] if k=='plus' else []))
    join('battery_clamp',[box((-2.12,-1.98),(6.66,6.74),(.95,2.85),steel,.03,.02)]+[tube([(-2.05,y,z) for y in (6.74,6.2,5.5)],.035,zinc,8,1) for z in (1.02,2.78)]); join('battery_clamp_nuts',[hexa((-2.05,6.74,z),up,.07,.08) for z in (1.02,2.78)])
    join('battery_tray',[box((-3.3,-.85),(5.2,5.33),(1.0,2.8),black,.1,.04)])
    # ---- cooling
    join('radiator_drain_plug',[lathe((2.75,3.0,4.44),(0,0,-1),[(0,.13),(.1,.13),(.12,.1),(.12,.001)],black,18),box((2.63,2.87),(2.98,3.02),(4.24,4.32),black,.01,.01)])
    join('thermostat',[lathe((1.5,5.0,-.5),(1,.05,-.1),[(0,.4),(.16,.42),(.3,.36),(.75,.26),(1.15,.24),(1.15,.001)],alu,28),tube([(1.95,5.05,-.55),(2.1,5.35,-.5),(2.2,5.6,-.45)],.12,alu,14,2)]); join('thermostat_bolts',[k for a in (.6,2.7,4.8) for k in bolt((1.66,5.0+.36*math.cos(a),-.5+.36*math.sin(a)),(1,.05,-.1),.06,.07,.3)])
    join('water_pump_bolts',[k for a in (.5,2.6,4.7) for k in bolt((1.4+.42*math.cos(a),5.75+.42*math.sin(a),.8),(0,0,1),.05,.05,.3)]); join('water_pump_pulley_bolts',[k for a in (.2,2.3,4.4) for k in bolt((1.4+.17*math.cos(a),5.75+.17*math.sin(a),1.1),(0,0,1),.05,.05,.2)])
    # ---- starting
    join('starter',[lathe((1.35,4.55,-3.35),(0,0,1),[(-.25,.3),(0,.4),(.35,.4),(.4,.36),(1.35,.36),(1.42,.28),(1.42,.001)],cast,32),lathe((1.75,4.95,-3.1),(0,0,1),[(0,.18),(.05,.22),(.75,.22),(.8,.16),(.8,.001)],zinc,24)]); join('starter_terminals',[hexa((1.68,5.02,-2.3),(0,0,1),.07,.1),shaft((1.68,5.02,-2.3),(0,0,1),.035,.18),box((1.82,1.92),(4.82,4.9),(-2.3,-2.18),grey,.02,.01)])
    # ---- fuel and engine sensors
    join('fuel_rail',[tube([(1.45,7.1,.05),(1.45,7.1,-2),(1.45,7.1,-3.95)],.09,alu,14,1)]+[hexa((1.45,7.1,.05),(0,0,1),.11,.14)]); join('injectors',[k for z in CZ for k in (lathe((1.42,7.08,z),(-.35,-1,0),[(0,.07),(.2,.09),(.45,.09),(.5,.05),(.7,.04),(.7,.001)],black,14),box((1.42,1.62),(6.78,6.9),(z-.07,z+.07),grey,.02,.01))])
    join('crank_sensor',[box((-1.05,-.85),(4.55,4.8),(.62,.85),black,.03,.02)]); join('cam_sensor',[lathe((.85,7.4,-4.05),(0,0,-1),[(0,.09),(.18,.09),(.18,.001)],black,14)]); join('coolant_sensor',[hexa((1.2,6.6,-4.05),(1,0,-.4),.09,.1),shaft((1.28,6.6,-4.09),(1,0,-.4),.07,.16,grey)])
    join('oil_pressure_sensor',[hexa((1.5,4.35,-1.6),(1,0,0),.1,.1),shaft((1.6,4.35,-1.6),(1,0,0),.075,.2,black)])
    def o2(c,dd): c=np.array(c,float); e=np.array(axis(dd)[0]); return [hexa(tuple(c),dd,.11,.12),shaft(tuple(c+e*.12),dd,.07,.3,steel),tube([tuple(c+e*.4),tuple(c+e*.7+np.array((0,.15,0))),tuple(c+e*.75+np.array((0,.6,-.1)))],.03,black,8,3)]
    join('oxygen_sensor_front',o2((-2.95,4.85,-1.9),(-1,.2,.1))); join('oxygen_sensor_rear',o2((-2.45,2.85,-2.9),(-1,.35,0)))
    join('pcm',[box((.35,2.85),(4.75,5.2),(2.2,4.0),alu,.08,.05)]+[box((x,x+.04),(5.2,5.27),(2.3,3.9),alu,.01,.01) for x in np.arange(.5,2.75,.16)]+[box((.6,2.6),(4.8,5.12),(4.0,4.22),grey,.04,.03)])
    join('engine_mounts',[k for s in (1,-1) for k in (lathe((s*2.15,3.45,-1.5),up,[(0,.42),(.1,.45),(.6,.4),(.62,.001)],rubber,24),panel((s*1.75,4.15,-1.5),(s*1,.25,0),(0,0,1),1.0,.6,.12,cast,.08))])
    join('horn',[lathe((-1.9,4.4,5.55),(0,0,1),[(0,.12),(.1,.4),(.2,.43),(.28,.4),(.3,.001)],black,32),box((-1.95,-1.85),(4.7,5.2),(5.55,5.62),steel,.02,.01)])
    join('wiper_motor',[lathe((1.9,7.6,-4.6),(1,0,0),[(0,.2),(.1,.28),(.9,.28),(.95,.2),(.95,.001)],zinc,24),block([(1.2,-4.35),(1.95,-4.35),(1.95,-4.9),(1.2,-4.9)],7.4,7.85,alu,.1,.05)]); join('washer_pump',[lathe((-4.75,3.95,1.35),(0,1,0),[(-.35,.16),(.2,.16),(.22,.001)],black,18)])
    # ---- gearbox, clutch and differential
    join('gearbox_fill_plug',bolt((.8,3.85,-7.4),(1,0,0),.15,.13,.2)); join('gearbox_drain_plug',bolt((-.1,2.75,-7.2),(0,-1,0),.15,.13,.2)); join('gearbox_drain_washer',[ring((-.1,2.725,-7.2),up,.17,.03,zinc,24,6,.5)])
    join('clutch_cylinder',[lathe((1.3,4.35,-5.2),(0,.05,1),[(-.05,.12),(0,.24),(.75,.24),(.8,.12),(.8,.001)],alu,24),panel((1.15,4.35,-4.75),(0,1,0),(0,0,1),.75,.24,.1,alu,.08)]); join('clutch_bleeder',[hexa((1.42,4.58,-5.0),(.3,1,0),.065,.1),shaft((1.42,4.58,-5.0),(.3,1,0),.035,.22)]); join('clutch_bleeder_cap',[lathe((1.47,4.76,-5.0),(.3,1,0),[(0,.06),(.16,.05),(.17,.001)],rubber,14)])
    join('clutch_pipe',[tube([(1.35,4.4,-5.25),(1.75,4.7,-5.2),(2.3,5.4,-4.7),(3.2,6.2,-4.25),(4.1,6.8,-3.9),(4.4,7.05,-3.1)],.05,steel,8)])
    join('reverse_switch',[hexa((-.75,4.5,-9.0),(-1,.2,0),.12,.12),shaft((-.87,4.52,-9.0),(-1,.2,0),.08,.22,black)])
    join('diff_fill_plug',bolt((.3,3.42,-23.56),(0,0,-1),.15,.13,.2)); join('diff_drain_plug',bolt((-.12,2.78,-23.5),(0,-.25,-1),.15,.13,.2)); join('diff_washers',[ring((.3,3.42,-23.57),(0,0,1),.17,.03,zinc,24,6,.5),ring((-.12,2.775,-23.51),(0,.25,1),.17,.03,zinc,24,6,.5)])
    join('fuel_pump',[lathe((-2.0,3.3,-19.5),up,[(0,.3),(1.2,.3),(1.25,.42),(1.7,.42),(1.7,.001)],white,24),tube([(-2.0,5.0,-19.5),(-2,5.12,-19.5),(-1.7,5.18,-19.4)],.05,black,8,2)])
    # ---- brakes: pads, their shims, what holds the caliper, bleeder and hose. The caliper itself is in build.py
    for s,e in both:
        for w,z0,sg,th,xo in (('front',0,-1,.22,8.42),('rear',-23.3,1,.1,8.45)):
            u=xo-.82; A=math.pi/2*sg+.15*sg; arc=lambda x0,x1,r0,r1,h,mat,n=9:loft([[(s*x,3+r*math.cos(A+t),z0+r*math.sin(A+t)) for x,r in ((x0,r0),(x0,r1),(x1,r1),(x1,r0))] for t in np.linspace(-h,h,n)],mat)
            for q,x0,k in (('outer',u+.015,1),('inner',u-th-.015,-1)):
                join(f'{w}_pad_{q}{e}',[arc(x0,x0+k*.1,.86,1.38,.3,pad),arc(x0+k*.1,x0+k*.155,.82,1.42,.34,cast)]); join(f'{w}_shim_{q}{e}',[arc(x0+k*.157,x0+k*.17,.84,1.4,.32,zinc)])
            cc=lambda t,r,x:(s*x,3+r*math.cos(A+t),z0+r*math.sin(A+t))
            join(f'{w}_caliper_bracket{e}',[k for t in (-.47,.47) for k in (loft([[cc(t+a,r,x) for a,r in ((-.07,.95),(-.07,1.42),(.07,1.42),(.07,.95))] for x in (u-th-.42,u+.2)],cast),)]+[loft([[cc(t,r,x) for r,x in ((.62,u-th-.5),(.62,u-th-.34),(1.2,u-th-.34),(1.2,u-th-.5))] for t in np.linspace(-.52,.52,9)],cast)])
            lo=1 if math.cos(A+.5)<math.cos(A-.5) else -1                          # which end is the lower one
            join(f'{w}_caliper_bolt{e}',bolt(cc(.52*lo,1.12,u-th-.62),(-s,0,0),.1,.1,.3)); join(f'{w}_caliper_pin{e}',bolt(cc(-.52*lo,1.12,u-th-.62),(-s,0,0),.1,.1,.3))
            b=np.array(cc(-.2*lo,1.35,u-th-.62)); join(f'{w}_bleeder{e}',[hexa(tuple(b),(-.4*s,1,0),.07,.1),shaft(tuple(b),(-.4*s,1,0),.035,.2),lathe(tuple(b+np.array((.02*s,-.1,0))),(-.4*s,1,0),[(-.05,.13),(.1,.1),(.1,.001)],cast,14)]); join(f'{w}_bleeder_cap{e}',[lathe(tuple(b+np.array((-.06*s,.16,0))),(-.4*s,1,0),[(0,.06),(.17,.05),(.18,.001)],rubber,14)])
            h0=np.array(cc(.05,1.1,u-th-.65)); join(f'{w}_brake_hose{e}',[tube([tuple(h0),tuple(h0+np.array((-s*.4,.05,.0))),(s*5.9,3.6,z0+sg*1.6),(s*5.1,4.3,z0+sg*1.75),(s*4.6,4.55,z0+sg*1.7)],.055,rubber,10),lathe(tuple(h0),(-s,0,0),[(-.02,.1),(.1,.1),(.1,.001)],zinc,14)])
            join(f'{w}_wheel_studs{e}',[shaft((s*(xo-.56),3+.55*math.cos(a),z0+.55*math.sin(a)),(s,0,0),.055,.4) for a in T(5)])
            join(f'{w}_abs_sensor{e}',[lathe((s*5.75,3.3,z0+.45),(s,0,0),[(0,.07),(.3,.07),(.3,.001)],black,12),tube([(s*5.75,3.3,z0+.45),(s*5.4,3.5,z0+.6),(s*4.9,4.4,z0+.9)],.03,black,8)])
        join('parking_brake_cable'+e,[tube(X(s,[(.25,2.95,-15.8),(.7,2.75,-17.2),(1.4,2.45,-18.6),(3.1,2.2,-20.2),(5.2,2.5,-21.6),(6.3,2.75,-22.3),(6.65,2.75,-22.2)]),.055,black,10)])
        # ---- bulbs, behind the lenses
        bl=lambda c,mat,r=.1,dd=(0,0,1):[lathe(c,dd,[(-.35,.2),(-.2,.24),(-.12,.24),(-.1,.13),(0,.13),(0,.001)],grey,20),lathe(c,dd,[(0,r*.8),(.1,r),(.28,r),(.38,r*.5),(.4,.001)],mat,16)]
        for n,c,mat,r,dd in (('low_beam_bulb',(5.62,6.62,3.42),glass,.09,(0,0,1)),('high_beam_bulb',(4.24,6.6,4.45),glass,.09,(0,0,1)),('parking_bulb',(5.0,6.3,4.0),glass,.06,(0,0,1)),('front_turn_bulb',(6.4,6.7,2.72),amber,.1,(.2,0,1)),('side_turn_bulb',(7.95,5.9,-5.35),amber,.06,(1,0,0)),('tail_bulb',(4.6,7.3,-29.75),glass,.1,(0,0,-1)),('rear_turn_bulb',(6.35,7.2,-28.75),amber,.1,(0,0,-1)),('reverse_bulb',(5.68,7.2,-29.1),glass,.08,(0,0,-1))): join(n+e,bl((s*c[0],c[1],c[2]),mat,r,(s*dd[0],dd[1],dd[2])))
        join('low_beam_cover'+e,[lathe((s*5.62,6.62,3.0),(0,0,1),[(-.1,.4),(-.05,.44),(.05,.44),(.05,.001)],black,28)]); join('plate_light'+e,[box(sorted((s*.75-.28,s*.75+.28)),(7.12,7.22),(-31.22,-30.98),glass,.03,.02)])
        # ---- in the doors: a cable lift for the glass, the latch and its motor
        x=7.15; join('window_regulator'+e,[tube(X(s,[(x,4.0,-11.2),(x,5.6,-11.25),(x,7.4,-11.3)]),.07,zinc,8,1),tube(X(s,[(x,4.0,-14.6),(x,5.6,-14.6),(x,7.4,-14.6)]),.07,zinc,8,1)]+[tube(X(s,[(x+.05,a,-11.2),(x+.05,b,-14.6)]),.02,steel,6,1) for a,b in ((4.1,7.3),(7.3,4.1))]+[lathe((s*(x+.05),y,z),(s,0,0),[(0,.14),(.06,.14),(.06,.001)],black,18) for y in (4.0,7.4) for z in (-11.2,-14.6)]+[box(sorted((s*x-.05,s*x+.09)),(5.9,6.1),(z-.35,z+.35),black,.05,.02) for z in (-11.25,-14.6)])
        join('window_motor'+e,[lathe((s*(x+.17),5.2,-12.7),(0,.3,-1),[(0,.18),(.05,.22),(.95,.22),(1,.15),(1,.001)],zinc,20),lathe((s*(x+.0),5.15,-12.45),(s,0,0),[(0,.42),(.25,.42),(.27,.001)],black,28)]); join('door_latch'+e,[box(sorted((s*7.0,s*7.4)),(5.6,6.5),(-17.6,-17.0),black,.05,.04),box(sorted((s*7.05,s*7.35)),(6.5,6.9),(-17.5,-17.1),cast,.03,.02)])
    # ---- brake and fuel lines under the floor
    join('brake_lines',[tube([(3.0-.16*i,2.9,-3.9),(3.0-.16*i,2.2,-5.6),(2.9-.16*i,1.98,-7),(2.9-.16*i,1.98,-17.4),(2.7-.16*i,2.4,-18.2),(1.7-.16*i,4.05,-18.55),(1.5-.16*i,5.12,-19.6),(1.5-.16*i,5.12,-21.2),((4.4 if i==0 else -4.4),4.6,-21.6)],.035,steel,8,6) for i in (0,1)])
    join('fuel_pipe',[tube([(2.0,6.6,-4.2),(2.6,4.6,-4.6),(2.45,2.2,-5.8),(2.4,1.98,-7),(2.4,1.98,-17.4),(2.2,2.5,-18.3),(1.2,4.2,-18.55),(-1.6,5.1,-19.2)],.045,zinc,8)]); join('vapor_pipe',[tube([(2.2,6.6,-4.2),(2.75,4.6,-4.7),(2.27,2.2,-5.8),(2.22,1.98,-7),(2.22,1.98,-17.4),(2.05,2.5,-18.3),(1.0,4.3,-18.55),(.6,5.12,-19.4)],.045,black,8)])
    join('parking_brake_front_cable',[tube([(-.85,4.85,-13.6),(-.6,3.9,-14.2),(-.1,3.2,-15.0),(0,3.0,-15.7)],.05,steel,8),box((-.3,.3),(2.9,3.05),(-15.9,-15.75),zinc,.03,.02)]); join('parking_brake_nut',[hexa((-.86,4.85,-12.95),(0,.35,1),.09,.14),shaft((-.86,4.85,-12.95),(0,.35,1),.045,.45)])
    # ---- cabin
    join('cabin_fuse_box',[box((6.1,6.45),(3.7,4.7),(-7.2,-6.4),black,.05,.04)]+[box((6.03,6.12),(3.8+.16*i,3.9+.16*i),(-7.1+.16*j,-7.02+.16*j),M('fuse_'+n,c,0,.4),.01,.01) for i in range(5) for j,(n,c) in enumerate((('blue',(.05,.15,.6)),('yellow',(.85,.7,.05)),('red',(.65,.05,.04)),('brown',(.4,.22,.08))))])
    join('ignition_switch',[lathe((3.0,7.35,-9.6),(-.9,0,-.4),[(-.3,.2),(0,.24),(.35,.24),(.4,.2),(.4,.001)],black,24),box((2.95,3.25),(7.2,7.5),(-9.35,-9.05),grey,.03,.02)]); join('flasher_module',[box((4.9,5.4),(6.1,6.5),(-7.9,-7.6),black,.04,.03)]); join('brake_switch',[lathe((3.45,5.6,-6.2),(0,0,1),[(-.12,.05),(0,.05),(0,.1),(.35,.1),(.35,.001)],white,14)]); join('clutch_switch',[lathe((4.5,5.6,-6.2),(0,0,1),[(-.12,.05),(0,.05),(0,.1),(.35,.1),(.35,.001)],white,14)])
    join('cabin_filter_none',[]) if False else None
    # ---- jack, stands, chocks and the bleeding kit. They show only while a step uses them
    NOW[0]='tools'; jr=M('jack_red',(.5,.03,.03),.2,.4); blk=M('jack_black',(.03,.03,.032),.2,.6); poses={}
    for n,zs,sg,ys in (('front',.3,1,1.85),('rear',-22.3,-1,2.38)):
        L,py=3.3,.75; a0=math.asin((ys-.25-py)/L); zp=zs+sg*L*math.cos(a0); D=lambda q:[(x,y,z) for x,y,z in q]
        join(f'jack_{n}',[k for s in (1,-1) for k in (loft([[(s*.62,y,z) for y in (.22,.95)]+[(s*.7,y,z) for y in (.95,.22)] for z in (zp-sg*3.6,zp+sg*1.0)],jr),lathe((s*.8,.26,zp-sg*3.4),(s,0,0),[(-.1,.26),(.1,.26),(.1,.001)],steel,24),lathe((s*.85,.2,zp+sg*.8),(s,0,0),[(-.1,.2),(.1,.2),(.1,.001)],steel,20))]+[box((-.62,.62),(.3,.85),sorted((zp-sg*.2,zp+sg*.95)),jr,.06,.05)])
        join(f'jack_{n}_arm',[tube([(q,py,zp),(q*.8,(py+ys-.25)/2,(zp+zs)/2),(q*.6,ys-.25,zs)],.14,jr,10,1) for q in (.4,-.4)]); join(f'jack_{n}_saddle',[lathe((0,ys-.4,zs),up,[(0,.2),(.2,.2),(.24,.5),(.38,.55),(.4,.5),(.4,.001)],blk,28)])
        join(f'jack_{n}_handle',[tube([(0,.8,zp+sg*.8),(0,2.6,zp+sg*3.8),(0,5.2,zp+sg*8)],.09,steel,12,1)])
        R=1.3; a1=math.asin((ys-.25-py+R)/L); poses[n]=dict(pivot=[0,py,round(zp,3)],up=dict(move=[0,-R,round(sg*(L*math.cos(a1)-L*math.cos(a0)),3)],deg=round(sg*math.degrees(a1-a0),2)),low=dict(deg=round(-sg*math.degrees(a0-math.asin((ys-.25-py-.5)/L)),2),drop=.5))
        z=-5.7 if n=='front' else -17.9
        for s,e in both: join(f'stand_{n}'+e,[tube([(s*6.85+a*.75,-1.3,z+b*.75),(s*6.85+a*.4,-.4,z+b*.4),(s*6.85+a*.17,.55,z+b*.17)],.07,jr,8,1) for a in (1,-1) for b in (1,-1)]+[box(sorted((s*6.85-.85,s*6.85+.85)),(-1.35,-1.28),(z+b*.75-.1,z+b*.75+.1),jr,.03,.02) for b in (1,-1)]+[box(sorted((s*6.85-.2,s*6.85+.2)),(.4,.62),(z-.2,z+.2),jr,.03,.03),tube([(s*6.85,-.4,z),(s*6.85,.6,z),(s*6.85,1.62,z)],.12,steel,14,1),box(sorted((s*6.85-.3,s*6.85+.3)),(1.62,1.86),(z-.35,z+.35),rubber,.04,.04)])
    for n,zc in (('front',0),('rear',-23.3)):
        for s,e in both: join(f'chocks_{n}'+e,[loft([[(s*x,y,zc+k*z) for y,z in ((0,1.75),(1.15,2.62),(1.15,2.8),(0,3.6))] for x in (6.7,8.2)],M('chock',(.75,.5,.03),0,.6)) for k in (1,-1)])
    for w,z0,sg in (('front',0,-1),('rear',-23.3,1)):
        for s,e in both:
            th,xo=(.22,8.42) if w=='front' else (.1,8.45); u=xo-.82; A=math.pi/2*sg+.15*sg; lo=1 if math.cos(A+.5)<math.cos(A-.5) else -1; b=np.array((s*(u-th-.62),3+1.35*math.cos(A-.2*lo),z0+1.35*math.sin(A-.2*lo))); t=b+np.array((-.07*s,.2,0))
            q=(s*8.6,-.0,z0+sg*2.6); join(f'bleed_hose_{w}'+e,[tube([tuple(t),tuple(t+np.array((-.1*s,.35,sg*.1))),tuple(t+np.array((.2*s,.5,sg*.8))),(s*7.9,2.2,z0+sg*2.4),(s*8.5,1.3,z0+sg*2.6),(q[0],.35,q[2])],.045,clear('hose_clear',(.75,.85,.9),.5),10)])
            join(f'bleed_bottle_{w}'+e,[lathe(q,up,[(0,.33),(.02,.36),(.8,.36),(.95,.2),(1.15,.2),(1.15,.17)],clear('bottle',(.8,.9,.95),.3),28),lathe((q[0],.03,q[2]),up,[(0,.32),(.35,.32),(.35,.001)],clear('old_fluid',(.55,.35,.08),.8),24)])
    print('how the jacks move, for E in data/procedures.js',json.dumps(poses))
