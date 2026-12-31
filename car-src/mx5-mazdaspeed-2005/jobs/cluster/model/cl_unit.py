"""Instrument cluster, standard and Mazdaspeed, with plugs, loom and screws.   ./b.sh model/cl_unit.py  -> work/cl_unit.blend, work/cl_unit_joints.json
Everything is built in the local cluster frame (u right, v up, n to the driver, cm) and moved by place.CL at the end."""
import sys,os
from base import *
import csg,manifold3d as m,random
from csg import M,rod,union,cut,paint,rev
from place import CL
from PIL import Image,ImageDraw,ImageFont
from mathutils.geometry import delaunay_2d_cdt
CS=m.CrossSection;W=WORK+'/cl_unit';os.makedirs(W,exist_ok=True);IN='/usr/share/fonts/opentype/inter/'
rad=math.radians;N3=(0,0,1);random.seed(4);rng=np.random.default_rng(4)
OUT=[];J={}
# ------------------------------------------------------------------ measures (read off ref/02, 04, 05, 06, 07)
TACH=(-5.66,-2.04);SPEED=(5.66,-2.04);OIL=(0,.55);FUEL=(-11.9,-4.0);TEMP=(11.9,-4.0)
SMALL={'oil':(OIL,1.80,1.69),'fuel':(FUEL,1.98,1.80),'temp':(TEMP,1.98,1.80)}      # centre, radius of the well at the top, at the dial
PIV={'oil':-.55,'fuel':-.60,'temp':-.60}                                            # needle axis below the middle of the dial
FR=3.86;NP=.9                                                                       # radius of the big dials, height of the grained window plate
SOCK=[(-7.73,1.26,22.2,5.3,16),(0,3.23,0,3.5,10),(7.73,1.26,-22.2,5.3,16)]           # u, v, slope, length, pins
SOCKN=-5.4                                                                          # plane of the printed plate
SEAT={1:(-13,1.2,-1.6),2:(13,1.2,-1.6),3:(-6.9,-8.3,-.4),4:(6.9,-8.3,-.4)}
ROD=(3.4,-6.02)
Ghalf=[(0,7.2),(2,7.08),(3.9,6.78),(5.6,6.28),(7.1,5.68),(8.5,4.93),(9.75,4.05),(10.8,3.1),(11.7,2.05),(12.36,1.2),(13.05,.15),(13.75,-1.1),(14.4,-2.5),(14.75,-3.7),(14.72,-4.9),(14.2,-5.95),(13.35,-6.6),(12.4,-6.85),(8,-6.85),(4,-6.85),(0,-6.85)]
Phalf=[(0,7.2),(2,7.08),(3.9,6.78),(5.6,6.28),(7.1,5.68),(8.5,4.93),(9.75,4.05),(10.8,3.1),(11.7,2.05),(12.36,1.2),(13.1,.15),(13.95,-1.1),(14.8,-2.5),(15.35,-3.8),(15.4,-4.9),(14.95,-6.1),(14.1,-6.95),(13.2,-7.2),(8,-7.2),(4,-7.2),(0,-7.2)]
Ahalf=[(0,2.86),(2.6,2.74),(5.2,2.34),(7.9,1.6),(9.9,.78),(11.4,-.1),(12.5,-1.0),(13.4,-2.05),(14.0,-3.1),(14.2,-4.1),(14.0,-5.1),(13.45,-5.9),(12.7,-6.35),(11.9,-6.5),(8,-6.5),(4,-6.5),(0,-6.5)]
def smooth(h):
    """closed outline from its right half, rounded, flat bottom kept"""
    k=next(i for i,p in enumerate(h) if i>2 and p[1]==h[-1][1]);top=[(-h[1][0],h[1][1])]+h[:k+1]
    q=[V((a,b,0)) for a,b in top];s=spline(q,.25);i0=min(range(len(s)),key=lambda i:abs(s[i].x)+(0 if s[i].y>0 else 99));r=[(p.x,p.y) for p in s[i0:]]
    r+=[(h[k][0]*(1-j/12),h[-1][1]) for j in range(1,13)];return np.array(r+[(-a,b) for a,b in r[-2:0:-1]])
def grow(P,d):
    """outline moved outward by d"""
    t=np.roll(P,-1,0)-np.roll(P,1,0);t/=np.linalg.norm(t,axis=1)[:,None];return P+d*np.stack([-t[:,1],t[:,0]],1)
AN=None
def polar(P,n=112):
    """the outline at n fixed directions seen from inside, so that different outlines can be lofted"""
    global AN
    c=np.array([0,-2.6])
    if AN is None:
        q=polar.base;e=np.diff(np.vstack([q,q[:1]]),axis=0);h=np.unwrap(np.arctan2(e[:,1],e[:,0]));b=abs(np.diff(np.r_[h[-1:],h]));b=np.minimum(b,abs(b-2*np.pi));d=np.r_[0,np.cumsum(np.linalg.norm(e,axis=1)*.75+6*(b+np.roll(b,-1))/2)];x=np.interp(np.arange(n)*d[-1]/n,d,np.r_[q[:,0],q[0,0]]);y=np.interp(np.arange(n)*d[-1]/n,d,np.r_[q[:,1],q[0,1]]);AN=np.arctan2(y-c[1],x-c[0])
    a=np.unwrap(np.arctan2(P[:,1]-c[1],P[:,0]-c[0]));r=np.hypot(*(P-c).T);a=a[::-1];r=r[::-1];a=np.r_[a-2*np.pi,a,a+2*np.pi];r=np.r_[r,r,r]
    t=AN;t=np.where(t<a[0],t+2*np.pi,t);R=np.interp(t,a,r);return c+np.stack([np.cos(t),np.sin(t)],1)*R[:,None]
G=smooth(Ghalf);PF=smooth(Phalf);A=smooth(Ahalf);polar.base=G
# polar() flips a clockwise outline; orientation of all rings is the same afterwards
def lens(u,v):return 1.5+(v+6.85)/14.05*2.75+.4*(1-(u/15)**2)
def ring(P,h):
    q=polar(P);return np.c_[q,h(q[:,0],q[:,1]) if callable(h) else np.full(len(q),h)]
def circ(x,y,r,n=48):return CS.circle(r,n).translate((x,y))
def pol(p):return csg.cs(p)
def ex(c,a,b):return c.extrude(abs(b-a)).translate((0,0,min(a,b)))
def Rz(g,a,x=0,y=0,z=0):return g.rotate((0,0,a)).translate((x,y,z))
def bx(x0,x1,y0,y1,z0,z1):return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def rbox(w,h,r,z0,z1,x=0,y=0,b=0,n=5):
    c=pol(rrect(w,h,r,n))
    if not b:return ex(c,z0,z1).translate((x,y,0))
    e=1e-3;s=1 if z1>z0 else -1;i=pol(rrect(w-2*b,h-2*b,max(.01,r-b*.6),n))
    return csg.hull(ex(c,min(z0,z1-s*b),max(z0,z1-s*b)),ex(i,min(z1-s*e,z1),max(z1-s*e,z1))).translate((x,y,0))
def mirr(g):return g.mirror((1,0,0))
def cone(x,y,z0,r0,z1,r1,n=48):return M.cylinder(z1-z0,r0,r1,n).translate((x,y,z0))
# ------------------------------------------------------------------ materials
def grain():
    n=256;h=np.zeros((n,n));k=np.fft.fftfreq(n)[:,None]**2+np.fft.fftfreq(n)[None]**2
    for s,w in((.06,1),(.14,.5)):f=np.fft.ifft2(np.fft.fft2(rng.normal(size=(n,n)))*np.exp(-k/(2*s*s))).real;h+=w*f/f.std()
    h/=h.std();gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.32;gy=(np.roll(h,1,0)-np.roll(h,-1,0))*.32;z=1/np.sqrt(gx*gx+gy*gy+1)
    Image.fromarray((np.stack([-gx*z*.5+.5,-gy*z*.5+.5,z*.5+.5],-1)*255).astype('u1')).save(W+'/cl_grain.png')
def speck():
    n=256;k=np.fft.fftfreq(n)[:,None]**2+np.fft.fftfreq(n)[None]**2
    f=np.fft.ifft2(np.fft.fft2(rng.normal(size=(n,n)))*np.exp(-k/(2*.17**2))).real;f/=f.std();g=np.clip(181+11*f+3*rng.normal(size=(n,n)),110,240)
    Image.fromarray(np.stack([g*.985,g*.995,g],-1).clip(0,255).astype('u1')).save(W+'/cl_speck.png')
grain();speck();GR='../../work/cl_unit/cl_grain'
mat('cl_white',(226,227,222),.5,uvs=.3);mat('cl_plate',(37,38,41),.62,0,GR,1.0,uvs=.95);mat('cl_black',(13,13,15),.3);mat('cl_gloss',(7,7,9),.16);mat('cl_satin',(204,206,209),.36,.6);mat('cl_chrome',(228,229,231),.07,1)
mat('cl_silver',(181,183,185),.46,.25,tex=W+'/cl_speck.png',uvs=.8);mat('cl_cream',(238,233,215),.55);mat('cl_ink',(37,38,45),.6);mat('cl_inkblk',(20,20,22),.6);mat('cl_zone',(214,64,46),.55);mat('cl_zonew',(232,226,222),.55)
mat('cl_smoke',(62,64,69),.5);mat('cl_lamp',(34,37,41),.42);mat('cl_screen',(25,26,29),.7);mat('cl_needle',(214,42,40),.28,coat=.4);mat('cl_needlehi',(240,112,104),.25);mat('cl_lcd',(178,184,128),.32,coat=.3)
mat('cl_glass',(170,176,180),.04,0,alpha=.04);mat('cl_clear',(214,221,224),.08,0,alpha=.3);mat('cl_copper',(196,122,78),.35,.85);mat('cl_solder',(168,166,158),.3,.9);mat('cl_screwst',(186,178,156),.32,.9);mat('cl_bulbgrey',(92,92,88),.6)
mat('cl_sign',(58,60,64),.5);mat('cl_purple',(66,40,126),.5);mat('cl_plugw',(226,222,206),.5);mat('cl_plugk',(28,28,30),.5);mat('cl_tape',(23,23,25),.68,0,GR,.4,uvs=.35);mat('cl_blkscrew',(24,24,26),.4,.4);mat('cl_blue',(24,92,176),.35,coat=.4)
WC={'or':(206,112,40),'gn':(44,126,84),'gy':(120,124,132),'br':(112,74,52),'rd':(178,44,42),'ye':(212,178,60),'wh':(214,212,204),'bu':(52,86,160),'pu':(118,80,130),'bk':(34,34,36),'pk':(206,140,148),'lg':(128,186,120)}
for k,c in WC.items():mat('cl_w'+k,c,.45)
def make(name,g,mt,ang=33):
    o=csg.make(name,g,mt,bpy.context.scene.collection,MATS,ang);return o
def quick(vs,fs,m_,name='q',smooth=True,ang=35):
    o=obj(name,vs,fs,m_,smooth);sm(o,ang);return o
# ------------------------------------------------------------------ letters as flat outlines
FC={}
def glyphs(s,font,res=2):
    """outline of a text, 1 = height of the capitals, left at 0"""
    k=(s,font);res=5 if font==BX else 3
    if k in FC:return FC[k]
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load(IN+font,check_existing=True);c.resolution_u=res;o=bpy.data.objects.new('t',c);col.objects.link(o)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.verts.index_update()
    nx={}
    for f in bm.faces:
        s_=1 if f.normal.z>0 else -1
        for l in f.loops:
            if l.edge.is_boundary:
                a,b=l.vert,l.link_loop_next.vert
                if s_<0:a,b=b,a
                nx.setdefault(a.index,[]).append(b.index)
    P=[(v.co.x,v.co.y) for v in bm.verts];L=[]
    while nx:
        a=next(iter(nx));p=[a];b=nx[a].pop()
        if not nx[a]:del nx[a]
        while b!=p[0]:
            p.append(b);n_=nx[b].pop()
            if not nx[b]:del nx[b]
            b=n_
        L.append([P[i] for i in p])
    bm.free();bpy.data.objects.remove(o);H_=.727
    g=CS.even_odd([[(x/H_,y/H_) for x,y in l] for l in L]);FC[k]=g;return g
def word(s,h,font,x=0,y=0,sx=1.0,track=0,al=.5):
    """text h high, middle at x, y"""
    if track:
        g=[];p=0
        for ch in s:
            q=glyphs(ch,font);b=q.bounds();g.append(q.translate((p-b[0],0)));p+=b[2]-b[0]+track
        g=CS.batch_boolean(g,m.OpType.Add)
    else:g=glyphs(s,font)
    b=g.bounds();return g.translate((-(b[0]*(1-al)+b[2]*al),-.5)).scale((h*sx,h)).translate((x,y))
def stroke(pts,w,close=False):
    """bent line of width w with square ends and pointed corners"""
    P=[V((a,b)) for a,b in pts];n=len(P);L=[];R=[]
    for i in range(n):
        a=P[i-1] if i or close else None;b=P[(i+1)%n] if i<n-1 or close else None
        d1=(P[i]-a).normalized() if a is not None else (b-P[i]).normalized();d2=(b-P[i]).normalized() if b is not None else d1
        n1=V((-d1.y,d1.x));n2=V((-d2.y,d2.x));k=(n1+n2).normalized();k=k/max(.35,k.dot(n1));L.append(P[i]+k*w/2);R.append(P[i]-k*w/2)
    f=lambda q:[(a.x,a.y) for a in q]
    if close:o,i=pol(f(L)),pol(f(R));return (o-i) if o.area()>i.area() else (i-o)
    return pol(f(L+R[::-1]))
def add(*c):return CS.batch_boolean(list(c),m.OpType.Add)
def mazdaspeed(h):
    """the name on the tachometer, drawn stroke by stroke"""
    t=.2;g=[];x=0
    def put(w,*c,k=0):
        nonlocal x;x-=k;g.append(add(*c).translate((x,0)));x+=w+.13
    H1=1-t/2;B=t/2
    M_=lambda:(1.28,stroke([(t/2,0),(t/2,.66)],t),pol([(0,.8),(0,1),(1.18,1),(1.28,.9),(1.28,0),(1.08,0),(1.08,.8)]),stroke([(.64,0),(.64,.9)],t))
    A_=lambda:(1.02,pol([(0,0),(.62,1),(1.02,1),(1.02,0),(.82,0),(.82,.8),(.73,.8),(.235,0)]),pol([(.36,.2),(.48,.38),(.9,.38),(.9,.2)]))
    Z_=lambda:(1.0,pol([(.06,1),(1.0,1),(1.0,.84),(.38,.2),(1.0,.2),(1.0,0),(0,0),(0,.16),(.62,.8),(.06,.8)]),)
    D_=lambda:(1.06,pol([(0,0),(0,.66),(.2,.66),(.2,.2),(.7,.2),(.86,.36),(.86,.68),(.74,.8),(0,.8),(0,1),(.84,1),(1.06,.78),(1.06,.28),(.8,0)]),)
    S_=lambda:(1.0,pol([(1.0,1),(1.0,.8),(.24,.8),(.24,.61),(.82,.61),(1.0,.46),(1.0,.14),(.84,0),(0,0),(0,.2),(.78,.2),(.78,.41),(.2,.41),(.04,.55),(.04,.86),(.2,1)]),)
    P_=lambda:(1.02,pol([(0,0),(0,.66),(.2,.66),(.2,.0)]),pol([(0,1),(.86,1),(1.02,.85),(1.02,.45),(.86,.3),(.3,.3),(.3,.49),(.8,.49),(.8,.8),(0,.8)]))
    E_=lambda:(.94,pol([(0,0),(0,1),(.94,1),(.94,.8),(.2,.8),(.2,.6),(.88,.6),(.88,.41),(.2,.41),(.2,.2),(.94,.2),(.94,0)]))
    for i,f in enumerate((M_,A_,Z_,D_,A_,S_,P_,E_,E_,D_)):put(*f(),k={1:.12,4:.3}.get(i,0))
    q=add(*g);w=x-.13;return q.translate((-w/2,-.5)).transform(np.array([[.99*h,.28*h,0],[0,h,0]]))
def beam_icon(x,y,s):
    d=pol([(.02,.42),(-.12,.3),(-.17,0),(-.12,-.3),(.02,-.42)]+[(.02+.48*math.cos(a),.42*math.sin(a)) for a in np.linspace(-math.pi/2+.12,math.pi/2-.12,16)])
    return add(d,*[pol([(-.3-.36,k*.185-.03),(-.26,k*.185-.03),(-.26,k*.185+.03),(-.3-.36,k*.185+.03)]) for k in(-2,-1,0,1,2)]).scale((s,s)).translate((x,y))
def pump_icon(x,y,s):
    b=add(pol([(-.42,-.5),(.12,-.5),(.12,-.42),(.08,-.42),(.08,.5),(-.38,.5),(-.38,-.42),(-.42,-.42)]))-pol([(-.3,.08),(0,.08),(0,.4),(-.3,.4)])
    h=stroke([(.08,-.02),(.18,-.02),(.22,-.08),(.22,-.3),(.3,-.38),(.4,-.3),(.4,.02),(.33,.14),(.33,.24),(.38,.28),(.2,.46)],.07);n=pol([(.33,.12),(.42,.12),(.42,.3),(.33,.3)])
    return add(b,h,n).scale((s,s)).translate((x,y))
def can_icon(x,y,s):
    o=stroke([(-.22,.1),(.1,.1),(.42,.3),(.5,.27),(.18,-.2),(-.22,-.2)],.045,True);h=stroke([(-.22,.08),(-.44,.2),(-.5,.08),(-.24,-.08)],.045);c=add(stroke([(-.06,.1),(-.06,.23)],.05),stroke([(-.16,.23),(.04,.23)],.05))
    d=pol([(.6,.2),(.565,.12),(.6,.07),(.635,.12)]);return add(o,h,c,d).scale((s,s)).translate((x,y))
def heat_icon(x,y,s):
    w=lambda y0,a,b:stroke([(a+(b-a)*i/16,y0+.045*math.sin(i/16*6*math.pi+.5)) for i in range(17)],.055)
    return add(stroke([(0,-.2),(0,.52)],.085),circ(0,-.22,.115,14),*[pol([(.03,k-.03),(.25,k-.03),(.25,k+.03),(.03,k+.03)]) for k in(.42,.27,.12)],w(-.24,-.52,-.17),w(-.24,.17,.52),w(-.42,-.42,.42)).scale((s,s)).translate((x,y))
# ------------------------------------------------------------------ dial scales
TA=lambda k:float(np.interp(k,[0,.5,7,7.5,8],[215.5,204,7,-13.6,-34.5]))
SA=lambda v:float(np.interp(v,[0,10,20,40,60,80,100,120,130,140,150],[219.5,210.5,192.5,157.8,122.6,87.6,50.6,13.6,-2.6,-19,-35.4]))
def tick(a,r0,r1,w):
    c,s=math.cos(rad(a)),math.sin(rad(a));return pol([(r0*c+s*w/2,r0*s-c*w/2),(r1*c+s*w/2,r1*s-c*w/2),(r1*c-s*w/2,r1*s+c*w/2),(r0*c-s*w/2,r0*s+c*w/2)])
def sector(a0,a1,r0,r1,n=24):
    q=np.radians(np.linspace(a0,a1,n));return pol([(r0*math.cos(t),r0*math.sin(t)) for t in q]+[(r1*math.cos(t),r1*math.sin(t)) for t in q[::-1]])
def at(r,a):return r*math.cos(rad(a)),r*math.sin(rad(a))
RO=3.88;BI='Inter-BoldItalic.otf';BX='Inter-ExtraBoldItalic.otf';SI='Inter-SemiBoldItalic.otf'
def dial_tach(new):
    red=6.5 if new else 7.0;ink=[];rd=[];wt=[]
    for i in range(81):
        k=i/10;a=TA(k)
        if i%10==0:ink.append(tick(a,3.35,RO,.115))
        elif i%5==0:ink.append(tick(a,3.44,RO,.10))
        elif k>red:wt.append(tick(a,3.44,RO,.024))
        else:ink.append(tick(a,3.44,RO,.03))
    rd=sector(TA(red),TA(8),3.44,RO,40)
    da={0:.8,1:0,2:0,3:-.4,4:0,5:.2,6:0,7:0,8:2.2};R={0:2.93,8:3.02}
    for k in range(9):ink.append(word(str(k),.58,BX,*at(R.get(k,3.0),TA(k)+da[k]),1.16))
    ink.append(beam_icon(-1.13,1.68,.76));ink.append(word('x1000r/min',.31,'Inter-SemiBoldItalic.otf',.03,-1.66,1.2,track=.15))
    if new:ink.append(mazdaspeed(.232).translate((.05,-1.12)))
    lamps=[circ(-1.72,-2.62,.515,40),circ(-.28,-2.62,.515,40)];return ink,[('cl_zonew',wt),('cl_zone',[rd]),('LAMP',lamps)]
def dial_speed(new):
    ink=[]
    for v in range(12,150,2):
        if v%10:ink.append(tick(SA(v),3.47,RO,.027))
    for v in range(0,151,10):ink.append(tick(SA(v),3.35 if v%20==0 else 3.44,RO,.115 if v%20==0 else .10))
    rr={0:2.88,20:2.74,40:2.84,60:2.94,80:2.99,100:2.75,120:2.62,140:2.66};da={0:3.2,20:-1.2,40:-1,60:.4,80:.6,100:1.2,120:1.8,140:1.5}
    for v in rr:ink.append(word(str(v),.46,BX,*at(rr[v],SA(v)+da[v]),1.2))
    k={0:(1.86,-2),20:(1.80,-.5),40:(1.87,0),60:(1.93,-.5),80:(1.96,-.3),100:(1.99,0),120:(1.98,0),140:(1.96,-.2),160:(1.92,.6),180:(1.84,1.2),200:(1.76,1.6),220:(1.70,1.4),240:(1.74,2.0)}
    for q in range(0,241,10):
        a=SA(q/1.60934)
        if q==0:pass
        elif q%20:ink.append(tick(a,2.23,2.32,.02))
        else:ink.append(tick(a,2.22,2.32,.062))
    for q,(r,d) in k.items():ink.append(word(str(q),.235,SI,*at(r,SA(q/1.60934)+d),1.16))
    ink+=[word('km/h',.2,SI,.05,-1.2,1.1),word('mph',.29,SI,.05,-1.5,1.12)];return ink,[('LAMP',[circ(.28,-2.62,.515,40),circ(1.72,-2.62,.515,40)])]
def dial_small(k):
    p=PIV[k];T=lambda a,r0,r1,w:tick(a,r0,r1,w).translate((0,p));L=lambda s,x,y:word(s,.37,'Inter-ExtraBoldItalic.otf',x,y,1.15)
    if k=='oil':return [T(133.5,1.5,1.78,.15),T(46.5,1.5,1.78,.15),T(106.2,1.5,1.77,.055),T(73.8,1.5,1.77,.055),L('L',-1.33,.2),L('H',1.33,.2),can_icon(.06,.4,.74)]
    if k=='fuel':return [T(130,1.75,2.05,.16),T(50,1.75,2.05,.16),T(90,1.8,2.08,.15),T(115,1.8,2.08,.055),T(65,1.8,2.08,.055),L('E',-1.4,.33),L('F',1.4,.33),pump_icon(.1,.6,.56)]
    arc=sector(128,52,1.93,2.0,28).translate((0,p));return [arc,T(128,1.72,1.99,.05),T(52,1.72,1.99,.05),T(131.6,1.7,1.99,.10),T(48.4,1.7,1.99,.10),L('C',-1.36,.22),L('H',1.36,.22),heat_icon(0,.62,.62)]
def inside(P,q):
    o=np.zeros(len(q),bool)
    for c in P:
        a=np.array(c);b=np.roll(a,-1,0)
        for (x0,y0),(x1,y1) in zip(a,b):
            if y0==y1:continue
            k=(q[:,1]>=min(y0,y1))&(q[:,1]<max(y0,y1));o[k]^=q[k,0]<x0+(q[k,1]-y0)*(x1-x0)/(y1-y0)
    return o
def flat_dial(name,R,layers,base,seg,holes=()):
    """one flat sheet cut into printed areas: nothing lies on top of anything, so nothing flickers. layers: [(material, outline)], first wins"""
    vs=[];es=[];L=[(mt,(g^circ(0,0,R-.003,seg)).simplify(.0012).to_polygons()) for mt,g in layers]
    for ps in [[list(circ(0,0,R,seg).to_polygons()[0])]]+[p for _,p in L]:
        for p in ps:
            b=len(vs);n=len(p);vs+=[V((float(x),float(y))) for x,y in p];es+=[(b+i,b+(i+1)%n) for i in range(n)]
    st=.78;k=int(R/st)+1
    vs+=[V((i*st+.013*j,j*st+.011*i)) for i in range(-k,k+1) for j in range(-k,k+1) if math.hypot(i*st,j*st)<R-.45]
    v,_,f,*_=delaunay_2d_cdt(vs,es,[],0,1e-5,False);v=np.array([tuple(q) for q in v]);f=np.array([q[:] for q in f if len(q)==3])
    c=v[f].mean(1);e1=v[f[:,1]]-v[f[:,0]];e2=v[f[:,2]]-v[f[:,0]];ar=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];f=np.where(ar[:,None]<0,f[:,::-1],f);mi=np.zeros(len(f),int);nm=[base]
    keep=(np.hypot(*c.T)<R)&(abs(ar)>1e-9);done=np.zeros(len(f),bool)
    for mt,p in L:
        if mt not in nm:nm.append(mt)
        k=inside(p,c)&~done;mi[k]=nm.index(mt);done|=k
    f=f[keep];mi=mi[keep];n=len(v);P3=[(a,b,0) for a,b in v];F=[tuple(int(i) for i in q) for q in f]
    rim=[(R*math.cos(2*math.pi*i/seg),R*math.sin(2*math.pi*i/seg)) for i in range(seg)]
    P3+=[(a,b,0) for a,b in rim]+[(a,b,-.095) for a,b in rim];F+=[(n+i,n+seg+i,n+seg+(i+1)%seg,n+(i+1)%seg) for i in range(seg)]+[tuple(range(n+2*seg-1,n+seg-1,-1))]
    o=obj(name,P3,F,None,False)
    for x in nm:o.data.materials.append(MATS[x])
    o.data.polygons.foreach_set('material_index',list(mi)+[0]*(seg+1));u=o.data.uv_layers.new(name='UVMap')
    for lp in o.data.loops:q=o.data.vertices[lp.vertex_index].co;u.data[lp.index].uv=(q.x*.8,q.y*.8)
    return o
def move(o,x=0,y=0,z=0,a=0):o.data.transform(Matrix.Translation((x,y,z))@Matrix.Rotation(rad(a),4,'Z'));return o
# ------------------------------------------------------------------ screws
def phillips(z,r,d=.12,a=0):
    """cutter for a cross recess in a head whose top is at z"""
    t=r*.26;q=[]
    for k in(0,90):q.append(csg.hull(bx(-r*.62,r*.62,-t/2,t/2,z,z+.1),bx(-r*.3,r*.3,-t*.35,t*.35,z-d,z-d+.01)).rotate((0,0,a+k)))
    return union(q)
def pan(x,y,z,r,h,mt,a=20,washer=0,n=18):
    """small pan head screw, seat at z"""
    g=rev([(0,-.05),(r,-.05),(r,h*.45),(r*.86,h*.85),(r*.55,h),(0,h)],(0,0,0),N3,n)-phillips(h,r,h*.7,a)
    if washer:g=g+rod((0,0,-.05),(0,0,.045),washer,n)
    return paint(g,mt).translate((x,y,z))
# ------------------------------------------------------------------ dials with their screws
def pin(x,y,a):
    """the stop that the needle at angle a leans on"""
    d=a+90;q=(x+2.33*math.cos(rad(a))+.13*math.cos(rad(d)),y+2.33*math.sin(rad(a))+.13*math.sin(rad(d)))
    return paint(rev([(0,-.02),(.17,-.02),(.17,.05),(.12,.1),(.045,.12),(.036,.95),(.02,1.0),(0,1.0)],(*q,0),N3,14),'cl_black')
SM=lambda k:[(-1.23,-.6),(1.23,-.6)] if k=='oil' else [(-1.33,-.62),(1.33,-.62)]
def faces(which):
    new=which=='new';base='cl_silver' if new else 'cl_cream';ink='cl_ink' if new else 'cl_inkblk';lamp='cl_smoke' if new else 'cl_lamp';P=[]
    def lay(i,rest):return [(ink,add(*i))]+[(lamp if n=='LAMP' else n,add(*c)) for n,c in rest]
    P.append(move(flat_dial('a',3.95,lay(*dial_tach(new)),base,72),*TACH));P.append(move(flat_dial('a',3.95,lay(*dial_speed(new)),base,72),*SPEED))
    for k,(c,r1,r0) in SMALL.items():P.append(move(flat_dial('a',r0+.06,lay(dial_small(k),[]),base,48),*c))
    s=[]
    for c in(TACH,SPEED):s+=[pan(c[0]+d*1.24,c[1]+.02,0,.155,.15,'cl_blkscrew',12,.185) for d in(-1,1)]
    for k,(c,*_) in SMALL.items():s+=[pan(c[0]+a,c[1]+b,0,.155,.15,'cl_blkscrew',30,.18) for a,b in SM(k)]
    s+=[pin(*TACH,TA(0)),pin(*SPEED,SA(0))];P.append(make('b',union(s),'cl_blkscrew'));return join(f'cluster_{which}_faces',P)
# ------------------------------------------------------------------ needles
def needle(l0,l1,w0,w1,z,tail=0):
    """red bar with a ridge, from -l0 (tail) to l1"""
    sec=lambda x,w,h:[(x,-w/2,z),(x,w/2,z),(x,w/2,z+h*.55),(x,w*.16,z+h),(x,-w*.16,z+h),(x,-w/2,z+h*.55)]
    S=[(-l0,tail or w0,.17),(0,w0,.17),(l1-.03,w1,.13),(l1,w1*.8,.1)];v=[];f=[]
    for s in S:v+=sec(*s)
    mi=[]
    for i in range(len(S)-1):
        for j in range(6):f.append((6*i+j,6*i+(j+1)%6,6*i+6+(j+1)%6,6*i+6+j));mi.append(1 if j==3 else 0)
    f+=[tuple(range(5,-1,-1)),tuple(range(18,24))];mi+=[0,0];o=obj('n',v,f,None,False);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    for x in('cl_needle','cl_needlehi'):o.data.materials.append(MATS[x])
    o.data.polygons.foreach_set('material_index',mi);return o
GAUGES={'tach':(TACH,TA(0),(1.72,3.36,.2,.13,.62,.25),.735,1.28,40),'speed':(SPEED,SA(0),(1.72,3.36,.2,.13,.62,.25),.735,1.28,40),
    **{k:((SMALL[k][0][0],SMALL[k][0][1]+PIV[k]),a,(.2,1.62 if k=='oil' else 1.82,.15,.1,.5),.57 if k=='oil' else .65,1.08,32) for k,a in(('oil',133.5),('fuel',130),('temp',138))}}   # axis, angle at rest, needle, hub
def needles(which):
    """each needle with its hub is an object of its own, because it turns on its own axis"""
    for k,((x,y),a,n,r,h,seg) in GAUGES.items():
        s=[paint(rev([(0,.32),(r*1.0,.32),(r*1.0,h-.08),(r*.93,h),(0,h)],(x,y,0),N3,seg),'cl_black'),paint(rod((x,y,-.02),(x,y,.4),.13,12),'cl_black')]
        if which=='old':s.append(paint(rev([(0,h-.01),(r*1.03,h-.01),(r*1.03,h+.07),(r*.98,h+.12),(r*.88,h+.13),(r*.84,h+.105),(0,h+.12)],(x,y,0),N3,seg),'cl_chrome'))
        J[f'cluster_{which}_needle_{k}']=dict(p=[x,y,0],d=[0,0,1],size=.26)
        yield join(f'cluster_{which}_needle_{k}',[move(needle(*n),x,y,0,a),make('h',union(s),'cl_black')]),(x,y,0)
# ------------------------------------------------------------------ warning lights: the signs that light up on the dark windows
def arcs(r,w,a=52):return [sector(c-a,c+a,r-w/2,r+w/2,14) for c in(0,180)]
def ring_(x,y,r,w):return circ(x,y,r+w/2,32)-circ(x,y,r-w/2,32)
def sign_charge():
    b=lambda x0,x1,y0,y1:pol([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
    return add(stroke([(-.4,-.26),(.4,-.26),(.4,.2),(-.4,.2)],.055,True),b(-.3,-.14,.2,.3),b(.14,.3,.2,.3),b(-.3,-.12,-.05,.0),b(.12,.3,-.05,.0),b(.185,.235,-.115,.065))
def sign_brake():return add(ring_(0,.1,.23,.05),*[c.translate((0,.1)) for c in arcs(.35,.05)],pol([(-.03,.06),(.03,.06),(.04,.24),(-.04,.24)]),circ(0,-.01,.038,12),word('BRAKE',.17,'Inter-Bold.otf',0,-.33,1.05))
def sign_airbag():return add(circ(-.2,.06,.17,28),circ(.14,.27,.09,20),stroke([(.17,.1),(.1,-.18),(-.22,-.24)],.13),stroke([(.33,.12),(.22,-.32),(-.1,-.36)],.05),stroke([(-.42,-.1),(-.3,-.3)],.05))
def sign_abs():return add(ring_(0,0,.29,.05),*arcs(.41,.05),word('ABS',.17,'Inter-Bold.otf',0,0,1.05))
def sign_engine():return add(stroke([(-.24,.16),(.12,.16),(.2,.07),(.3,.07),(.3,-.2),(.2,-.2),(.12,-.28),(-.14,-.28),(-.24,-.18)],.055,True),stroke([(-.05,.16),(-.05,.28)],.055),stroke([(-.17,.29),(.07,.29)],.055),stroke([(-.24,-.03),(-.37,-.03)],.055),stroke([(-.38,.1),(-.38,-.16)],.055),stroke([(.4,.12),(.4,-.24)],.055),stroke([(.3,-.06),(.4,-.06)],.055))
# which light is in which window: the drawing of the instrument cluster in Mazda's 2005 MX-5 Quick Tips, page 4
LIGHT={'charge':(sign_charge,(-.5,-2.3,.2),'plate'),'brake':(sign_brake,(-.56,-3.36,.2),'plate'),'airbag':(sign_airbag,(.5,-2.3,.2),'plate'),'abs':(sign_abs,(TACH[0]-.28,TACH[1]-2.62,0),'faces'),'engine':(sign_engine,(SPEED[0]+.28,SPEED[1]-2.62,0),'faces')}
SIGN={'engine':.92}
def light(k):
    f,(x,y,z),on=LIGHT[k];J['light_'+k]=dict(p=[x,y,z],d=[0,0,1],size=.8,on=on);g=f();return make('cluster_old_light_'+k,ex(g.scale((SIGN.get(k,1),)*2).simplify(.002),-.02,.02).translate((x,y,z)),'cl_sign'),(x,y,z)
# ------------------------------------------------------------------ window plate

def window():
    q=pol([(-1.72,-1.62),(1.72,-1.62),(1.72,-4.0),(-1.72,-4.0)])-circ(*TACH,4.52,96)-circ(*SPEED,4.52,96);return q.offset(-.2,m.JoinType.Round,2,20).offset(.2,m.JoinType.Round,2,20)
def latches():
    for x in(-9.3,-3.0,3.0,9.3):
        G_=polar(G);i=int(np.argmin(abs(G_[:,0]-x)+99*(G_[:,1]<0)));p=G_[i];q=polar(grow(G,.1));t=G_[(i+1)%len(G_)]-G_[i-1];t=t if t[0]>0 else -t;yield x,p,math.degrees(math.atan2(t[1],t[0])),float(lens(*p))-.6
def plate(which):
    up=lambda d:(lambda u,v:lens(u,v)-d)
    body=paint(csg.loft([ring(PF,-.1),ring(PF,.42),ring(grow(PF,-.07),.5)])+csg.loft([ring(grow(G,-.36),.3),ring(grow(G,-.36),up(.32))]),'cl_black')
    bead=ex(pol(grow(PF,-.1)),.45,.6)-ex(pol(grow(PF,-.2)),.3,.8);bead=paint(bead-csg.loft([ring(grow(G,.05),.3),ring(grow(G,.05),.9)]),'cl_black')
    lines=[paint(bx(-11.2,11.2,-7.13+i*.0,-7.08,.45,.66),'cl_black') for i in(0,)]
    cav=paint(csg.loft([ring(grow(A,-.02),NP-.3),ring(A,NP),ring(grow(G,-.52),up(.3)),ring(grow(G,-.48),up(-.4))]),'cl_gloss')
    # the cavity floor is the grained plate
    slab=ex(pol(grow(A,.04)),NP-.5,NP)
    slab=paint(slab,'cl_plate');cuts=[];adds=[]
    for c in(TACH,SPEED):
        cuts+=[paint(circ(*c,4.29,72).extrude(2).translate((0,0,.60)),'cl_black'),paint(circ(*c,FR,72).extrude(2).translate((0,0,-.2)),'cl_black'),ex(circ(*c,4.02,64),-.2,.012)]
        if which=='new':pr=[(4.17,.58),(4.19,.86),(4.13,1.06),(4.04,1.13),(3.97,1.08),(3.91,.92),(3.895,.72),(FR+.005,.66),(FR+.005,.58)]
        else:pr=[(4.17,.58),(4.18,1.02),(4.15,1.10),(4.09,1.13),(4.03,1.10),(4.0,1.02),(4.0,.58)]
        adds.append(paint(rev(pr,(*c,0),N3,72),'cl_satin' if which=='new' else 'cl_chrome'))
        if which=='old':adds.append(paint(rev([(4.02,.58),(4.02,.98),(3.98,.98),(FR,.62),(FR,.58)],(*c,0),N3,72),'cl_black'))
    for k,(c,r1,r0) in SMALL.items():
        cuts+=[paint(cone(*c,-.15,r0-.02,1.3,r1+.05,48),'cl_black'),ex(circ(*c,r0+.09,48),-.2,.012)]
        lip=rev([(r1-.06,.7),(r1-.02,.98),(r1+.02,1.01),(r1+.07,1.01),(r1+.11,.97),(r1+.11,.7)],(*c,0),N3,48);adds.append(paint(lip-cone(*c,-.15,r0-.02,1.3,r1+.05,48)-union([circ(*q,4.29,72).extrude(2) for q in(TACH,SPEED)]),'cl_black'))
    smoke=[]
    for x,y,r in((2.55,1.84,.56),(10.7,-1.12,.6)):
        for s in(-1,1):cuts.append(paint(cone(s*x,y,.3,r-.03,1.2,r,32),'cl_black'));smoke.append(paint(rod((s*x,y,.2),(s*x,y,.36),r-.045,32),'cl_lamp'))
    w=window();cuts.append(paint(ex(w,.16,1.5),'cl_black'));smoke.append(paint(ex(w.offset(-.04,m.JoinType.Round,2,16),.05,.2),'cl_screen'))
    cuts.append(paint(rbox(4.0,.68,.2,.2,1.5,.12,-5.24),'cl_black'));cuts.append(paint(rod((*ROD,NP+.01),(*ROD,5),.47,28),'cl_black'));cuts+=[bx(-2.2,2.45,-5.8,-4.68,-.2,.45),rod((*ROD,-.2),(*ROD,1.5),.21,20),bx(2.1,3.75,-6.32,-5.45,-.2,.3)]
    # bosses on the rim where the clear front snaps on
    lug=[]
    for x,w_ in((-12.0,1.0),(1.0,1.1),(12.0,1.0)):lug.append(paint(csg.hull(bx(x-w_/2,x+w_/2,-7.3,-7.1,-.02,.0),bx(x-w_/2,x+w_/2,-7.2,-7.1,.34,.36)),'cl_black'))
    for x,p,a,z1 in latches():lug.append(paint(union([csg.hull(bx(-.42,.42,-.5,-.3,z1-.56,z1-.22),bx(-.42,.42,-.5,.09,z1-.27,z1-.25))]).rotate((0,0,a)).translate((*p,0)),'cl_black'))
    g=union([cut(union([body,bead]),[cav]),slab]);g=union([cut(g,cuts),*adds,*smoke,*lug,*lines]);return make(f'cluster_{which}_plate',g,'cl_black',30)
# ------------------------------------------------------------------ display with the trip button
def odometer():
    x,y=.12,-5.24;b=paint(rbox(4.5,1.0,.06,-.1,.2,x,y),'cl_white');fr=paint(rbox(4.3,.9,.08,.15,.3,x,y,.02),'cl_black')-rbox(3.96,.62,.12,.24,.5,x,y);l=paint(rbox(3.98,.64,.12,.2,.262,x,y),'cl_lcd')
    arm=paint(bx(2.2,3.68,-6.24,-5.52,-.1,.14),'cl_white');r=paint(rev([(0,.1),(.24,.1),(.24,.2),(.16,.24),(.16,2.68),(.22,2.75),(.22,3.12),(.18,3.19),(0,3.2)],(*ROD,0),N3,20),'cl_black')
    return make('cluster_old_odometer',union([b,fr,l,arm,r]),'cl_white')
# ------------------------------------------------------------------ clear front
def glass():
    up=lambda d:(lambda u,v:lens(u,v)-d);c0=np.array([0,-1.0]);T=.17
    def sheet(d,top):
        R=[ring(grow(G,-d),up(.95)),ring(grow(G,-d),up(top+.24)),ring(grow(G,-d-.07),up(top+.09)),ring(grow(G,-d-.24),up(top))]
        b=polar(grow(G,-d-.24))
        for f in(.86,.6,.32,.1):q=c0+(b-c0)*f;R.append(np.c_[q,lens(q[:,0],q[:,1])-top])
        return R
    o=csg.loft(sheet(0,0));R=sheet(T,T);R[0][:,2]-=.3;g=o-csg.loft(R)
    z=lens(*ROD);g=paint(g,'cl_glass')-rod((*ROD,0),(*ROD,5),.39,28);g=g+paint(rod((*ROD,z-.42),(*ROD,z+.14),.41,28)-rod((*ROD,0),(*ROD,5),.27,28),'cl_clear')
    def latch(x,w,sgn,yo):
        """clear frame that snaps over a lug"""
        z0=float(lens(x,yo))-.95;f=rbox(w,1.0,.12,-.09,.09,0,0)-rbox(w-.44,.42,.06,-.3,.3,0,-.12);return f,z0
    L=[]
    for x,w in((-12.0,1.6),(1.0,1.75),(12.0,1.6)):
        z1=float(lens(x,-6.85))-.55;g1=csg.hull(bx(x-w/2,x+w/2,-7.44,-7.28,-.14,-.12),bx(x-w/2,x+w/2,-7.4,-7.28,z1,z1+.02))-bx(x-w/2+.24,x+w/2-.24,-7.6,-7.2,-.05,.40);rib=[csg.hull(bx(q,q+.13,-7.42,-6.82,z1-.1,z1),bx(q,q+.13,-7.42,-7.2,.40,.42)) for q in(x-w/2,x+w/2-.13)]
        L+=[g1,bx(x-w/2,x+w/2,-7.42,-6.8,z1-.1,z1+.02)]+rib
    for x,p,a,z1 in latches():
        t=union([bx(-.75,.75,-.06,.13,z1-.75,z1)-bx(-.5,.5,-.3,.5,z1-.6,z1-.18),bx(-.75,-.63,-.06,.2,z1-.75,z1),bx(.63,.75,-.06,.2,z1-.75,z1)]).rotate((0,0,a)).translate((*p,0));L.append(t)
    return make('cluster_old_glass',union([g,*[paint(q,'cl_clear') for q in L]]),'cl_glass',40)
# ------------------------------------------------------------------ white housing
K=.0247
def bp(px,py):return ((603-px)*K,(364-py)*K)          # ref/07 -> local, circuit plane
BACK=[(0,4.2),(7.6,4.2),(8.0,3.95),(9.75,2.2),(13.1,-.5),(14.25,-1.7),(14.35,-6.85),(14.1,-7.05),(0,-7.05)]
FILM=[(1.9,3.72),(1.9,4.12),(2.6,4.12),(2.7,3.78),(7.15,3.78),(9.1,2.0),(11.0,1.0),(12.35,-.35),(12.5,-.62),(12.97,-.64),(13.22,-.82),(13.28,-1.2),(13.02,-1.7),(13.02,-3.36),(13.2,-3.88),(13.85,-4.05),(14.05,-4.5),(14.05,-6.25),(13.75,-6.8),(5.4,-6.85)]
FW=[(5.4,-6.85),(5.1,-6.72),(4.92,-6.5),(4.86,-6.2),(4.86,-5.5),(4.95,-5.3),(4.95,-4.5),(4.5,-3.7),(4.1,-3.35),(4.1,-4.45),(1.62,-4.45),(1.62,-3.1),(1.42,-3.1),(1.42,-4.6),(1.42,-5.6),(1.2,-6.2),(.8,-6.42)]
def sym(h,extra=()):h=list(h)+list(extra);return h+[(-a,b) for a,b in h[::-1] if a>1e-6]
def soc(i,g):u,v,a,*_=SOCK[i];return g.rotate((0,0,a)).translate((u,v,0))
def film():
    f=pol(FILM[:1]+FILM[1:]+FW[1:]+[(-a,b) for a,b in (FILM+FW[1:])[::-1]]);return f
BULBS=[(147,404),(486,275),(718,274),(889,371),(1067,402),(571,456),(627,456),(574,517),(628,517),(299,556),(356,556),(851,558),(906,558)]
BIG=[(197,475),(493,345),(725,345),(1015,478)]
MOV=[(299,430),(299,464),(432,430),(432,464),(769,430),(769,466),(905,430),(905,466)]
LUG=[(64,551),(115,606),(171,551),(543,355),(601,300),(657,355),(898,619),(938,619),(980,619),(1020,619),(1042,555),(1096,614),(1146,554)]
PINS=[(92,403),(322,229),(456,230),(366,447),(113,550),(46,623),(312,625),(684,241),(882,228),(929,369),(837,446),(1114,403),(1102,556),(1158,628),(511,487),(690,487),(568,568),(577,610)]
BLOB=[(500,230),(561,302),(570,332),(572,350),(606,355),(606,371),(577,394),(577,408),(657,284),(643,314),(637,332),(659,329),(658,381),(658,397),(666,414),(666,431),(764,241),(799,239),(742,293),(778,271),(774,313),(828,327),(776,377),(791,377),(836,366),(852,367),(842,385),(507,386),(688,383),(510,461),(247,549),(247,608),(688,460),(859,482),(860,525),(949,525),(949,583)]
def caseg():
    f=polar(grow(PF,-.22));q=[(a,b) for a,b in f];bk=sym(BACK[1:-1])
    front=ex(CS.hull_points([(float(a),float(b)) for a,b in q]),-.6,-.1);back=ex(pol(bk),SOCKN+.05,SOCKN+.25)
    core=csg.hull(front,back);notch=[]
    # the flanks step in behind the front frame, as seen from behind
    sh=pol([(12.2,.0),(12.95,.0),(13.75,-1.15),(14.6,-2.55),(15.1,-3.85),(15.15,-4.9),(14.72,-6.0),(14.0,-6.8),(12.2,-6.95)]);shelf=ex(sh,-3.3,-1.0);g=[core]
    for s in(1,-1):
        S=shelf if s==1 else mirr(shelf);g.append(S);d=lambda q_:q_ if s==1 else mirr(q_)
        g.append(d(bx(12.4,13.7,-1.35,-1.25,-3.42,-3.2)));g.append(d(ex(stroke([(12.3,-.07),(12.9,-.07),(13.67,-1.17),(14.52,-2.57),(15.02,-3.87),(15.07,-4.9),(14.65,-5.97)],.1),-3.5,-3.2)))
        # upper ear: plate, screw boss, ribs
        ear=rbox(2.3,2.0,.35,-1.95,-1.65,12.72,1.2)+rod((13,1.2,-2.05),(13,1.2,-1.6),.52,28)
        ear=ear+ex(stroke([(11.9,2.12),(13.45,2.12),(13.79,1.8),(13.79,.6),(13.5,.26),(12.2,.26)],.12),-2.35,-1.75)+bx(11.6,12.45,1.15,1.25,-2.3,-1.8)+bx(12.95,13.05,1.72,2.1,-2.3,-1.8)+bx(13.5,13.8,1.15,1.25,-2.3,-1.8)
        g.append(d(ear-rod((13,1.2,-3),(13,1.2,0),.26,24)))
        # lower bracket
        br=ex(pol([(5.55,-6.95),(9.75,-6.95),(9.75,-9.15),(9.6,-9.3),(5.75,-9.3),(5.6,-9.15)]),-.65,-.4)+rod((6.9,-8.3,-.72),(6.9,-8.3,-.5),.5,28)+csg.hull(bx(7.85,7.97,-9.2,-9.1,-.7,-.6),bx(7.85,7.97,-7.1,-7.0,-2.3,-.6))
        br=br+csg.hull(bx(5.55,5.7,-7.6,-7.0,-.8,-.5),bx(5.55,5.7,-7.05,-7.0,-1.6,-.5))+csg.hull(bx(9.6,9.75,-7.6,-7.0,-.8,-.5),bx(9.6,9.75,-7.05,-7.0,-1.6,-.5))
        br=br-rod((6.9,-8.3,-3),(6.9,-8.3,1),.27,28)
        br=br-(ex(pol(rrect(.62,.46,.2)),-3,1).translate((8.95,-8.3,0)) if s==-1 else rod((8.95,-8.3,-3),(8.95,-8.3,1),.2,24));g.append(d(br))
    # ledge under the front, with its ribs
    g.append(bx(-14.0,14.0,-7.42,-6.9,-.95,-.14)-union([bx(x-.55,x+.55,-7.6,-7.2,-.7,-.3) for x in(-11.4,-4.6,-2.9,3.4,5.0,11.4)])-union([bx(x-w/2,x+w/2,-7.6,-7.26,-.3,.2) for x,w in((-12.0,1.75),(1.0,1.9),(12.0,1.75))]))
    g+=[bx(x-.05,x+.05,-7.4,-6.8,-1.7,-.9) for x in(-13.4,-10.6,10.6,13.4,-4.9,4.9)]
    # roof: two pads, three small tabs, two slots, ribs on the flanks
    slope=math.degrees(math.atan2(6.75-4.2,5.0))
    def roof(x,w,a,b,h):   # block that lies on the sloping roof, a..b measured from the back edge
        y=lambda n:4.2+(n-SOCKN)*.505;return csg.hull(bx(x-w/2,x+w/2,y(a)-.5,y(a)+h,a-.02,a),bx(x-w/2,x+w/2,y(b)-.6,y(b)+h*.6,b-.02,b))
    for s in(-1,1):g.append(roof(s*3.55,2.1,-5.35,-4.2,.2));
    for x in(-1.55,0,1.55):g.append(roof(x,.7,-5.44,-4.95,.16))
    g=union(g);c=[roof(s*6.0,.95,-3.9,-3.5,.5)-M() if 0 else bx(s*6.0-.48,s*6.0+.48,4.55,6.2,-4.1,-3.7) for s in(-1,1)]
    for i,(u,v,a,L,n_) in enumerate(SOCK):c.append(soc(i,bx(-L/2-.02,L/2+.02,-.6,.6,-8,-4.05)))
    for p in BULBS:c.append(rod((*bp(*p),-8),(*bp(*p),-5.0),.5,24))
    for p in BIG:c.append(rod((*bp(*p),-8),(*bp(*p),-5.0),.9,28))
    g=cut(g,c)
    # raised white block at the bottom middle with the two ribbon clamps
    blk=[]
    for s in(-1,1):
        d=lambda q_:q_ if s==1 else mirr(q_);x0,x1=1.62,4.72
        b=bx(1.55,4.75,-7.0,-5.62,-5.7,-5.2)+bx(4.2,4.9,-5.7,-3.65,-5.55,-5.2)+bx(1.55,4.75,-5.62,-5.4,-5.62,-5.2)
        b=b-bx(2.95,3.45,-6.0,-5.8,-6,-5.5)-bx(3.0,3.4,-6.68,-6.36,-6,-5.45)-bx(2.68,2.74,-6.98,-6.35,-6,-5.5)-bx(3.66,3.72,-6.98,-6.35,-6,-5.5)-bx(1.9,2.1,-7.1,-6.8,-6,-5.6)-bx(4.3,4.5,-7.1,-6.8,-6,-5.6)
        b=b+bx(3.05,3.35,-6.62,-6.46,-5.62,-5.3)+bx(1.62,1.74,-4.45,-3.2,-5.72,-5.2);blk.append(d(b))
    blk.append(bx(-1.6,1.6,-7.0,-6.5,-5.7,-5.2));g=union([g,*blk])
    pins=[rev([(0,-.2),(.15,-.2),(.15,.16),(.1,.22),(0,.23)],(*bp(*p),SOCKN-.0),(0,0,-1),8) for p in PINS];pins=[q for q in pins]
    return make('cluster_old_case',union([g,*pins]),'cl_white',28)
# ------------------------------------------------------------------ printed plate
TW=1024
def tracks():
    """atlas: upper half = u<0, lower half = u>0 (seen from behind, u runs to the left)"""
    S=2;w,h=TW*S*2,TW//2*S;U0,U1,V0,V1=14.4,-14.4,4.3,-7.0;X=lambda p:((p[0]-U0)/(U1-U0)*w,(p[1]-V0)/(V1-V0)*h);kx=w/28.8;ky=h/11.3
    im=Image.new('RGB',(w,h),(24,96,184));d=ImageDraw.Draw(im);DK=(20,58,104);FL=(30,66,88);CU=(200,134,92)
    B=lambda ps:[bp(*q) for q in ps]
    def poly_(ps):d.polygon([X(q) for q in B(ps)],fill=FL,outline=DK)
    def line_(ps,wd=.075,c=DK):
        q=[(x,y) for x,y in ps]
        for a,b in zip(q,q[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1;nx,ny=-dy/l*wd/2,dx/l*wd/2;d.polygon([X((a[0]+nx,a[1]+ny)),X((b[0]+nx,b[1]+ny)),X((b[0]-nx,b[1]-ny)),X((a[0]-nx,a[1]-ny))],fill=c)
        for a in q:x,y=X(a);d.ellipse([x-wd/2*kx,y-wd/2*ky,x+wd/2*kx,y+wd/2*ky],fill=c)
    def bundle(ps,n,pitch=.17,wd=.085):
        q=[V((x,y,0)) for x,y in B(ps)];s=spline(q,.18) if len(q)>2 else q
        for i in range(n):
            o=(i-(n-1)/2)*pitch;r=[]
            for j,p in enumerate(s):
                t=(s[min(j+1,len(s)-1)]-s[max(j-1,0)]).normalized();r.append((p.x-t.y*o,p.y+t.x*o))
            line_(r,wd)
    for ps in([(286,246),(318,214),(495,214),(498,226),(425,265),(395,240),(350,235)],[(275,370),(400,300),(438,300),(425,330),(330,372),(280,378)],[(155,352),(175,340),(186,370),(170,368)],[(38,575),(85,634),(38,634)],[(825,218),(870,212),(925,255),(840,232)],[(1025,352),(1040,340),(1056,358),(1048,370),(1028,368)],[(900,508),(935,496),(938,512)],[(958,462),(985,508),(958,516)],[(1035,590),(1095,560),(1110,580),(1075,602),(1030,606)],[(1038,640),(1050,626),(1100,630),(1095,640)],[(310,420),(345,402),(320,436)]):poly_(ps)
    for ps,n,pt in(
        ([(225, 368), (190, 402), (146, 440), (130, 490), (134, 550), (160, 582), (205, 578), (250, 540), (285, 502), (335, 478), (395, 474), (440, 490), (476, 512)],5,0.14),
        ([(392, 650), (402, 600), (402, 550), (385, 520), (340, 510), (290, 520), (262, 560), (215, 600), (165, 606), (118, 578), (92, 540), (96, 480), (92, 430), (118, 360), (170, 312), (240, 262), (320, 238), (385, 234), (410, 262), (398, 284)],3,0.17),
        ([(985, 368), (1020, 402), (1066, 440), (1082, 490), (1078, 550), (1040, 585), (985, 575), (950, 540), (915, 505), (865, 480), (805, 474), (765, 490), (728, 512)],5,0.14),
        ([(814, 650), (806, 600), (808, 545), (835, 512), (880, 512), (925, 520), (955, 560), (1000, 600), (1060, 600), (1098, 570), (1112, 530), (1110, 480), (1114, 430), (1090, 360), (1040, 312), (970, 268), (890, 238), (825, 232), (806, 262), (812, 284)],3,0.17),
        ([(322, 326), (316, 352), (350, 384), (400, 376), (455, 385), (500, 402), (540, 414), (574, 440)],6,0.15),
        ([(850, 312), (845, 345), (800, 390), (745, 400), (700, 405), (660, 420), (630, 440)],5,0.15),
        ([(884, 326), (889, 371)],3,0.16),
        ([(600, 262), (608, 330), (604, 380), (596, 420), (600, 440)],4,0.13),
        ([(500, 200), (503, 240), (525, 262), (552, 264)],4,0.13),
        ([(706, 200), (702, 240), (680, 262), (652, 264)],4,0.13),
        ([(486, 512), (478, 470), (455, 440), (432, 430)],2,0.2),
        ([(720, 512), (728, 470), (750, 440), (769, 430)],2,0.2),
        ([(58, 551), (85, 595), (125, 622), (200, 618), (247, 608)],1,0.2),
        ([(171, 551), (205, 535), (247, 549)],1,0.2),
        ([(1160, 554), (1135, 590), (1101, 614)],1,0.2),
        ([(299, 464), (275, 490), (240, 505)],2,0.2),
        ([(905, 466), (935, 485), (985, 500)],2,0.2),
        ):bundle(ps,n,pt)
    for i,(p0,p1) in enumerate([((486,275),(500,230)),((718,274),(684,300)),((889,371),(870,320)),((147,404),(230,360)),((1067,402),(1000,370)),((571,456),(577,408)),((627,456),(640,400)),((1042,555),(1101,614)),((898,619),(906,558)),((980,619),(949,583))]):bundle([p0,p1],1)
    # ribbon tails into the clamps, bright conductors
    for s in(-1,1):
        for i in range(15):x=s*(1.85+i*.18);line_([(x*.93+s*.1,-3.6),(x,-4.0),(x,-4.7)],.075,(150,170,196))
    def ringo(p,r,c,ri=0):
        x,y=X(bp(*p));d.ellipse([x-r*kx,y-r*ky,x+r*kx,y+r*ky],fill=c)
        if ri:d.ellipse([x-ri*kx,y-ri*ky,x+ri*kx,y+ri*ky],fill=(30,30,32))
    for p in BULBS+[(600,587)]:ringo(p,.66,(16,48,88));ringo(p,.61,(226,206,186));ringo(p,.555,CU)
    for p in BIG:ringo(p,1.06,(16,48,88));ringo(p,1.02,(226,206,186));ringo(p,.96,CU)
    for p in MOV+LUG:ringo(p,.44,(222,222,214));ringo(p,.37,CU)
    for p in BLOB:ringo(p,.27,(24,84,84))
    for p in PINS:ringo(p,.24,(18,46,82))
    for p in[(366,407),(366,488),(837,407),(837,489),(715,416)]:ringo(p,.12,(230,232,228));ringo(p,.07,(26,34,44))
    for a,b in(((509,395),(509,450)),((247,556),(247,602)),((859,474),(859,518)),((949,533),(949,576)),((585,340),(618,310)),((690,395),(690,430))):
        for t in np.linspace(0,1,9):ringo((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),.03,(220,232,240))
    f=lambda s:ImageFont.truetype(IN+'Inter-SemiBold.otf',s)
    def lab(s,p,cm,flip=True):
        q=Image.new('L',(900,200),0);ImageDraw.Draw(q).text((20,20),s,fill=255,font=f(120));q=q.crop(q.getbbox());q=q.resize((max(1,int(q.width/88*cm*kx)),max(1,int(q.height/88*cm*ky))),3)
        if flip:q=q.rotate(180)
        x,y=X(bp(*p));im.paste((226,234,240),(int(x-q.width/2),int(y-q.height/2)),q)
    for s,p in(('GND',(178,524)),('IGN',(72,576)),('T',(136,603)),('OIL',(575,293)),('GND',(541,379)),('IGN',(684,366)),('SIN-',(335,421)),('COS-',(262,470)),('COS+',(394,438)),('SIN+',(392,456)),('SIN-',(806,436)),('COS-',(803,463)),('COS+',(858,428)),('SIN+',(866,451)),('GND',(875,602)),('IGN',(945,599)),('IGN',(1064,576)),('GND',(1118,570)),('F',(1114,632)),('a',(398,307)),('p',(211,381)),('a',(673,269)),('p',(803,306)),('a',(998,377))):lab(s,p,.24)
    lab('14',(279,618),.8);lab('METER',(168,632),.26);lab('769929-590',(297,596),.27)
    x,y=X(bp(1131,610));d.rectangle([x-.42*kx,y-.95*ky,x+.42*kx,y+.95*ky],fill=(232,226,200));q=Image.new('L',(400,200),0);ImageDraw.Draw(q).text((10,10),'-765',fill=255,font=f(130));q=q.crop(q.getbbox()).resize((int(1.6*ky),int(.55*kx))).rotate(-90,expand=True);im.paste((24,24,24),(int(x-q.width/2),int(y-q.height/2)),q)
    a=im.crop((0,0,w//2,h));b=im.crop((w//2,0,w,h));at_=Image.new('RGB',(w//2,2*h));at_.paste(a,(0,0));at_.paste(b,(0,h));at_.resize((TW,TW),Image.LANCZOS).save(W+'/cl_tracks.png')
def film_obj():
    """the blue plate with its picture"""
    f=film()
    for i,(u,v,a,L,_) in enumerate(SOCK):f=f-pol(rrect(L+.06,1.24,.05,2)).rotate(a).translate((u,v))
    for p in BULBS+[(600,587)]:f=f-circ(*bp(*p),.45,20)
    for p in BIG:f=f-circ(*bp(*p),.8,24)
    out=[]
    for s in(0,1):
        half=f^pol([(0,-9),(20,-9),(20,9),(0,9)] if s==0 else [(-20,-9),(0,-9),(0,9),(-20,9)]);g=ex(half,SOCKN,SOCKN+.05);o=csg.make('f',g,'cl_film',bpy.context.scene.collection,MATS,30);uv=o.data.uv_layers[0]
        for lp in o.data.loops:
            q=o.data.vertices[lp.vertex_index].co;x=(14.4-q.x)/28.8;y=(4.3-q.y)/11.3;x=2*x-s;uv.data[lp.index].uv=(min(.999,max(.001,x)),1-(y/2+s/2))
        out.append(o)
    return out
def circuit():
    mat('cl_film',(24,96,184),.34,0,tex=W+'/cl_tracks.png',coat=.35);P=film_obj();g=[];Z=SOCKN;back=lambda q:q
    dn=(0,0,-1)
    for p in BULBS+[(600,587)]:
        x,y=bp(*p);c='cl_purple' if p==(600,587) else 'cl_black';a=random.uniform(-4,4);g.append(paint(rev([(0,-.35),(.44,-.35),(.44,.05),(.4,.09),(0,.09)],(x,y,Z),dn,14),c))
        k=rbox(.56,.84,.07,0,-.52,b=.05,n=2).rotate((0,0,a))+rbox(.3,.98,.03,0,-.2,n=1).rotate((0,0,a));k=k-bx(-.17,.17,-.02,.02,-.6,-.45).rotate((0,0,a));g.append(paint(k.translate((x,y,Z)),c))
    for p in BIG:
        x,y=bp(*p);g.append(paint(rev([(0,-.35),(.79,-.35),(.79,.06),(.74,.1),(0,.1)],(x,y,Z),dn,28),'cl_bulbgrey'));g.append(paint((rbox(1.3,.74,.1,0,-.62,b=.1,n=3)+rbox(.32,1.72,.04,0,-.17,n=1)).translate((x,y,Z)),'cl_bulbgrey'))
    for i,p in enumerate(MOV+LUG):x,y=bp(*p);g.append(paint(pan(0,0,0,.2,.17,'cl_screwst',i*37%90,.29,10).rotate((0,180,0)).translate((x,y,Z)),'cl_screwst'))
    for p in((388,599),(818,599)):x,y=bp(*p);g.append(pan(0,0,0,.2,.2,'cl_blkscrew',35,.24,14).rotate((0,180,0)).translate((x,y,Z)))
    for p in BLOB:x,y=bp(*p);g.append(paint(rev([(0,-.02),(.17,-.02),(.15,.07),(0,.13)],(x,y,Z),dn,7),'cl_solder'))
    for i,(u,v,a,L,n) in enumerate(SOCK):
        t=.1;b=bx(-L/2,L/2,-.59,.59,-5.72,-4.1)-bx(-L/2+t,L/2-t,-.36,.49,-6,-4.25)-bx(-.42,.42,.4,.56,-6,-4.6)-bx(-L/2+t,L/2-t,-.7,-.3,-6,-5.46);b=paint(b,'cl_white');pt=(L-.5)/n
        g.append(soc(i,b))
        for j in range(n):
            x=(j-(n-1)/2)*pt;g.append(soc(i,paint(bx(x-pt*.3,x+pt*.3,-.585,-.34,-5.485,-4.6),'cl_copper')))
    for s in(-1,1):
        q=bx(1.75,4.65,-5.42,-4.62,-5.86,-5.3)-bx(1.87,4.53,-5.1,-4.74,-6,-5.74)-bx(1.87,3.1,-5.32,-5.18,-6,-5.78)-bx(3.3,4.53,-5.32,-5.18,-6,-5.78)-bx(2.8,3.6,-5.5,-5.4,-6,-5.7);q=q+bx(3.16,3.24,-5.12,-4.72,-5.8,-5.5);q=q+bx(2.0,2.4,-4.75,-4.0,-5.47,-5.36);g.append(paint(q if s==1 else mirr(q),'cl_black'))
    P.append(make('c',union(g),'cl_black',32));return join('cluster_old_circuit',P)
# ------------------------------------------------------------------ mounting screws
def cscrew():
    """Phillips screw with washer face, seat at 0, head towards +n"""
    hd=rev([(0,-.02),(.44,-.02),(.44,.07),(.39,.1),(.31,.11),(.3,.24),(.25,.33),(.13,.38),(0,.385)],(0,0,0),N3,22)-phillips(.36,.32,.24,15)
    sh=[(0,.05),(.19,.05),(.19,-.32)];z=-.32
    while z>-1.35:sh+=[(.235,z-.08),(.19,z-.16)];z-=.16
    sh+=[(.17,-1.52),(.07,-1.75),(0,-1.76)];return paint(hd+rev(sh[::-1],(0,0,0),N3,10),'cl_screwst')
# ------------------------------------------------------------------ plugs and loom
TR=[(-11,-9.604,-9.60),(-11,-8.2,-9.58),(-11,-6.8,-9.5),(-10.9,-4.8,-9.4),(-10.3,-3.4,-9.15),(-9.0,-2.6,-8.9),(-7,-2.0,-8.85),(-3.5,-1.75,-8.85),(0,-1.75,-8.85),(3.5,-1.75,-8.85),(7,-2.0,-8.85),(9.0,-2.6,-8.9),(10.3,-3.4,-9.15),(10.9,-4.8,-9.4),(11,-6.8,-9.5),(11,-8.2,-9.58),(11,-9.604,-9.60)]
BR=[((-4.6,-1.80,-8.85),(-.35,-1.0,-.35)),((.9,-1.75,-8.85),(-.35,-1,-.45)),((4.6,-1.80,-8.85),(.35,-1.0,-.35))]
def slim(n,ps,r,mt,seg=6,step=.45):
    p=spline([V(q) for q in ps],step);return tube(n,p,r,mt,seg,raw=True,cap=False)
PLUGD=.78                                                                           # how far a plug stands out of the socket frame
def plug(i):
    u,v,a,L,n=SOCK[i];mt='cl_plugk' if i==2 else 'cl_plugw';l=L-.26;pt=(L-.5)/n;zb=-5.72-PLUGD
    b=rbox(l,.80,.05,-4.45,zb+.0,0,.06,.04,2)                                        # body, sits in the pocket with .02 to .05 play
    b=b+rbox(L-.02,1.12,.06,-5.75,zb+.3,0,.0,.05,2)
    b=b-csg.hull(bx(-L,L,-1.2,-.12,zb-.5,zb+.12),bx(-L,L,-1.2,-.5,zb-.5,zb+.42))     # stepped wire side
    b=b+bx(-L/2+.01,-L/2+.13,-.5,.4,zb+.02,-5.8)+bx(L/2-.13,L/2-.01,-.5,.4,zb+.02,-5.8)
    c=[bx((j-(n-1)/2)*pt-pt*.36,(j-(n-1)/2)*pt+pt*.36,-.44,-.17,zb-.2,zb+.75) for j in range(n)];b=cut(b,c)
    lat=[bx(-.40,.40,.44,.50,-5.8,-4.75),rbox(.78,.32,.05,zb+.1,zb-.17,0,.33,.04,2),bx(-.39,.39,.45,.62,zb-.1,-5.75),bx(-.56,-.48,.1,.58,zb-.07,zb+.3),bx(.48,.56,.1,.58,zb-.07,zb+.3),csg.hull(bx(-.3,.3,.48,.5,-5.2,-5.18),bx(-.3,.3,.48,.55,-5.05,-5.03))]
    ln=[bx(-L/2+.25,-.62,.2,.24,zb-.025,zb+.1),bx(.62,L/2-.25,.2,.24,zb-.025,zb+.1)]
    g=paint(union([b,*lat,*ln]),mt);P=[make('p',soc(i,g),mt)]
    R=Matrix.Translation((u,v,0))@Matrix.Rotation(rad(a),4,'Z');jp=V(BR[i][0]);col_=[list(WC)[(j*5+i*3)%len(WC)] for j in range(n)]
    side={0:.45,1:.12,2:-.45}[i];mid=V({0:(-7.6,-.5,-9.0),1:(-.5,1.1,-9.5),2:(7.6,-.5,-9.0)}[i]);nk=V({0:(-6.6,-1.45,-10.1),1:(.45,-.5,-9.95),2:(6.6,-1.45,-10.1)}[i]);t=(nk-mid).normalized();x,y,_=frame(t);k=[]
    for j in range(n):
        s=(j-(n-1)/2)*pt;p0=R@V((s,-.30,zb+.55));p1=R@V((s,-.32,zb-.02));p2=R@V((s*.86,-.55,zb-.55-.25*random.random()));rr=.07*math.sqrt(j+.4)*1.15;an=j*2.39996;o=x*rr*math.cos(an)+y*rr*math.sin(an)
        p3=mid.lerp(p2,.33)+o*1.8+V((0,0,-.35));k.append(slim('w',[p0,p1,p2,p3,mid+o,nk+o*.9],.068,'cl_w'+col_[j],6))
    P+=k;r0=.07*math.sqrt(n)*1.15+.09
    tp=spline([mid.lerp(nk,.35),nk,nk.lerp(jp,.55)+V((0,0,-.1)),jp],.24);P.append(tube('t',tp,lambda s,Lk:r0*(1+.035*math.sin(s*14))*(.93 if s<.02 else 1),'cl_tape',14,raw=True))
    Lp=sum((q-p).length for p,q in zip(tp,tp[1:]))+(mid-R@V((0,-.3,zb))).length*1.12;far=((R@V((0,-.3,zb+2)))-jp).length;SL.append((i+1,round(Lp,2),round(far,2)))
    J[f'cluster_plug_{i+1}']=dict(p=[u,v,SOCKN-.32],d=[0,0,1],size=L,a=f'cluster_plug_{i+1}',b='cluster_old_circuit');J[f'cluster_plug_{i+1}_bundle']=dict(p=list(jp),d=[round(c,3) for c in (jp-nk).normalized()],size=round(2*r0,2),a=f'cluster_plug_{i+1}',b='cluster_harness')
    return join(f'cluster_plug_{i+1}',P)
SL=[]
def harness():
    P=[];s=spline([V(p) for p in TR],.62);d=[0]
    for a,b in zip(s,s[1:]):d.append(d[-1]+(b-a).length)
    T_=[(s[min(i+1,len(s)-1)]-s[max(i-1,0)]).normalized() for i in range(len(s))];n=9;up=V((0,0,1));cc=['or','gn','gy','ye','br','rd','wh','bu','pu']
    for j in range(n):
        q=[]
        for i,p in enumerate(s):
            x=T_[i].cross(up).normalized();y=x.cross(T_[i]);a=2*math.pi*j/n+d[i]*.16;q.append(p+(x*math.cos(a)+y*math.sin(a))*.33)
        P.append(tube('w',q,.125,'cl_w'+cc[j],5,raw=True,cap=False))
    tot=d[-1]
    def wrap(a,b,r=.53):
        i0=[i for i in range(len(s)) if a<=d[i]<=b];q=spline([s[i] for i in i0[::2]]+([s[i0[-1]]] if len(i0)%2==0 else []),.3);P.append(tube('t',q,lambda z,L:r*(1+.03*math.sin(z*7))*(1 if .05<z<L-.05 else .86),'cl_tape',14,raw=True))
    near=lambda p:d[min(range(len(s)),key=lambda i:(s[i]-V(p)).length)]
    wrap(0,near((-11,-6.8,-9.5)));wrap(near((-10.3,-3.4,-9.15)),near((-4.7,-1.8,-8.9)));wrap(near((-.7,-1.75,-8.9)),near((2.4,-1.75,-8.9)));wrap(near((4.7,-1.8,-8.9)),near((10.3,-3.4,-9.15)));wrap(near((11,-6.8,-9.5)),tot)
    for (p,_) in BR:                                                                 # collar where the branch goes in
        i=min(range(len(s)),key=lambda i:(s[i]-V(p)).length);P.append(tube('t',[s[i]+T_[i]*(-.55+k*.22) for k in range(6)],lambda z,L:.62*(1 if .06<z<L-.06 else .9),'cl_tape',14,raw=True))
    for sgn in(-1,1):
        x=sgn*11;b=rbox(1.9,1.9,.18,-9.95,-8.3,0,0,.08,4)-bx(-1.2,1.2,-.02,.02,-8.42,-8.0)-bx(-.99,-.9,-1.2,1.2,-9.2,-9.14)-bx(.9,.99,-1.2,1.2,-9.2,-9.14);b=b+rbox(1.1,.5,.08,-8.35,-8.12,0,-.45,.05,3)
        b=b+rod((0,.8,-9.0),(0,1.12,-9.0),.66,24)                                   # collar round the loom
        tab=rbox(1.5,1.3,.25,-9.95,-9.72,0,-1.45,.04,4)+csg.hull(bx(-.06,.06,-1.3,-.8,-9.75,-9.7),bx(-.06,.06,-.95,-.8,-9.0,-8.98));pg=rev([(0,-9.7),(.2,-9.7),(.2,-10.3),(.32,-10.42),(.14,-10.95),(0,-10.98)][::-1],(0,0,0),N3,14).translate((0,-1.62,0))
        hd=rev([(0,-9.75),(.36,-9.75),(.36,-9.64),(.3,-9.58),(0,-9.57)],(0,-1.62,0),N3,18);P.append(make('k',paint(union([b,tab,pg,hd]),'cl_plugk').translate((x,-10.004,-.60)),'cl_plugk'))
        J['cluster_harness_clip_'+('left' if sgn<0 else 'right')]=dict(p=[x,-10.004,-10.55],d=[0,0,-1],size=1.9,a='cluster_harness',b='dash');J['cluster_harness_clip_pin_'+('left' if sgn<0 else 'right')]=dict(p=[x,-11.624,-10.55],d=[0,0,-1],size=.4,a='cluster_harness',b='dash')
    return join('cluster_harness',P)
# ------------------------------------------------------------------ all together
def twin(o,name):q=bpy.data.objects.new(name,o.data);bpy.context.scene.collection.objects.link(q);return q
def place(o,p=(0,0,0),local=False):
    """data stays about the origin of the part; origin at local point p"""
    R=CL.to_3x3().to_4x4()
    if not o.get('done'):o.data.transform(R@Matrix.Translation(-V(p)) if not local else R)
    o.location=CL@V(p);OUT.append(o)
def main():
    tracks();t={}
    for w in('old','new'):
        for f in(faces,plate):place(f(w))
        for o,p in needles(w):place(o,p)
    for k in LIGHT:o,p=light(k);place(o,p);q=twin(o,'cluster_new_light_'+k);q.location=o.location;OUT.append(q)
    for n,f in(('case',caseg),('circuit',circuit),('odometer',odometer),('glass',glass)):
        o=f();o.name='cluster_old_'+n;place(o);q=twin(o,'cluster_new_'+n);q.location=o.location;OUT.append(q)
    sc=make('cluster_screw_1',cscrew(),'cl_screwst',38);place(sc,SEAT[1],True)
    for i in(2,3,4):q=twin(sc,f'cluster_screw_{i}');q.location=CL@V(SEAT[i]);OUT.append(q)
    for i in range(1,5):J[f'cluster_screw_{i}']=dict(p=list(SEAT[i]),d=[0,0,1],size=.88,a=f'cluster_screw_{i}',b='cluster_old_case')
    for i in range(3):place(plug(i),(SOCK[i][0],SOCK[i][1],SOCKN-.32));u,v,a,L,n=SOCK[i];J[f'cluster_socket_{i+1}']=dict(p=[u,v,SOCKN-.32],d=[0,0,-1],size=L,pins=n,slope=a,a='cluster_old_circuit',b=f'cluster_plug_{i+1}')
    place(harness(),(0,-1.75,-8.85));bpy.context.view_layer.update()
    for o in OUT:
        if not o.data.uv_layers:cubeuv(o)
        while len(o.data.uv_layers)>1:o.data.uv_layers.remove(o.data.uv_layers[-1])
        o.data.uv_layers[0].name='UVMap'
    json.dump(J,open(WORK+'/cl_unit_joints.json','w'),indent=1);bpy.data.libraries.write(WORK+'/cl_unit.blend',set(OUT),fake_user=True)
    tot=0
    for o in OUT:
        n=sum(len(p.vertices)-2 for p in o.data.polygons);tot+=n;print(f'{o.name:28s}{n:7d} {o.data.users} {",".join(x.name for x in o.data.materials)[:120]}')
    print('TOTAL',tot,'SLACK (plug, wire length, distance when pulled 2 cm)',SL)
if __name__=='__main__':main()
