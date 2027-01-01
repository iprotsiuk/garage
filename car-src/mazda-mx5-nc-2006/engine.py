"""The inside of the engine: what turns, the chain that drives the camshafts, and what closes it all. Which parts there are, their order and their number: Mazda's engine manual for the L8, LF and L3 of 2002. Bore and stroke are the real ones. The rest is drawn to fit the block: right parts, sizes estimated."""
from lib import *
def make():
    NOW[0]='inside'; up=(0,1,0); fw=(0,0,1); CZ=(-.62,-1.58,-2.54,-3.5); cx=-.2; kx,ky=-.15,4.2                      # cylinders, their middle, the crankshaft
    alu=M('engine_alu',(.42,.42,.43),.7,.45); iron=M('engine_iron',(.2,.2,.205),.8,.45); shiny=M('engine_steel',(.5,.5,.5),.9,.28); chain=M('chain_steel',(.16,.15,.14),.85,.4); zinc=M('zinc',(.6,.58,.5),.85,.35); plast=M('guide_plastic',(.045,.04,.035),0,.6); seal=M('seal_brown',(.16,.05,.02),0,.6); steelg=M('gasket_steel',(.3,.3,.31),.8,.4)
    hexa=lambda c,d,r,h,mat=zinc:lathe(c,d,[(0,r),(h*.85,r),(h,r*.85),(h,.001)],mat,6,a=20)
    def bolt(c,d,r=.05,h=.07,L=.3,mat=zinc): c,k=np.array(c,float),axis(d)[0]; return [lathe(tuple(c),d,[(-.012,r*1.5),(.012,r*1.5),(.012,.001)],mat,14),hexa(tuple(c+k*.012),d,r,h,mat),lathe(tuple(c),tuple(-k),[(0,r*.6),(L,r*.6),(L,.001)],mat,8)]
    def gear(c,r,w,k,mat,hole=.05,holes=0):
        """A chain wheel: teeth all round, facing forward."""
        R=[]
        for z in (0,w): R.append([(c[0]+(r+(.03 if i%4<2 else -.02))*math.cos(t),c[1]+(r+(.03 if i%4<2 else -.02))*math.sin(t),c[2]+z) for i,t in enumerate(T(4*k))])
        o=[loft(R,mat,True,25),lathe((c[0],c[1],c[2]+w),fw,[(0,r*.55),(.03,r*.5),(.03,hole)],mat,28)]
        return o+[disc((c[0]+r*.7*math.cos(t),c[1]+r*.7*math.sin(t),c[2]+w-.004),fw,r*.13,.008,dark,14,.002) for t in T(holes)]
    def run(circles,z,w,mat,pitch=.075):
        """A chain round wheels: a closed line of links along the outside of all circles."""
        P=np.array([(x+r*math.cos(t),y+r*math.sin(t)) for x,y,r in circles for t in T(90)]); from scipy.spatial import ConvexHull
        h=P[ConvexHull(P).vertices]; h=np.r_[h,h[:1]]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(h,axis=0).T))]; n=int(round(s[-1]/pitch/2))*2; q=np.c_[np.interp(np.linspace(0,s[-1],n,endpoint=False),s,h[:,0]),np.interp(np.linspace(0,s[-1],n,endpoint=False),s,h[:,1])]; o=[]
        for i in range(n):
            a,b=q[i],q[(i+1)%n]; d=(b-a)/np.linalg.norm(b-a); c=(a+b)/2; m_=np.array([-d[1],d[0]]); L=np.linalg.norm(b-a)*.72; ww=w if i%2 else w*.62
            for zz in ((z-ww/2,z-ww/2+.02),(z+ww/2-.02,z+ww/2)): o.append(loft([[(c[0]+d[0]*u*L+m_[0]*v*.034,c[1]+d[1]*u*L+m_[1]*v*.034,k) for u,v in ((-1,-.5),(-.7,-1),(.7,-1),(1,-.5),(1,.5),(.7,1),(-.7,1),(-1,.5))] for k in zz],mat,True,30))
            o.append(lathe((a[0],a[1],z-w/2),fw,[(0,.018),(w,.018),(w,.001)],mat,6))
        return o
    # ---- crankshaft, rods and pistons: 1 and 4 at the top, 2 and 3 at the bottom
    st=.4155; cr=[lathe((kx,ky,-4.32),fw,[(0,.26),(4.55,.26),(4.55,.001)],iron,28)]; caps=[]; capb=[]; rods=[]; rodb=[]; pist=[]
    J=[(CZ[0]+.48),(CZ[0]+CZ[1])/2,(CZ[1]+CZ[2])/2,(CZ[2]+CZ[3])/2,CZ[3]-.48]
    cr=[lathe((kx,ky,z-.14),fw,[(0,.26),(.28,.26),(.28,.001)],shiny,28) for z in J]+[lathe((kx,ky,.0),fw,[(0,.26),(.02,.22),(.5,.22),(.5,.14),(1.1,.14),(1.1,.001)],shiny,24),lathe((kx,ky,-4.12),(0,0,-1),[(0,.26),(.2,.4),(.25,.4),(.25,.001)],shiny,32)]
    for i,z in enumerate(CZ):
        s=1 if i in (0,3) else -1; p=(kx,ky+s*st)
        cr.append(lathe((p[0],p[1],z-.12),fw,[(0,.25),(.24,.25),(.24,.001)],shiny,24))
        for a in (z-.34,z+.13): cr.append(loft([[(kx+.32*math.cos(t)+(.0),p[1]+s*(.3*math.sin(t)) if math.sin(t)>0 else ky-s*.22+s*.5*math.sin(t),k) for t in T(32)] if s>0 else [(kx+.32*math.cos(t),p[1]+.3*math.sin(t) if math.sin(t)<0 else ky+.22+.5*math.sin(t),k) for t in T(32)] for k in (a,a+.21)],iron,True,30))
        top=ky+s*st+1.55; pist.append(lathe((cx,top-.28,z),up,[(-.02,.35),(.0,.41),(.3,.415),(.31,.39),(.335,.39),(.34,.415),(.38,.415),(.39,.39),(.415,.39),(.42,.415),(.47,.415),(.48,.39),(.505,.39),(.51,.415),(.555,.415),(.565,.4),(.565,.001)],alu,40)); pist.append(lathe((cx-.3,top,z),(1,0,0),[(0,.1),(.6,.1),(.6,.001)],shiny,16))
        rods.append(lathe((p[0],p[1],z-.1),fw,[(0,.26),(0,.35),(.2,.35),(.2,.26)],iron,28,False)); rods.append(lathe((cx,top,z-.1),fw,[(0,.11),(0,.17),(.2,.17),(.2,.11)],iron,20,False)); rods.append(loft([[(x+u,y,z+v) for u,v in ((-w,-.05),(-w,.05),(w,.05),(w,-.05))] for x,y,w in ((p[0],p[1]+.3,.16),(p[0]*.6+cx*.4,p[1]+.6,.11),(cx,top-.15,.08))],iron,True,30))
        rodb+=[k for e in (1,-1) for k in bolt((p[0]+e*.3,p[1]-.2,z),(0,-1,0),.045,.06,.4)]
    for z in J: caps.append(block([(kx-.62,z-.12),(kx+.62,z-.12),(kx+.62,z+.12),(kx-.62,z+.12)],ky-.42,ky-.02,iron,.05,.05)); capb+=[k for e in (1,-1) for k in bolt((kx+e*.45,ky-.42,z),(0,-1,0),.075,.1,1.0)]
    join('crankshaft',cr); join('main_caps',caps); join('main_cap_bolts',capb); join('connecting_rods',rods); join('rod_bolts',rodb); join('pistons',pist)
    # ---- the head: gasket, bolts, valves, tappets, camshafts
    g=loft([[(x,y,z) for x,z in rounded([(-1.75,-4.2),(1.25,-4.2),(1.25,.28),(-1.75,.28)],.15,4)] for y in (6.4,6.425)],steelg); join('head_gasket',[g]+[ring((cx,6.426,z),up,.44,.025,shiny,40,6,.6) for z in CZ])
    HZ=(-.14,-1.1,-2.06,-3.02,-3.98); join('head_bolts',[k for z in HZ for x in (cx-.24,cx+.24) for k in (lathe((x,6.9,z),up,[(0,.12),(.02,.12),(.02,.09),(.12,.09),(.12,.001)],zinc,12),lathe((x,6.9,z),(0,-1,0),[(0,.05),(1.3,.05),(1.3,.001)],zinc,10))])
    CX=dict(ex=cx-.52,int=cx+.52); val=[]; tap=[]; cams=[]; ccap=[]; ccb=[]; lobe=lambda t,up_:.13+.075*max(0,math.cos(t-up_))**3
    for side,x in CX.items():
        s=1 if side=='int' else -1; cams.append(lathe((x,7.1,-4.15),fw,[(0,.1),(4.55,.1),(4.55,.001)],shiny,20)); cams.append(lathe((x,7.1,.05),fw,[(0,.13),(.08,.13),(.08,.1)],shiny,6))
        for i,z in enumerate(CZ):
            ang=math.pi/2+(0,math.pi*.5,-math.pi*.5,math.pi)[i]*-1+s*.9
            for dz in (-.2,.2):
                v0=np.array((cx+s*.2,6.46,z+dz)); v1=np.array((x,6.86,z+dz)); d=v1-v0; L=np.linalg.norm(d); val.append(lathe(tuple(v0),tuple(d),[(0,.15),(.03,.15),(.08,.04),(L,.028),(L,.001)],shiny,20)); 
                n,u_,w_=axis(d); val.append(tube([tuple(v0+n*(L*.45+.34*k/40*1.0)+.075*(u_*math.cos(k*.9)+w_*math.sin(k*.9))) for k in range(0,41)],.014,chain,6,1,line=True))
                tap.append(lathe((x,6.78,z+dz),up,[(0,.15),(.12,.155),(.15,.15),(.155,.13),(.155,.001)],shiny,28))
                cams.append(loft([[(x+lobe(t,ang)*math.cos(t),7.1+lobe(t,ang)*math.sin(t),z+dz+h) for t in T(36)] for h in (-.065,.065)],shiny,True,40))
        for z in (-.12,-1.1,-2.06,-3.02,-3.9): ccap.append(loft([[(x+u,7.1+v,z+h) for u,v in [(-.27,-.03),(-.27,.05),(-.17,.07)]+[(.15*math.cos(t),.05+.15*math.sin(t)) for t in np.linspace(math.pi*.85,math.pi*.15,9)]+[(.17,.07),(.27,.05),(.27,-.03)]] for h in (-.09,.09)],alu,True,30)); ccb+=[k for e in (1,-1) for k in bolt((x+e*.22,7.155,z),up,.036,.05,.3)]
    join('valves',val); join('tappets',tap); join('camshafts',cams); join('cam_caps',ccap); join('cam_cap_bolts',ccb)
    # ---- the chain and what guides it. Seen from the front the crankshaft turns clockwise, so the slack side is on the car's right, where the tensioner sits
    zc=.42; W=[(kx,ky,.2),(CX['ex'],7.1,.37),(CX['int'],7.1,.37)]
    join('cam_sprockets',gear((CX['ex'],7.1,zc-.05),.35,.1,38//2*2,iron,.05,5)+gear((CX['int'],7.1,zc-.05),.35,.1,38,iron,.05,5)); join('cam_sprocket_bolts',[k for x in CX.values() for k in bolt((x,7.1,zc+.085),fw,.09,.08,.4)])
    join('timing_chain',run([(x,y,r+.02) for x,y,r in W],zc,.11,chain)); join('crank_sprocket',gear((kx,ky,zc-.06),.18,.12,19,iron,.14)+gear((kx,ky,.24),.17,.09,18,iron,.14))
    bar=lambda P_,w,mat,z=zc:loft([[(x+n*o,y,z+k) for o,k in ((0,-.07),(0,.07),(w,.07),(w,-.07))] for x,y,n in P_],mat,True,40)
    X0=lambda y:np.interp(y,[4.2,7.1],[kx-.24,CX['ex']-.42]); X1=lambda y:np.interp(y,[4.2,7.1],[kx+.24,CX['int']+.42]); ys=np.linspace(4.55,6.6,12)
    join('tensioner_arm',[bar([(X0(y)+.03*math.sin((y-4.55)/2.05*math.pi),y,-1) for y in ys],.05,plast),bar([(X0(y)-.05+.03*math.sin((y-4.55)/2.05*math.pi),y,-1) for y in ys],.13,alu)]+bolt((X0(6.55)-.12,6.55,zc+.08),fw,.055,.07,.35))
    join('chain_guide',[bar([(X1(y),y,1) for y in ys],.05,plast),bar([(X1(y)+.05,y,1) for y in ys],.09,alu)]+bolt((X1(6.45)+.1,6.45,zc+.08),fw,.05,.06,.3)+bolt((X1(4.8)+.1,4.8,zc+.08),fw,.05,.06,.3))
    tx=X0(5.2)-.1; join('chain_tensioner',[box((tx-.42,tx-.12),(4.98,5.34),(zc-.09,zc+.09),alu,.05,.03),lathe((tx-.12,5.2,zc),(1,0,0),[(0,.08),(.12,.08),(.13,.06),(.13,.001)],shiny,20),box((tx-.36,tx-.2),(5.34,5.39),(zc-.03,zc+.05),shiny,.01,.01)]+[k for y in (5.05,5.27) for k in bolt((tx-.35,y,zc+.09),fw,.045,.06,.3)])
    # ---- oil pump
    px,py=-.75,3.62; join('oil_pump_sprocket',gear((px,py,.24),.17,.07,18,iron,.05)+bolt((px,py,.35),fw,.06,.07,.2)); join('oil_pump_chain',run([(kx,ky,.18),(px,py,.18)],.28,.07,chain,.06))
    join('oil_pump_guides',[panel((-.72,4.12,.28),(.75,.62,0),(-.62,.75,0),.5,.05,.08,plast,.02,.01),panel((-.22,3.72,.28),(.75,.62,0),(-.62,.75,0),.42,.05,.08,plast,.02,.01)]+bolt((-.86,4.12,.36),fw,.04,.05,.2)+bolt((-.12,3.68,.36),fw,.04,.05,.2))
    join('oil_pump',[lathe((px,py,.22),(0,0,-1),[(0,.12),(.05,.3),(.42,.3),(.46,.26),(.46,.001)],alu,30),box((px-.1,px+.1),(py+.2,py+.45),(-.2,.1),alu,.04,.03)]+[k for a in (.6,2.2,3.8,5.4) for k in bolt((px+.23*math.cos(a),py+.23*math.sin(a),.17),fw,.035,.05,.3)])
    join('oil_strainer',[tube([(px,py-.2,-.15),(px,3.1,-.3),(px+.05,2.72,-.8),(px+.2,2.62,-1.3)],.07,alu,14),lathe((px+.22,2.62,-1.4),(0,-1,0),[(-.05,.1),(0,.24),(.1,.26),(.1,.001)],alu,28)])
    # ---- what closes the engine
    H=[(-1.72,-.05+.31,6.9)]; ol=[(-1.55,3.42),(-1.6,3.95),(-1.42,4.6),(-1.5,5.1),(-1.3,5.7),(-1.45,6.2),(-1.68,6.8),(1.42,6.75),(1.28,6.3),(1.1,5.7),(1.05,5.2),(1.2,4.75),(1.4,4.2),(1.38,3.45),(.55,3.36),(-.1,3.36),(-.75,3.36)]
    join('front_cover_bolts',[k for i,(x,y) in enumerate(ol) for k in bolt((x*.965-.006,y+(.05 if y<3.6 else 0),.66),fw,.045,.06,.45)]+[k for x,y in ((-.42,6.62),(0,6.45),(.35,6.62),(1.12,4.9)) for k in bolt((x,y,.66),fw,.07,.08,.45)])
    join('front_oil_seal',[lathe((kx,ky,.6),fw,[(0,.33),(.09,.33),(.095,.3),(.05,.27),(.03,.235),(.07,.225),(.06,.215)],seal,48,False)]); join('crank_bolt',[lathe((kx,ky,1.0),fw,[(0,.24),(.05,.24),(.05,.17),(.19,.165),(.2,.15),(.2,.001)],zinc,6,a=20),lathe((kx,ky,1.0),fw,[(-.01,.25),(.045,.25),(.045,.16)],zinc,28,False),lathe((kx,ky,1.0),(0,0,-1),[(0,.085),(.6,.085),(.6,.001)],zinc,14)])
    join('block_plug',bolt((-1.86,3.95,-.62),(-1,0,0),.09,.09,.3))
    join('valve_cover_gasket',[tube([(x,7.0,z) for x,z in rounded([(-1.6,-4.14),(1.2,-4.14),(1.2,.55),(-1.6,.55)],.2,6)]+[(-1.6,7.0,-3.9)],.028,seal,8,1,line=True)]); VB=[(-1.66,z) for z in (.2,-.9,-2.1,-3.3,-4.1)]+[(1.26,z) for z in (.2,-.9,-2.1,-3.3,-4.1)]+[(-.9,.6),(.45,.6),(cx+.02,-1.1),(cx+.02,-3.02)]
    join('valve_cover_bolts',[k for x,z in VB[:12] for k in bolt((x,7.16,z),up,.045,.07,.3)]+[k for x,z in VB[12:] for k in bolt((x,7.64,z),up,.045,.07,.7)])
    # ---- behind the engine
    join('rear_oil_seal',[lathe((kx,ky,-4.33),(0,0,-1),[(0,.62),(.05,.62),(.06,.45),(.02,.42),(.04,.39)],alu,48,False)]+[k for t in np.linspace(.3,2*math.pi+.3,6,endpoint=False) for k in bolt((kx+.55*math.cos(t),ky+.55*math.sin(t),-4.38),(0,0,-1),.035,.05,.2)])
    join('flywheel',[lathe((kx,ky,-4.42),(0,0,-1),[(0,.36),(0,1.28),(.05,1.32),(.16,1.32),(.18,1.25),(.2,1.2),(.2,.62),(.12,.58),(.12,.3)],iron,72,False),ring((kx,ky,-4.51),fw,1.33,.03,shiny,90,6)]); join('flywheel_bolts',[k for t in T(8) for k in bolt((kx+.27*math.cos(t),ky+.27*math.sin(t),-4.56),(0,0,-1),.055,.07,.3)])
