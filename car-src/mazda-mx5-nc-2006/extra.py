"""What the jobs of the heater, the A/C, the fuel system, the steering and the doors need. Which parts there are, and their number where it gives one: the workshop manual of the 2007 MX-5 2.0 (North America). Shapes and exact places are estimates, set to the parts around them."""
from lib import *
def make():
    NOW[0]='extra'; up=(0,1,0)
    case=M('heater_case',(.035,.036,.038),0,.62); zinc=M('zinc',(.6,.58,.5),.85,.35); iron=M('drive_iron',(.13,.13,.135),.7,.45); white=M('unit_plug',(.55,.55,.5),0,.6); alu=M('drive_alu',(.44,.44,.45),.7,.42); red=M('seal_brown',(.16,.05,.02),0,.6); copper=M('copper',(.55,.2,.08),.9,.35); foam=M('duct_foam',(.02,.02,.021),0,.95)
    hexa=lambda c,d,r,h,mat=zinc:lathe(c,d,[(0,r),(h*.85,r),(h,r*.85),(h,.001)],mat,6,a=20); shaft=lambda c,d,r,h,mat=zinc:lathe(c,d,[(0,r),(h,r),(h,.001)],mat,12)
    def bolt(c,d,r=.1,h=.1,L=.35): c,k=np.array(c,float),axis(d)[0]; return [lathe(tuple(c),d,[(-.02,r*1.5),(.02,r*1.5),(.02,.001)],zinc,16),hexa(tuple(c+k*.02),d,r,h),shaft(tuple(c),tuple(-k),r*.6,L)]
    def screw(c,d,r=.07,L=.2): c,k=np.array(c,float),axis(d)[0]; return [lathe(tuple(c),d,[(0,r),(.03,r*.9),(.05,r*.5),(.05,.001)],zinc,14),shaft(tuple(c),tuple(-k),r*.45,L)]
    # ---- heater and A/C, behind the dashboard. Left to right: air distribution, A/C unit, blower
    bx,bz=-4.3,-7.1
    join('air_box',[box((-1.0,1.2),(5.65,7.9),(-8.5,-6.4),case,.25,.1),box((-.75,.95),(7.85,8.05),(-8.1,-6.9),foam,.1,.04),box((-.8,1.0),(6.7,7.5),(-8.62,-8.45),foam,.1,.04)]+[lathe((x,6.05,-8.5),(0,0,-1),[(0,.36),(.14,.36),(.14,.28),(.02,.28),(.02,.01)],foam,28) for x in (-.45,.65)]+[tube([(1.1,5.95,-7.6),(1.7,5.75,-7.7),(2.2,5.4,-7.9)],.3,case,20)])
    ribs=[box((-3.26+i*.44,-3.2+i*.44),(5.55,7.7),(-8.48,-8.38),case,.02,.01) for i in range(5)]
    join('ac_case',[box((-3.3,-1.02),(5.45,7.8),(-8.4,-6.1),case,.25,.1),box((-3.36,-.98),(6.6,6.72),(-8.47,-6.04),case,.1,.03)]+ribs+[lathe((bx,5.62,bz),up,[(0,.92),(.1,.95),(.1,.88),(1.35,.88),(1.45,.7),(1.45,.01)],case,48),box((bx-.75,bx+.75),(7.0,8.1),(-7.75,-6.35),case,.15,.06),box((-3.6,-3.2),(5.75,6.95),(-7.75,-6.6),case,.1,.05)]+[box((bx-.6+i*.24,bx-.55+i*.24),(7.1,8.0),(-7.8,-7.72),foam,.02,.01) for i in range(6)])
    join('blower_motor',[lathe((bx,5.6,bz),(0,-1,0),[(0,.3),(0,.8),(.05,.82),(.09,.78),(.1,.42),(.42,.4),(.48,.34),(.48,.01)],case,44)]+[box((bx+.3,bx+.62),(5.36,5.5),(bz-.12,bz+.12),white,.02,.01)]+[ring((bx,5.68,bz),up,.63,.03,black,44,6),ring((bx,6.75,bz),up,.63,.03,black,44,6)]+[panel((bx+.63*math.cos(t),6.2,bz+.63*math.sin(t)),(-math.sin(t+.6),0,math.cos(t+.6)),up,.11,1.1,.015,black,.005,.003) for t in T(32)])
    join('blower_screws',[k for t in (.5,2.6,4.7) for k in screw((bx+.74*math.cos(t),5.5,bz+.74*math.sin(t)),(0,-1,0),.07,.25)])
    join('blower_control',[box((-2.95,-2.15),(5.62,6.12),(-8.52,-8.46),case,.05,.02),box((-2.75,-2.35),(5.72,6.02),(-8.7,-8.52),case,.04,.02),box((-2.67,-2.43),(5.79,5.95),(-8.72,-8.69),white,.02,.01)]+[box((-2.8,-2.3),(5.7+i*.07,5.72+i*.07),(-8.44,-8.05),alu,.01,.005) for i in range(5)])
    join('blower_control_screws',[k for x in (-2.86,-2.24) for k in screw((x,5.87,-8.53),(0,0,-1),.055,.18)])
    join('heater_core',[box((-2.9,-1.4),(5.8,7.3),(-6.75,-6.5),alu,.03,.02)]+[box((-2.95,-1.35),(5.7+k*1.6,5.82+k*1.6),(-6.8,-6.45),alu,.04,.02) for k in (0,1)]+[tube([(-2.7,7.2-i*.35,-6.55),(-2.7,7.2-i*.35,-6.1),(-2.7,7.2-i*.35,-5.6)],.09,alu,12) for i in (0,1)])
    join('evaporator',[box((-3.0,-1.3),(5.75,7.4),(-7.75,-7.35),alu,.03,.02)]+[box((-3.02,-1.28),(5.8+i*.13,5.815+i*.13),(-7.77,-7.33),steel,.01,.004) for i in range(12)]+[tube([(-1.6,7.0,-7.4),(-1.55,7.0,-6.6),(-1.6,6.7,-5.7)],.07,alu,12)])
    join('air_flap_motor',[box((1.22,1.42),(6.35,7.15),(-7.8,-6.95),case,.05,.03),lathe((1.42,6.75,-7.35),(1,0,0),[(0,.2),(.05,.19),(.05,.01)],case,24),box((1.24,1.4),(6.2,6.36),(-7.55,-7.25),white,.02,.01)])
    join('air_flap_screws',[k for y,z in ((7.05,-7.7),(7.05,-7.05),(6.45,-7.7)) for k in screw((1.43,y,z),(1,0,0),.05,.2)])
    # ---- A/C in the engine bay
    join('compressor_bolts',[k for y,z in ((5.15,-.05),(5.15,-.62),(4.1,-.05),(4.1,-.62)) for k in bolt((2.58,y,z),(1,0,0),.1,.1,.9)])
    join('ac_hose_bolts',[k for x in (1.72,2.2) for k in bolt((x,5.36,-.4),up,.07,.08,.2)]); join('ac_hoses',[tube([(1.72,5.25,-.55),(1.72,5.6,-.75),(2.2,6.0,-1.6),(3.2,6.6,-2.6),(3.55,7.3,-3.2)],.13,rubber,14),tube([(2.2,5.25,-.55),(2.25,5.5,-.7),(3.0,5.1,.3),(3.1,4.4,2.2),(2.9,4.2,4.6)],.1,rubber,14)]+[box((x-.17,x+.17),(5.28,5.36),(-.65,-.25),alu,.05,.02) for x in (1.72,2.2)])
    join('ac_seals',[ring((x,5.29,-.6),up,.08,.02,M('ac_seal',(.02,.25,.08),0,.6),24,6) for x in (1.72,2.2)])
    join('ac_pressure_switch',[hexa((-3.55,6.36,3.15),up,.1,.1,alu),lathe((-3.55,6.46,3.15),up,[(0,.08),(.24,.08),(.24,.001)],case,18),box((-3.63,-3.47),(6.68,6.84),(3.05,3.25),white,.02,.01)])
    # ---- fuel: under the panel behind the seats, and on the engine
    fx,fz=-2.0,-19.5
    join('fuel_hatch',[loft([[(fx+a*k,y,fz+b*k) for a,b in rounded([(-.95,-.8),(.95,-.8),(1.05,.6),(.6,.85),(-.95,.85)],.25,5)] for y,k in ((5.4,1),(5.43,1),(5.47,.93))],steel,a=40),lathe((fx,5.47,fz),up,[(0,.45),(.05,.42),(.05,.01)],steel,32),box((fx-.6,fx-.1),(5.5,5.55),(fz-.08,fz+.08),steel,.05,.02)]); join('fuel_hatch_screws',[k for a,b in ((-.8,-.66),(.82,-.66),(.72,.6)) for k in screw((fx+a,5.47,fz+b),up,.08,.2)])
    join('fuel_pump_ring',[lathe((fx,5.0,fz),up,[(0,.32),(0,.62),(.05,.62),(.07,.6),(.07,.34),(.05,.32)],steel,48,False)]); join('fuel_pump_screws',[k for t in T(8) for k in screw((fx+.53*math.cos(t),5.08,fz+.53*math.sin(t)),up,.05,.25)]); join('fuel_pump_seal',[ring((fx,4.9,fz),up,.5,.05,rubber,48,8,.7)])
    CZ=(-.62,-1.58,-2.54,-3.5); d=np.array((-.35,-1,0))/math.hypot(.35,1); on=lambda z,s:tuple(np.array((1.42,7.08,z))+d*s)
    join('rail_bolts',[k for z in (-1.1,-3.02) for k in bolt((1.3,7.16,z),up,.085,.09,.4)]+[box((1.16,1.42),(7.08,7.13),(z-.12,z+.12),alu,.03,.01) for z in (-1.1,-3.02)])
    join('injector_clips',[ring(on(z,.12),d,.1,.018,zinc,16,6,1.6) for z in CZ]); join('injector_seals',[ring(on(z,s),d,r,.02,red,18,6) for z in CZ for s,r in ((.04,.07),(.62,.045))])
    # ---- steering: the pump, the rack and the joint of its shaft
    join('steering_pump_bolts',[k for x,y in ((1.78,7.1),(2.92,7.05),(2.35,6.02)) for k in bolt((x,y,.42),(0,0,1),.1,.1,.5)]+[tube([(2.35,6.65,.2),(x,y,.3)],.13,alu,12,1) for x,y in ((1.78,7.1),(2.92,7.05),(2.35,6.02))])
    join('steering_pipe_bolt',bolt((2.35,7.42,.1),up,.11,.12,.35)+[ring((2.35,y,.1),up,.09,.025,copper,24,6,.6) for y in (7.2,7.37)]+[lathe((2.35,7.22,.1),up,[(0,.08),(0,.17),(.13,.17),(.13,.08)],zinc,24,False),tube([(2.35,7.285,.0),(2.35,7.3,-.6),(2.6,7.1,-1.1),(3.0,6.0,-1.2)],.05,zinc,10)])
    join('rack_bracket',[loft([[(x,2.85+.27*math.cos(t),1.15+.27*math.sin(t)) for t in np.linspace(-math.pi*.5,math.pi*.5,14)]+[(x,2.85+.21*math.cos(t),1.15+.21*math.sin(t)) for t in np.linspace(math.pi*.5,-math.pi*.5,14)] for x in (-2.35,-1.95)],iron,a=50),box((-2.35,-1.95),(3.08,3.42),(1.0,1.08),iron,.03,.02),box((-2.35,-1.95),(2.28,2.62),(1.0,1.08),iron,.03,.02)])
    join('rack_bolts',[k for x,y in ((-2.15,3.3),(-2.15,2.4),(1.35,3.08),(2.55,2.55)) for k in bolt((x,y,1.4 if x>0 else 1.09),(0,0,1),.11,.11,.7)])
    join('steering_joint_bolt',bolt((2.3,3.58,.78),(1,.1,0),.09,.09,.4))
    for s,e in ((1,''),(-1,'_r')):
        join('diff_seal'+e,[lathe((s*1.03,3.21,-22.75),(s,0,0),[(0,.2),(0,.4),(.05,.41),(.07,.38),(.05,.24),(.05,.2)],red,40,False)])
        # ---- doors
        join('door_glass_stop'+e,[box(sorted((s*7.02,s*7.12)),(7.55,7.8),(z-.14,z+.14),iron,.04,.02) for z in (-11.0,-15.9)]+[k for z in (-11.0,-15.9) for k in bolt((s*7.01,7.66,z),(-s,0,0),.06,.06,.15)])
        join('door_hinge'+e,[k for y in (4.2,6.75) for k in (box(sorted((s*7.15,s*7.3)),(y-.25,y+.25),(-7.55,-7.0),iron,.04,.02),box(sorted((s*7.15,s*7.3)),(y-.25,y+.25),(-6.9,-6.35),iron,.04,.02),lathe((s*7.35,y-.3,-6.95),up,[(0,.08),(.6,.08),(.6,.001)],iron,16))])
        join('door_hinge_bolts'+e,[k for y in (4.2,6.75) for z in (-7.38,-6.52) for k in bolt((s*7.12,y,z),(-s,0,0),.08,.08,.2)])
        join('door_stay'+e,[box(sorted((s*7.0,s*7.06)),(5.35,5.55),(-8.6,-6.6),iron,.02,.01),box(sorted((s*6.9,s*7.16)),(5.2,5.7),(-7.75,-7.45),iron,.04,.02)]+bolt((s*7.0,5.45,-6.68),(-s,0,0),.08,.08,.2)+[k for y in (5.28,5.62) for k in bolt((s*7.03,y,-7.42),(0,0,1),.05,.05,.12)])
        join('door_striker'+e,[box(sorted((s*6.85,s*7.45)),(5.75,6.35),(-19.2,-19.14),zinc,.08,.02),tube([(s*7.05,6.05,-19.14),(s*7.05,6.05,-18.8),(s*7.25,6.05,-18.8),(s*7.25,6.05,-19.14)],.045,zinc,12,line=True)]); join('door_striker_screws'+e,[k for y in (5.86,6.24) for k in screw((s*7.15,y,-19.14),(0,0,1),.09,.35)])
        # ---- the screw that tilts the headlight
        join('headlight_screw'+e,[lathe((s*5.62,5.98,3.98),(0,.35,-1),[(0,.05),(.12,.05),(.12,.15),(.2,.15),(.2,.06),(.42,.055),(.42,.001)],white,24)]+[panel((s*(5.62+.15*math.cos(t)),6.05+.15*math.sin(t),3.83),(-math.sin(t),math.cos(t),0),(0,0,1),.03,.08,.02,white,.005,.004) for t in T(12)])
