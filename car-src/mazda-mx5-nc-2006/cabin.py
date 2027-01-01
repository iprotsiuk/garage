"""The cabin. Places and sizes: two scans of it by the owner, moved onto the car. Shapes: photos."""
from lib import *
def quiet(name,color,rough,s=.25):
    k=M(name,color,0,rough); k.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=s; return k
def make():
    NOW[0]='cabin'; up=(0,1,0)
    soft=quiet('dash_soft',(.026,.0265,.029),.75); gloss=M('piano_black',(.008,.008,.01),0,.08); cloth=quiet('seat_cloth',(.026,.0262,.0275),1.); check=quiet('seat_check',(.0125,.0126,.0135),1.); silver=M('trim_silver',(.55,.56,.58),.7,.35); carpet=quiet('carpet',(.02,.02,.022),1.); dial=M('dial',(.012,.012,.015),0,.4); white=M('marks',(.85,.85,.85),0,.5); redm=M('needle_red',(.7,.05,.03),0,.5); grille=M('speaker_mesh',(.045,.046,.05),.3,.6); fabric=M('soft_top',(.02,.02,.022),0,1); screen=M('radio_screen',(.35,.42,.3),0,.3); belt=M('seat_belt',(.07,.075,.085),0,.9); rubber2=M('pedal_rubber',(.05,.05,.052),0,.8); redb=M('buckle_red',(.75,.05,.03),0,.5)
    # ---- floor, tunnel and walls
    fl=[]
    for a,b in ((1,6.6),(-6.6,-1)):
        fl.append(sheet([[(x,y,z) for x in np.linspace(a,b,5)] for z,y in ((-17.9,2.7),(-16.4,2.25),(-13,2.12),(-9,2.12),(-6.6,2.3),(-5.5,3.4),(-5.0,5.0))],carpet))
    for s in (1,-1): fl.append(sheet([[(s*x,y,z) for z in (-18.2,-15,-11,-7,-5)] for x,y in ((6.6,2.1),(6.75,3.05),(7.35,3.15),(7.55,3.05),(7.55,2.15))],carpet))
    fl+=[box(sorted((s*6.62,s*6.9)),(2.2,6.9),(-9.0,-5.6),carpet,.08,.05) for s in (1,-1)]
    join('floor',fl)
    join('tunnel',[loft([[(x*w,y if y<4 else y+t,z) for x,y in ((-1.15,2.1),(-1.1,3.6),(-.9,4.75),(.9,4.75),(1.1,3.6),(1.15,2.1))] for z,w,t in ((-18,1,0),(-10,1,0),(-8.4,1.1,.1),(-7,1.35,.55),(-5,1.75,1.4))],carpet,False,closed=False)])
    join('scuff_plates',[box(sorted((s*6.85,s*7.35)),(3.16,3.2),(-13.4,-9.2),silver,.06,.01) for s in (1,-1)])
    # ---- seats
    for s,e in ((1,''),(-1,'_r')):
        c=3.72; k=[]
        def pad(st,mat,w,edge,th):
            """st: z, y of the middle line of the padding, and how wide; edge: how high the bolsters stand."""
            R=[]
            st=np.array(st,float); p=through(np.c_[st[:,0],st[:,1],st[:,2]],5); q=through(np.c_[st[:,3],st[:,4],st[:,4]*0],5)
            for i in range(len(p)):
                d=p[min(i+1,len(p)-1)]-p[max(i-1,0)]; d=d[:2]/np.linalg.norm(d[:2]); n=np.array([d[1],-d[0]]) 
                if n[1]<0 and abs(n[1])>abs(n[0]): n=-n
                W,E,H=p[i][2],q[i][0],q[i][1]; r=[]
                for u,h in ((-1,-H),(-1.04,-H*.4),(-1.02,E*.75),(-.93,E),(-.8,E*.85),(-.62,.08),(-.3,0),(0,-.01),(.3,0),(.62,.08),(.8,E*.85),(.93,E),(1.02,E*.75),(1.04,-H*.4),(1,-H)): r.append((s*(c+u*W),p[i][1]+n[1]*h,p[i][0]+n[0]*h))
                R.append(r)
            return loft(R,mat,a=60)
        # z, y, half width, bolster, thickness
        def cushion(P,mat,uu=None,lift=0,prof=None):
            """P: along the middle line: z, y, half width, how high the bolsters stand, thickness."""
            R=[]; P=np.array(P,float); a_=through(P[:,:3],6); b_=through(np.c_[P[:,3:5],P[:,3]*0],6); n=None
            for i in range(len(a_)):
                d=a_[min(i+1,len(a_)-1)]-a_[max(i-1,0)]; d=d[:2]/np.linalg.norm(d[:2]); n=np.array([d[1],-d[0]])*FL
                W,E,H=a_[i][2],max(b_[i][0],0),max(b_[i][1],.05); r=[]
                if uu is None:
                    t=np.linspace(-1,1,25); top=[(u,E*math.exp(-((abs(u)-.84)/.15)**2)-H*.75*max(0,(abs(u)-.88)/.12)**2.2) for u in t]
                    r=[*top,(.97,-H),(.5,-H),(0,-H),(-.5,-H),(-.97,-H)]
                else: r=[(u,E*math.exp(-((abs(u)-.84)/.15)**2)+lift) for u in uu]
                R.append([(s*(c+u*W),a_[i][1]+n[1]*h,a_[i][0]+n[0]*h) for u,h in r])
            if uu is None: return loft(R,mat,a=60)
            o=sheet(R,mat); o.data.materials.append(cloth); n_=len(R[0])-1
            for f_ in o.data.polygons: f_.material_index=(f_.index//n_+f_.index%n_)%2
            return o
        def fine(P):
            P=np.array(P,float); L_=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; from scipy.interpolate import CubicSpline
            return CubicSpline(L_,P)(np.linspace(0,L_[-1],7))
        FL=-1
        base=[(-15.9,3.25,2.0,.1,.5),(-15.6,3.3,2.2,.25,.95),(-14.6,3.42,2.32,.42,1.05),(-13.0,3.8,2.4,.46,1.05),(-11.95,4.05,2.36,.3,.95),(-11.45,3.98,2.2,.12,.7),(-11.2,3.6,2.0,.0,.35)]
        back=[(-15.5,3.2,2.0,.2,.6),(-15.75,3.8,2.2,.4,.8),(-16.2,4.9,2.34,.6,.85),(-16.8,6.3,2.38,.62,.8),(-17.3,7.4,2.2,.42,.7),(-17.65,8.2,1.72,.16,.62),(-17.85,8.8,1.42,.06,.58),(-18.0,9.5,1.36,.03,.55),(-18.12,10.05,1.24,.0,.45),(-18.25,10.32,.95,.0,.2)]
        k.append(cushion(base,cloth))
        k.append(cushion(fine(base[1:5]),check,np.linspace(-.56,.56,30),.035))
        FL=1; k.append(cushion(back,cloth)); k.append(cushion(fine(back[1:5]),check,np.linspace(-.56,.56,30),.04))
        k.append(tube([(s*(c-1.3),8.45,-17.32),(s*c,8.36,-17.27),(s*(c+1.3),8.45,-17.32)],.035,dark,6,8))
        k+=[box(sorted((s*(c+a-.15),s*(c+a+.15))),(2.15,2.6),(-15.8,-11.6),steel) for a in (-1.6,1.6)]+[box(sorted((s*(c-1.9),s*(c+1.9))),(2.5,3.0),(-15.4,-11.7),dark)]
        join('seat'+e,k)
        join('seat_belt'+e,[panel((s*1.42,3.9,-14.95),(0,.95,.3),(0,-.3,.95),.75,.32,.2*s,dark,.05),panel((s*1.36,4.3,-14.85),(0,.95,.3),(0,-.3,.95),.12,.22,.22*s,redb,.04),sheet([[(s*(x+d),y,z+.0) for d in (0,.42)] for x,y,z in ((5.75,8.35,-18.25),(5.95,8.2,-17.95),(6.12,6.0,-17.4),(6.2,4.0,-16.9),(6.2,2.9,-16.6))],belt),panel((s*6.0,8.4,-18.15),(1,0,0),(0,1,.3),.62,.4,.12,dark,.08)])
        # roll hoop behind the seat
        join('roll_hoop'+e,[tube([(s*(c+x),y,z) for x,y,z in ((-1.75,7.4,-18.85),(-1.72,8.8,-18.95),(-1.5,9.65,-19.05),(-1.1,10.0,-19.1),(0,10.08,-19.1),(1.1,10.0,-19.1),(1.5,9.65,-19.05),(1.72,8.8,-18.95),(1.75,7.4,-18.85))],.17,quiet('hoop',(.012,.012,.013),.7),16)])
        # door trim with its speakers
        d=[]; face=lambda y,z:np.interp(y,[3.2,4.4,5.6,7.0,7.6,8.4],[6.72,6.42,6.55,6.72,6.6,6.85])+.05*max(0,(-9.5-z)*0)
        zz=lambda y:(np.interp(y,[3.2,4,6,8.5],[-8.3,-7.75,-7.55,-7.7]),np.interp(y,[3.2,4,5,6,8.5],[-15.2,-17,-17.8,-18.2,-18.35])); ys=[3.25,3.7,4.4,5.0,5.3,5.42,5.6,6.4,7.0,7.12,7.3,7.7,8.1,8.38,8.46]
        fx=lambda y:np.interp(y,[3.25,3.7,4.4,5.0,5.3,5.42,5.6,6.4,7.0,7.12,7.3,7.7,8.1,8.38,8.46],[6.8,6.5,6.4,6.38,6.4,6.62,6.72,6.75,6.72,6.6,6.52,6.5,6.58,6.75,7.2])
        d.append(sheet([[(s*fx(y),y,z) for z in np.linspace(*zz(y),14)] for y in ys],soft))
        inw=(-s,0,0); sp=(s*6.42,4.45,-9.1); d+=[lathe(sp,inw,[(-.1,.98),(.1,.98),(.13,.93),(.13,.86),(.06,.84)],silver,48),lathe(sp,inw,[(0,.85),(.07,.83),(.1,.5),(.11,.01)],grille,40)]
        sp2=(s*6.7,6.32,-9.35); d+=[lathe(sp2,inw,[(-.05,.42),(.06,.42),(.08,.37)],soft,36),lathe(sp2,inw,[(0,.38),(.05,.36),(.07,.01)],grille,32)]
        d+=[tube([(s*6.62,7.0,-10.75),(s*6.25,6.8,-10.85),(s*6.18,6.2,-11.05),(s*6.25,5.6,-11.25),(s*6.5,5.35,-11.3)],.14,soft,12),panel((s*6.56,6.97,-10.72),(0,0,-1),(0,1,0),.4,.32,-.3*s,silver,.06)]
        d+=[panel((s*6.52,7.72,-11.0),(0,0,-1),(0,1,0),1.15,.44,-.06*s,silver,.21),panel((s*6.47,7.74,-11.0),(0,0,-1),(0,1,0),.98,.3,-.03*s,dark,.14),panel((s*6.43,7.65,-11.05),(0,0,-1),(0,1,0),.85,.13,-.06*s,chrome,.06)]
        d+=[lathe((s*6.2,4.3,-10.45),up,[(0,.32),(.1,.36),(.85,.4),(.9,.4),(.9,.33),(.2,.3)],soft,30,False)]
        join('door_trim'+e,d)
        join('sun_visor'+e,[panel((s*2.9,11.86,-12.75),(1,0,0),(0,.12,-1),3.6,1.35,-.08,soft,.2)])
    # ---- dashboard: places measured on the photo from the driver's seat, with the camera worked out from the things in it
    X=np.linspace(-6.95,6.95,70); bow=lambda x:.75*(abs(x)/6.95)**3; sag=lambda x:-.12*(abs(x)/6.95)**3
    strip=(M('dash_strip',(.05,.051,.053),.3,.55))
    row=lambda pr:[[(x,y+sag(x),z+bow(x)) for x in X] for z,y in pr]
    join('dashboard',[sheet(row([(-6.7,8.62),(-7.0,8.7),(-7.6,8.72),(-8.2,8.62),(-8.65,8.47),(-8.86,8.36),(-8.93,8.29),(-8.9,8.24)]),soft),
        sheet(row([(-9.02,7.13),(-9.13,7.11),(-9.17,7.07),(-9.15,6.9),(-9.1,6.86)]),strip),
        sheet(row([(-9.1,6.86),(-9.22,6.84),(-9.27,6.76),(-9.26,6.3),(-9.18,5.85),(-9.05,5.68),(-8.7,5.6),(-7.9,5.5),(-7.2,5.4),(-6.2,5.4)]),soft)]
        +[sheet([[(x,y+sag(x),z+bow(x)) for z,y in ((-6.7,8.6),(-8.0,8.6),(-8.93,8.25),(-9.0,7.6),(-9.1,6.9),(-9.2,6.0),(-8.7,5.6))] ,[(x,y+sag(x),z+bow(x)) for z,y in ((-6.7,5.5),(-7,5.5),(-7.2,5.5),(-7.4,5.5),(-7.6,5.5),(-8,5.5),(-8.4,5.55))]],soft) for x in (-6.95,6.95)])
    join('dash_trim',[sheet(row([(-8.9,8.25),(-8.93,8.1),(-8.95,7.8),(-8.96,7.5),(-8.99,7.25),(-9.03,7.13)]),gloss)])
    V=[]
    for x,r in ((6.25,.36),(1.56,.41),(-1.56,.41),(-6.25,.36)):
        c=np.array((x,7.78+sag(x),-8.95+bow(x))); a=(0,.08,-1); k_=r/.41
        V+=[lathe(c,a,[(-.1,r+.05),(.06,r+.045),(.13,r+.02),(.16,r-.02),(.13,r-.05),(-.05,r-.06)],silver,56,False),lathe(c,a,[(-.02,r-.05),(-.02,.01)],dark,40)]
        for q in np.linspace(-.27,.27,5)*k_: h_=2*math.sqrt(max(.004,(r-.06)**2-q*q)); V.append(panel((x+q,c[1],c[2]-.05),(0,1,0),(.3,0,1),h_,.11*k_,.018,black,.008,.004))
        for q in np.linspace(-.24,.24,4)*k_: w_=2*math.sqrt(max(.004,(r-.06)**2-q*q)); V.append(panel((x,c[1]+q,c[2]-.02),(1,0,0),(0,.2,1),w_,.06,.014,dark,.006,.004))
        V.append(loft([[(x+f*(.07 if abs(math.sin(t))<.7 else .06)*math.cos(t),c[1]+f*.15*math.sin(t),c[2]-z_) for t in T(24)] for z_,f in ((.02,1),(.13,1),(.15,.8),(.15,.01))],silver))
    join('air_vents',V)
    gb=[(-5.75,6.78),(-2.05,6.72),(-1.98,5.82),(-5.6,5.8)]
    face_=lambda x,y,h:(x,y,float(np.interp(y,[5.85,6.3,6.76],[-9.18,-9.26,-9.27]))+bow(x)-h)
    ol=rounded([(a,b,0) for a,b in gb],.16,5); join('glove_box',[loft([[face_(p[0],p[1],h) for p in inset(ol,i)] for h,i in ((-.03,0),(.09,0),(.11,.03))],soft,a=50),
        panel(face_(-4.1,6.32,.11),(1,0,0),(0,1,.05),.85,.17,-.03,black,.07,.01),panel(face_(-4.1,6.35,.14),(1,0,0),(0,1,.05),.8,.09,-.05,soft,.04,.01)]
        +[panel(face_(-1.72+.02*k,6.72-.09*k,.0),(1,0,0),(0,1,.05),.36,.045,-.035,black,.02,.008) for k in range(10)])
    hz=[]
    for z,k,dy in ((-7.6,.62,.0),(-8.1,.86,.0),(-8.7,.98,.02),(-9.35,1.03,.05),(-9.85,1.02,.06),(-9.98,1.0,.05),(-9.98,.955,.04),(-9.7,.935,.03),(-9.2,.92,.0)): hz.append([(3.5+1.66*k*math.copysign(abs(math.cos(t))**.8,math.cos(t)),8.15+dy+1.1*k*math.sin(t),z+.18*abs(math.cos(t))**3) for t in np.linspace(-.35,math.pi+.35,40)])
    join('cluster_hood',[sheet(hz,soft)])
    g=[loft([[(3.5+1.56*math.cos(t),8.15+1.02*math.sin(t),z) for t in T(40)] for z in (-9.2,-9.12)],dial)]
    for x,y,r,n,a0,a1 in ((4.17,8.13,.57,8,-120,75),(2.83,8.13,.57,13,-120,90),(3.5,8.72,.29,9,-60,60),(4.84,7.72,.26,6,-150,30),(2.16,7.72,.26,6,150,-30)):
        c=(x,y,-9.22); g+=[lathe((x,y,-9.2),(0,0,-1),[(0,r+.05),(.09,r+.04),(.12,r+.015),(.1,r-.015),(.02,r-.02)],silver,48,False),disc(c,(0,0,-1),r-.02,.02,dial,40,.005)]
        for q in np.radians(np.linspace(a0,a1,n)): g.append(panel((x-(r-.09)*math.sin(q),y+(r-.09)*math.cos(q),-9.245),(math.sin(q),math.cos(q),0),(math.cos(q),-math.sin(q),0),.02,.075,-.004,white,.003,.001))
        q=math.radians(a0); g.append(panel((x-.4*r*math.sin(q),y+.4*r*math.cos(q),-9.262),(math.cos(q),math.sin(q),0),(-math.sin(q),math.cos(q),0),.025,.8*r,-.006,white,.005,.001)); g.append(disc((x,y,-9.25),(0,0,-1),r*.13,.03,black,20))
    g+=[panel((3.5,7.55,-9.24),(1,0,0),(0,1,0),.52,.26,-.01,screen,.04,.003)]
    join('gauges',g)
    # ---- steering wheel: 370 mm, three spokes
    leather=quiet('wheel_leather',(.017,.017,.018),.6); grip=quiet('wheel_grip',(.03,.03,.032),.85); satin=M('wheel_silver',(.36,.365,.375),.75,.38)
    c=np.array((3.66,7.85,-11.2)); n=np.array((0,.30,-.954)); u=np.array((1.,0,0)); v=np.cross(n,u); v=v if v[1]>0 else -v; q=lambda a,b,h=0:tuple(c+u*a+v*b+n*h); up_=.1 if np.cross(u,v)@n>0 else -.1
    def rim(t0,t1,mat,k,w=1.):
        R=[]
        for t in np.linspace(t0,t1,k): R.append([q((1.79+.165*w*math.cos(a))*math.cos(t),(1.79+.165*w*math.cos(a))*math.sin(t),.155*w*math.sin(a)) for a in T(16)])
        return loft(R,mat,False,60)
    d_=math.radians; sw=[]
    for a,b,mt in ((-28,38,grip),(38,142,leather),(142,208,grip),(208,332,leather)): sw.append(rim(d_(a),d_(b),mt,max(8,int((b-a)/3)),1.04 if mt is grip else 1.))
    for a in (-28,38,142,208): sw.append(rim(d_(a-.7),d_(a+.7),dark,3,1.055))
    def plate(o,h,mat,th,r_,ins=.05): o=rounded([(a,b,0) for a,b in o],r_,5); return loft([[q(p[0],p[1],h_-.0*abs(p[0])) for p in inset(o,i)] for h_,i in ((h-th,0),(h-.03,0),(h,ins*.5),(h+.005,ins))],mat,a=50)
    for s in (1,-1):
        sw.append(plate([(s*.6,.34),(s*1.72,.40),(s*1.70,-.24),(s*.6,-.18)],.02,satin,.14,.08)); sw.append(plate([(s*.86,.25),(s*1.46,.27),(s*1.44,-.12),(s*.84,-.10)],.045,leather,.05,.07))
    for a in (1.0,1.3):
        for b in (-.03,.15): sw.append(plate([(a-.12,b+.06),(a+.12,b+.06),(a+.12,b-.06),(a-.12,b-.06)],.065,black,.03,.03,.015))
    sw+=[plate([(-.30,-.55),(.30,-.55),(.46,-1.72),(-.46,-1.72)],.0,satin,.14,.07),plate([(-.05,-.7),(.05,-.7),(.10,-1.66),(-.10,-1.66)],.012,quiet('spoke_line',(.05,.05,.052),.5),.03,.03,.01)]
    pad=lambda k:[(k*a,.03+k*b) for a,b in ((-.76,.28),(-.52,.62),(0,.72),(.52,.62),(.76,.28),(.74,-.2),(.46,-.66),(0,-.8),(-.46,-.66),(-.74,-.2))]
    from scipy.interpolate import CubicSpline
    def loop(k): p_=np.array(pad(k)+[pad(k)[0]]); cs_=CubicSpline(np.arange(len(p_)),p_,bc_type='periodic'); return cs_(np.linspace(0,len(p_)-1,60,endpoint=False))
    sw+=[loft([[q(a,b,h) for a,b in loop(k)] for h,k in ((-.55,.7),(-.2,.95),(.02,1.02),(.12,.99),(.19,.9),(.235,.72),(.255,.5),(.26,.01))],soft,a=60),lathe(q(0,.06,.24),n,[(0,.42),(.03,.42),(.045,.4),(.04,.37),(.045,.3),(.06,.01)],gloss,48)]
    join('steering_wheel',sw); col=lambda h:tuple(c-n*h)
    join('steering_column',[tube([col(.3),col(1.0),col(2.2)],.42,soft,20,1),tube([col(2.2),(3.5,5.7,-7.4),(3.0,3.6,-5.4)],.14,steel,12,4)]+[tube([tuple(np.array(col(.95))+[s*.35,.1,0]),tuple(np.array(col(.85))+[s*1.3,.3,0])],.075,black,10,1) for s in (1,-1)])
    # ---- middle: radio, heating, console
    n2=np.array((0,.2,-.98)); n2/=np.linalg.norm(n2); u=np.array((-1.,0,0)); v=np.cross(n2,u); v=v if v[1]>0 else -v; o=np.array((0,6.9,-9.42)); q=lambda a,b,h=0:tuple(o+u*(-a)*-1*-1+v*b+n2*h); sg=1 if np.cross(u,v)@n2>0 else -1
    from scipy.interpolate import CubicSpline as CS_
    arch=lambda k,d=0:[(1.36*math.cos(t),.22+(.98-d)*math.sin(t)) for t in np.linspace(0,math.pi,k)]
    def out(w,y0): return [(w+.0,y0)]+[(1.36,-.55)]+[((1.36)*math.cos(t)**1 if 0 else 1.36*math.copysign(abs(math.cos(t))**.75,math.cos(t)),.1+1.06*math.sin(t)) for t in np.linspace(0,math.pi,34)]+[(-1.36,-.55),(-w,y0)]
    body=out(1.24,-1.52); cs=[loft([[q(a,b,h) for a,b in inset(body,i)] for h,i in ((-.75,0),(.0,0),(.04,.02),(.055,.06))],soft,a=50)]
    P=lambda a,b,w,h,mat,t=.03,r=.03,at=.05:panel(q(a,b,at),u,v,w,h,t*sg,mat,r,min(.008,t*.4)); kn=lambda a,b,r,h,mat=black,at=.05:lathe(q(a,b,at),n2,[(0,r),(h*.8,r*.96),(h,r*.88),(h,.01)],mat,36)
    btn=quiet('buttons',(.012,.012,.013),.5); lcd=M('radio_screen',(.17,.2,.15),0,.35)
    cs+=[P(0,-.01,2.36,1.0,quiet('radio_face',(.02,.02,.022),.6),.012,.12)]                                          # the radio
    cs+=[P(a,.68+.0*a,.36,.085,btn,.025) for a in (-.88,-.29,.29,.88)]+[P(0,.53,1.5,.06,dark,.006,.02,.06),P(-.98,.5,.2,.07,btn),P(.98,.5,.2,.07,btn)]
    cs+=[P(0,.26,1.68,.36,btn,.012,.05,.06),P(0,.26,1.52,.27,lcd,.006,.02,.072)]
    for a in (-1.0,1.0): cs+=[kn(a,.26,.2,.03,btn,.06),kn(a,.26,.165,.2,btn,.07),lathe(q(a,.26,.262),n2,[(0,.12),(.008,.115),(.008,.01)],dark,30)]
    cs+=[P(a,-.03,.33,.075,btn,.03,.03,.06) for a in np.linspace(-.98,.98,6)]+[P(0,-.29,1.22,.3,btn,.03,.05,.06),P(0,-.33,.42,.11,M('plaque',(.2,.2,.205),.6,.4),.006,.015,.09)]
    cs+=[P(a,b,.155,.15,mt,.03,.03,.06) for a in (-1.04,-.84,.84,1.04) for b,mt in ((-.21,btn),(-.38,btn))]+[P(a,-.295,.15,.03,silver,.035,.01,.06) for a in (-1.04,-.84,.84,1.04)]
    cs+=[P(0,-.62,2.52,.02,dark,.004,.005,.053)]
    join('radio',cs)
    join('hazard_switch',[P(0,.99,.5,.22,btn,.03,.04),loft([[q(.075*math.sin(t),.985+.075*math.cos(t),.084) for t in T(3)],[q(.05*math.sin(t),.985+.05*math.cos(t),.084) for t in T(3)]],redm,False)])
    hv=[P(0,-1.02,2.42,.74,quiet('climate_face',(.02,.02,.022),.6),.03,.1)]
    for a in (-.86,0,.86):
        hv+=[lathe(q(a,-1.0,.08),n2,[(0,.335),(.02,.33),(.025,.31),(.01,.3)],quiet('dial_ring',(.045,.045,.048),.45),48,False),lathe(q(a,-1.0,.08),n2,[(0,.3),(.13,.285),(.15,.26),(.15,.01)],btn,48),lathe(q(a,-1.0,.23),n2,[(0,.255),(.004,.25),(.004,.01)],quiet('dial_face',(.004,.004,.005),.35),40)]
        for t in np.radians(np.linspace(-125,125,11)): hv.append(panel(q(a-.2*math.sin(t),-1.0+.2*math.cos(t),.236),u*math.cos(t)+v*math.sin(t),v*math.cos(t)-u*math.sin(t),.014,.04,.003*sg,white,.004,.001))
        hv.append(P(a,-1.0,.07,.03,white,.002,.008,.236))
    join('climate_control',hv)
    # the console: open shelf under the heater, the ring with the gaiter, window switches, box between the seats
    top=lambda z:np.interp(z,[-18.2,-17.2,-16,-15.6,-13,-10.4,-9.4],[6.0,5.9,5.45,5.3,5.2,5.1,4.95]); wid=lambda z:np.interp(z,[-18,-14,-11,-9.9,-9.2],[1.02,.98,1.0,1.1,1.24])
    con=[loft([[(k*x,y,z) for k in (wid(z),) for x,y in ((-1.1,2.6),(-1.03,top(z)-.35),(-.97,top(z)-.06),(-.9,top(z)),(.9,top(z)),(.97,top(z)-.06),(1.03,top(z)-.35),(1.1,2.6))] for z in (-18.1,-17.2,-16.6,-16,-15.6,-14.5,-13,-12,-11,-10.4,-9.9,-9.4,-9.0)],soft,a=40)]
    for s in (1,-1): con.append(loft([[(s*(1.24-.03*k+d),y,z-e) for d,e in ((-.13,0),(0,0),(0,.02),(-.13,.02))] for k,(y,z,) in enumerate(((5.5,-9.62),(5.2,-9.75),(5.0,-10.05),(4.95,-10.4)))],soft,a=60)); con.append(box(sorted((s*1.12,s*1.24)),(4.4,5.5),(-9.75,-8.9),soft,.03,.02))
    con+=[panel((0,5.13,-9.0),(1,0,0),(0,1,0),2.3,.9,-.02,dark,.05),panel((0,5.06,-9.95),(1,0,0),(0,0,-1),1.5,.55,.05,black,.12),panel((0,5.12,-9.95),(1,0,0),(0,0,-1),1.36,.42,.008,dark,.1)]
    con+=[panel((0,5.33,-16.55+.75),(1,0,0),(0,.12,-1),1.5,1.35,.05,soft,.12),panel((0,5.22,-13.35),(1,0,0),(0,0,-1),.62,.66,.03,black,.05)]+[loft([[(s*.145+x,5.25+h*(1 if abs(z+13.35)<.2 else .4)+.05*((z+13.35)/.26)**2,z) for x in (-.125,.125)]+[(s*.145+x,5.24,z) for x in (.125,-.125)] for z in np.linspace(-13.62,-13.08,7) for h in (.05,)],M('window_switch',(.12,.122,.125),.3,.45),a=50) for s in (1,-1)]
    con+=[panel((0,5.205+.0*k,-12.72-.0-.065*k),(1,0,0),(0,0,-1),1.55,.025,.012,black,.008,.004) for k in range(5)]
    join('console',con)
    sh=np.array((-.04,5.12,-11.6)); lea=quiet('gaiter',(.013,.013,.014),.5,.4); gat=[]
    for h,r,f in ((.06,.76,.0),(.12,.72,.03),(.2,.6,.07),(.34,.44,.09),(.55,.31,.07),(.78,.22,.04),(.95,.17,.0)): gat.append([(sh[0]+r*(1+f*math.cos(4*t+.6)+f*.6*math.cos(7*t))*math.cos(t),sh[1]+h+.02*math.sin(9*t)*(r>.3),sh[2]+r*(1+f*math.cos(4*t+.6))*math.sin(t)-.02*h) for t in T(56)])
    join('shifter',[lathe(sh,up,[(.02,.90),(.09,.885),(.125,.85),(.12,.79),(.06,.76)],silver,72,False),loft(gat,lea,True,a=60),lathe(sh+[0,.93,-.02],(0,1,.03),[(0,.15),(.02,.165),(.1,.16),(.12,.14)],silver,28)])
    join('shift_knob',[lathe(sh+[0,1.03,-.02],(0,1,.04),[(0,.14),(.04,.18),(.14,.225),(.26,.26),(.37,.265),(.46,.245),(.5,.225)],leather,40),lathe(sh+[0,1.525,.0],(0,1,.04),[(-.02,.23),(.02,.225),(.035,.2),(.03,.175)],silver,40,False),lathe(sh+[0,1.525,.0],(0,1,.04),[(.0,.18),(.03,.17),(.045,.1),(.05,.01)],gloss,36)])
    bx=lambda k:(-1.14-.04*k,6.02-.62*k-.1*k*k,-10.95-2.9*k)
    join('parking_brake',[loft([[tuple(np.array(bx(k))+[r*.95*math.cos(t),r*1.15*math.sin(t),0]) for t in T(24)] for k,r in ((0,.02),(.0,.11),(.012,.145),(.05,.16),(.3,.165),(.55,.17),(.62,.19),(.66,.17),(.85,.16),(1.0,.2))],leather,a=50),lathe(bx(0),(0,.2,1),[(-.02,.07),(.05,.065),(.07,.04),(.07,.01)],silver,20)]
        +[panel(np.array(bx(k))+[0,.195,0],(1,0,.35*w),(0,.2,1),.1,.014,.008,quiet('stitch',(.12,.12,.125),.8),.004,.002) for i,k in enumerate(np.linspace(.08,.52,22)) for w in ((1,-1)[i%2],)])
    # ---- bulkhead behind the seats
    bh=[sheet([[(x,y,z-.02*abs(x)) for x in np.linspace(-6.6,6.6,24)] for y,z in ((2.7,-17.9),(5,-18.3),(7.2,-18.75),(8.7,-19.05),(8.85,-19.4),(8.8,-20.4))],carpet)]
    nb=np.array((0,.22,.975)); u=np.array((1.,0,0)); v=np.cross(nb,u); v=v if v[1]>0 else -v
    bh+=[panel((0,7.0,-18.55),u,v,2.7,3.6,.2,soft,.15),panel((0,6.35,-18.18),u,v,2.1,2.15,.05,black,.05),panel((0,7.05,-18.0),u,v,.8,.5,.05,dark,.08),panel((0,7.1,-17.95),u,v,.7,.3,.04,black,.05),panel((0,8.15,-18.62),u,v,.8,.55,.05,black,.07)]
    join('rear_bulkhead',bh); rs=[]
    for s in (1,-1): rs+=[panel((s*.83,8.15,-18.62),u,v,.72,.66,.05,black,.05)]+[panel((s*.83,8.15+k,-18.565-k*.22),u,v,.66,.02,.03,dark,.005,.004) for k in np.linspace(-.27,.27,12)]
    join('rear_speakers',rs)
    join('dash_speaker',[panel((0,8.525,-7.75),(1,0,0),(0,0,-1),.95,.3,.03,black,.08)]+[panel((k,8.552,-7.75),(1,0,0),(0,0,-1),.025,.24,.008,dark,.004,.002) for k in np.linspace(-.4,.4,17)])
    join('wind_deflector',[panel((0,8.95,-19.1),(1,0,0),(0,1,-.15),3.2,.26,.12,black,.05)])
    # ---- the soft top, folded under the hardtop's window
    st=[sheet([[(x,y+.12*math.cos(x/5.8*math.pi/2),z) for x in np.linspace(-5.7,5.7,24)] for z,y in ((-19.35,9.0),(-19.45,9.2),(-20.2,9.28),(-21.3,9.27),(-21.45,9.15))],black)]
    for i,(z,y) in enumerate(((-21.6,8.98),(-22.3,8.95),(-23.0,8.9))): st.append(tube([(x,y+.1*math.cos(x/5.8*math.pi/2),z+.35*(abs(x)/5.6)**3) for x in np.linspace(-5.6,5.6,16)],.3,fabric,12,2))
    join('soft_top_folded',st)
    # ---- pedals, mirror, roof latch
    pd=[]
    for x,w,h,y,z in ((4.35,.55,.62,3.75,-7.25),(3.3,.55,.6,3.75,-7.25)): pd+=[panel((x,y,z),(-1,0,0),(0,.85,.5),w,h,.12,rubber2,.1),tube([(x,y+.2,z+.15),(x+.15,5.0,-6.4),(x+.2,6.2,-6.2)],.07,black,8)]
    pd+=[panel((2.35,3.55,-6.95),(-1,0,0),(0,.85,.5),.38,1.15,.1,rubber2,.08),tube([(2.35,3.9,-6.7),(2.3,4.9,-6.1),(2.3,5.8,-5.9)],.08,black,8),panel((5.65,3.2,-6.9),(-1,0,0),(0,.8,.55),.75,1.9,.18,rubber2,.06)]
    join('pedals',pd)
    join('rear_view_mirror',[loft([[(1.15*k*np.sign(math.cos(t))*abs(math.cos(t))**.55,11.05+.32*k*np.sign(math.sin(t))*abs(math.sin(t))**.6,z) for t in T(36)] for z,k in ((-11.05,.7),(-11.2,.98),(-11.32,1),(-11.34,.95),(-11.335,.01))],black,a=50),loft([[(1.09*k*np.sign(math.cos(t))*abs(math.cos(t))**.55,11.05+.29*k*np.sign(math.sin(t))*abs(math.sin(t))**.6,z) for t in T(36)] for z,k in ((-11.342,1),(-11.345,.01))],chrome),tube([(0,11.2,-11.05),(0,11.55,-10.95)],.07,black,10,1)])
    join('roof_latch',[panel((0,11.98,-12.9),(1,0,0),(0,.06,-1),1.7,1.0,-.12,black,.25),panel((0,11.85,-12.75),(1,0,0),(0,.06,-1),.6,1.15,-.12,black,.12),panel((-.62,11.84,-12.8),(1,0,0),(0,.06,-1),.2,.18,-.03,dark,.03),panel((0,11.75,-12.05),(1,0,0),(0,.1,-1),.62,.28,-.05,M('dome_light',(.9,.7,.45),0,.4),.06)])
    # ---- the amplifier, behind the left seat bar where the manual draws it
    join('bose_amplifier',[box((3.7,5.1),(6.35,7.05),(-19.2,-18.95),M('amp_case',(.13,.13,.135),.6,.5),.04,.03)]+[box((x-.025,x+.025),(6.38,7.02),(-19.45,-19.2),M('amp_case',(.13,.13,.135),.6,.5),.01,.01) for x in np.linspace(3.85,4.95,12)]+[box((3.5,3.75),(6.55,6.85),(-19.15,-18.98),black),box((5.05,5.25),(6.45,6.55),(-19.05,-19.0),steel,.02,.01)])
