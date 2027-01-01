"""What the clutch, wheel bearing, drive shaft and caliper jobs need, the drains of the soft top, and the control units that the wiring diagrams name. Which parts there are and their number: the workshop manual of the 2007 MX-5 2.0 (North America). Shapes and places are estimates, set to the parts around them."""
from lib import *
def make():
    NOW[0]='drive'; up=(0,1,0); back=(0,0,-1); kx,ky=-.15,4.2
    alu=M('drive_alu',(.44,.44,.45),.7,.42); iron=M('drive_iron',(.13,.13,.135),.7,.45); zinc=M('zinc',(.6,.58,.5),.85,.35); lining=M('clutch_lining',(.09,.06,.04),0,.85); spring=M('clutch_spring',(.12,.2,.35),.6,.35); red=M('seal_brown',(.16,.05,.02),0,.6); pist=M('piston_steel',(.62,.62,.6),.9,.22)
    hexa=lambda c,d,r,h,mat=zinc:lathe(c,d,[(0,r),(h*.85,r),(h,r*.85),(h,.001)],mat,6,a=20); shaft=lambda c,d,r,h,mat=zinc:lathe(c,d,[(0,r),(h,r),(h,.001)],mat,12)
    def bolt(c,d,r=.1,h=.1,L=.35): c,k=np.array(c,float),axis(d)[0]; return [lathe(tuple(c),d,[(-.02,r*1.5),(.02,r*1.5),(.02,.001)],zinc,16),hexa(tuple(c+k*.02),d,r,h),shaft(tuple(c),tuple(-k),r*.6,L)]
    pol=lambda r,t,z:(kx+r*math.cos(t),ky+r*math.sin(t),z)
    # ---- clutch, from the flywheel backwards
    join('clutch_disc',[lathe((kx,ky,-4.64),back,[(0,.7),(0,1.07),(.08,1.07),(.08,.7)],lining,64),lathe((kx,ky,-4.66),back,[(0,.18),(0,.72),(.04,.72),(.04,.3),(.12,.26),(.12,.12)],iron,48)]+[tube([pol(.45,t-.32,-4.7),pol(.47,t,-4.7),pol(.45,t+.32,-4.7)],.075,spring,10,3) for t in T(4)+.4])
    fingers=[loft([[pol(r,t+a*w,z-h) for a,h in ((-1,0),(1,0),(1,.02),(-1,.02))] for r,w,z in ((.86,.13,-4.98),(.6,.12,-5.02),(.33,.17,-5.08))],iron,a=50) for t in T(18)]
    join('clutch_cover',[lathe((kx,ky,-4.65),back,[(0,1.08),(0,1.26),(.03,1.26),(.05,1.16),(.27,1.06),(.33,.98),(.35,.84),(.32,.84),(.24,1.02),(.05,1.1)],alu,72,False)]+[panel(pol(1.15,t,-4.72),(-math.sin(t),math.cos(t),0),(math.cos(t),math.sin(t),0),.34,.16,-.05,iron,.05,.01) for t in T(3)+.5]+fingers)
    join('clutch_cover_bolts',[k for t in T(6)+.02 for k in bolt(pol(1.2,t,-4.69),back,.055,.06,.18)])
    join('pilot_bearing',[lathe((kx,ky,-4.46),back,[(0,.06),(0,.13),(.12,.13),(.12,.06)],pist,24,False)])
    join('release_bearing',[lathe((kx,ky,-5.12),back,[(0,.2),(0,.34),(.05,.38),(.16,.38),(.18,.27),(.42,.27),(.42,.2)],pist,36,False)])
    fork=[(1.3,4.36,-5.32),(.75,4.33,-5.42),(.28,4.28,-5.4),(-.15,4.2,-5.36),(-.55,4.12,-5.44)]
    join('release_fork',[tube(fork,.085,iron,10),lathe((-.55,4.12,-5.5),(0,0,1),[(-.1,.05),(0,.09),(.12,.1),(.13,.01)],iron,16)]+[panel((kx,ky+s*.3,-5.36),(1,0,0),(0,1,0),.5,.12,.08,iron,.04,.01) for s in (1,-1)])
    join('gearbox_bolts',[k for t in T(9)+.2 for k in bolt((-.1+1.72*math.cos(t),4.15+1.72*math.sin(t),-4.63),back,.08,.1,.3)])
    join('shaft_nuts',[k for t in T(4)+.785 for k in bolt((.36*math.cos(t),3.34+.36*math.sin(t),-21.03),(0,0,1),.07,.08,.16)])
    join('frame_nuts',[k for x,z in ((.05,-11.1),(.05,-11.65),(.35,-21.55),(.35,-22.1)) for k in bolt((x,2.54,z),(0,-1,0),.11,.12,.2)])
    join('exhaust_flange_nuts',[k for c in ((-2.36,2.72,-3.52),(-2.02,2.36,-3.52),(-.62,2.6,-26.3),(-1.02,2.3,-26.3)) for k in bolt(c,(0,0,-1 if c[2]>-9 else 1),.07,.08,.16)])
    for s,e in ((1,''),(-1,'_r')):
        # ---- wheel hubs. The upright is in under.py
        join('front_hub'+e,[lathe((s*6.15,3.05,0),(s,0,0),[(0,.35),(.1,.55),(.45,.6),(.46,.44),(1.4,.4),(1.42,.64),(1.6,.64),(1.6,.3),(1.66,.28),(1.66,.01)],pist,48)])
        join('front_hub_bolts'+e,[k for t in T(4)+.785 for k in bolt((s*6.2,3.05+.47*math.cos(t),.47*math.sin(t)),(-s,0,0),.075,.09,.3)])
        join('front_lower_joint_nut'+e,bolt((s*6.25,2.52,0),up,.12,.12,.16))
        z=-23.3
        join('rear_hub'+e,[lathe((s*6.55,3.05,z),(s,0,0),[(0,.2),(0,.4),(1.0,.4),(1.02,.64),(1.2,.64),(1.2,.3),(1.28,.28),(1.28,.17)],pist,48,False)])
        join('rear_hub_nut'+e,[lathe((s*7.8,3.05,z),(s,0,0),[(0,.24),(.04,.24)],zinc,24),hexa((s*7.83,3.05,z),(s,0,0),.2,.16,pist),lathe((s*7.95,3.05,z),(s,0,0),[(0,.12),(.12,.12),(.13,.01)],iron,20)])
        join('rear_bearing'+e,[lathe((s*6.1,3.05,z),(s,0,0),[(0,.3),(0,.52),(.38,.52),(.38,.3)],pist,40,False),ring((s*6.49,3.05,z),(1,0,0),.41,.05,red,40,6,.4)]); join('rear_bearing_ring'+e,[ring((s*6.56,3.05,z),(1,0,0),.52,.025,iron,40,6)])
        join('rear_joint_nuts'+e,[k for x,y,zz,d in ((5.95,4.22,-22.95,-1),(5.95,4.3,-23.6,-1),(6.2,2.5,-23.5,1),(6.15,2.85,-24.6,1)) for k in bolt((s*x,y,zz),(0,d,0),.1,.11,.16)])
        join('rear_trailing_bolt'+e,bolt((s*6.45,2.3,-22.62),(s,0,0),.11,.12,.5))
        # ---- inside the calipers, and what closes the hoses
        for w,z0,sg,th,xo,rp in (('front',0,-1,.22,8.42,.28),('rear',-23.3,1,.1,8.45,.2)):
            u=xo-.82; A=math.pi/2*sg+.15*sg; cc=lambda t,r,x:(s*x,3+r*math.cos(A+t),z0+r*math.sin(A+t)); c=cc(0,1.15,u-th-.16)
            join(f'{w}_piston{e}',[lathe(c,(-s,0,0),[(0,rp*.55),(0,rp*.8),(.02,rp*.9),(.05,rp),(.4,rp),(.4,.01)],pist,36)]+([panel(cc(0,1.15,u-th-.155),(0,math.cos(a),math.sin(a)),(0,-math.sin(a),math.cos(a)),rp*1.5,.04,.01,iron,.01,.004) for a in (.785,2.356)] if w=='rear' else []))
            join(f'{w}_piston_seals{e}',[ring(cc(0,1.15,u-th-.38),(1,0,0),rp+.015,.022,red,36,6),ring(cc(0,1.15,u-th-.2),(1,0,0),rp+.05,.035,rubber,36,6)])
            join(f'{w}_slide_pins{e}',[k for q in (-.52,.52) for k in (shaft(cc(q,1.12,u-th-.5),(s,0,0),.055,.42,pist),lathe(cc(q,1.12,u-th-.42),(s,0,0),[(-.06,.09),(0,.08),(.03,.1),(.06,.08),(.09,.1),(.12,.07)],rubber,16))])
            h0=np.array(cc(.05,1.1,u-th-.65)); join(f'{w}_hose_bolt{e}',bolt(tuple(h0+np.array((-s*.1,0,0))),(-s,0,0),.075,.09,.3)); join(f'{w}_hose_washers{e}',[ring(tuple(h0+np.array((q*s,0,0))),(1,0,0),.075,.022,M('copper',(.55,.2,.08),.9,.35),24,6,.6) for q in (.03,-.1)])
            p0=(s*4.6,4.55,z0+sg*1.7); join(f'{w}_pipe_nut{e}',[hexa(p0,(-s,.2,0),.075,.16,zinc)])
        # ---- the drain of the soft top, one on each side behind the door
        dr=M('drain_rubber',(.02,.02,.021),0,.7); net=M('drain_mesh',(.05,.05,.052),0,.8)
        join('soft_top_drain'+e,[loft([[(s*(5.75+a*k),y,-19.75+b*k*1.5) for a,b in ((-.42,-.4),(.42,-.4),(.42,.4),(-.42,.4))] for y,k in ((7.35,1),(7.1,.95),(6.75,.45),(6.4,.4))],dr,a=50),tube([(s*5.75,6.5,-19.75),(s*5.95,5.6,-19.55),(s*6.25,4.3,-19.0)],.19,net,14,6,.12),tube([(s*6.25,4.3,-19.0),(s*6.45,3.2,-18.7),(s*6.5,2.25,-18.6)],.2,dr,14)])
        join('sill_fasteners'+e,[lathe((s*7.75,2.45,zz),(0,0,d),[(-.06,.03),(0,.03),(0,.12),(.03,.12),(.05,.09),(.05,.01)],dr,20) for zz,d in ((-3.95,1),(-19.9,-1))])
        # ---- the aerials for the card key, in the doors
        join('door_key_antenna'+e,[box(sorted((s*7.42,s*7.5)),(6.1,6.25),(-16.6,-15.5),dr,.02,.01)])
    # ---- control units and plugs
    unit=lambda x,y,z,w,h,d,plugs:[box((x-w/2,x+w/2),(y-h/2,y+h/2),(z-d/2,z+d/2),M('unit_case',(.05,.05,.053),0,.55),.04,.03)]+[box((x-w*.4+i*w*.8/plugs,x-w*.4+(i+.85)*w*.8/plugs),(y-h*.3,y+h*.3),(z-d/2-.08,z-d/2),M('unit_plug',(.55,.55,.5),0,.6),.02,.01) for i in range(plugs)]
    join('keyless_module',unit(5.75,6.0,-7.75,1.0,1.1,.3,3)); join('combined_sensor',unit(0,4.86,-16.7,.62,.3,.55,1))
    join('diagnostic_socket',[loft([[(5.45+a,5.05+b*k,z) for a,b in ((-.24,.09),(.24,.09),(.2,-.09),(-.2,-.09))] for z,k in ((-8.35,1),(-8.65,1))],M('socket_face',(.03,.03,.031),0,.6),a=50)]+[box((5.45-.17+i*.045,5.45-.155+i*.045),(5.05+q-.008,5.05+q+.008),(-8.67,-8.64),zinc,.002,.001) for i in range(8) for q in (.035,-.035)])
    join('trunk_relay',[box((.5,.8),(5.0,5.3),(-30.1,-29.8),dr,.03,.02),box((.55,.75),(4.92,5.0),(-30.05,-29.85),M('unit_plug',(.55,.55,.5),0,.6),.02,.01)])
