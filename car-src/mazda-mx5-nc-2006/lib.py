"""Shapes that the parts of the car are made of. App units: 1 = 10 cm, x to the car's left, y up, z forward."""
import sys, math, json, os
sys.path[:0]=[os.environ.get('TOOLS','car-src/tools')]
import model as m
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
M=m.material
paint=M('paint',(.40,.41,.42),.7,.3); dark=M('dark',(.018,.018,.02),0,.8); black=M('black_plastic',(.02,.0205,.022),0,.55); chrome=M('chrome',(.75,.76,.78),1,.12)
alloy=M('alloy',(.62,.64,.66),.8,.3); steel=M('steel',(.42,.42,.43),.9,.35); cast=M('cast',(.09,.09,.095),.4,.6); metal=M('bare_metal',(.42,.43,.44),.75,.42); rubber=M('rubber',(.028,.028,.03),0,.75)
GROUP={}; NOW=[None]
def part(o):
    GROUP.setdefault(NOW[0],[]).append(o.name); return o
def smooth(o,a=35):
    with bpy.context.temp_override(active_object=o,object=o,selected_objects=[o],selected_editable_objects=[o]): bpy.ops.object.shade_smooth_by_angle(angle=math.radians(a))
    return o
def mesh(verts,faces,mat,a=35): return smooth(m.add('k',[m.at(*p) for p in verts],faces,mat),a)
def loft(rings,mat,cap=True,a=35,closed=True):
    n=len(rings[0]); k=n if closed else n-1
    f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rings)-1) for j in range(k)]
    if cap and closed: f+=[tuple(range(n)),tuple(range((len(rings)-1)*n,len(rings)*n))]
    return mesh([p for r in rings for p in r],f,mat,a)
def join(name,parts):
    """Several shapes become one object with a name of its own."""
    parts=[p for p in parts if p is not None]
    with bpy.context.temp_override(active_object=parts[0],object=parts[0],selected_objects=parts,selected_editable_objects=parts): bpy.ops.object.join()
    parts[0].name=parts[0].data.name=name; return part(parts[0])
T=lambda n:np.linspace(0,2*math.pi,n,endpoint=False)
def through(p,per=6):
    """A smooth line through points."""
    q=np.array(p,float); q=np.vstack([2*q[0]-q[1],q,2*q[-1]-q[-2]]); t=np.arange(per)[:,None]/per
    return np.concatenate([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(q,q[1:],q[2:],q[3:])]+[q[-2:-1]])
def tube(p,r,mat,n=12,per=6,ribs=0,line=False):
    """A hose, pipe or cable through points. ribs: how much a corrugated one is waved."""
    p=np.array(p,float) if line else through(p,per)
    if ribs:
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; s=np.arange(0,L[-1],r*.32); p=np.stack([np.interp(s,L,p[:,i]) for i in range(3)],1)
    side=None; rings=[]
    for i in range(len(p)):
        d=p[min(i+1,len(p)-1)]-p[max(i-1,0)]; d=d/np.linalg.norm(d); a=np.cross(d,(0,0,1) if abs(d[2])<.8 else (1,0,0)) if side is None else side-d*(side@d)
        side=a/np.linalg.norm(a); b=np.cross(d,side); k=r*(1-ribs*(i%2)); rings.append([tuple(p[i]+k*(side*math.cos(t)+b*math.sin(t))) for t in T(n)])
    return loft(rings,mat,a=60 if ribs else 35)
def axis(d):
    d=np.array(d,float); d/=np.linalg.norm(d); a=np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0)); a/=np.linalg.norm(a); return d,a,np.cross(d,a)
def lathe(c,d,prof,mat,n=32,cap=True,a=35):
    """A round part around the axis d from the point c: (how far along, radius) for each step of its outline."""
    d,u,v=axis(d); c=np.array(c,float); return loft([[tuple(c+d*s+r*(u*math.cos(t)+v*math.sin(t))) for t in T(n)] for s,r in prof],mat,cap,a)
def disc(c,d,r,h,mat,n=32,b=.03): return lathe(c,d,[(0,r),(h-b,r),(h,r-b),(h,.001)],mat,n)
def ring(c,d,r,w,mat,n=40,k=8,flat=1.):
    d,u,v=axis(d); c=np.array(c,float); R=[]
    for t in T(n):
        e=u*math.cos(t)+v*math.sin(t); R.append([tuple(c+e*(r+w*math.cos(q))+d*w*flat*math.sin(q)) for q in T(k)])
    return loft(R+[R[0]],mat,False,60)
def rounded(o,r,n=4):
    """An outline with its corners rounded by r."""
    o=[np.array(p,float) for p in o]; out=[]
    for i,p in enumerate(o):
        a,b=o[i-1]-p,o[(i+1)%len(o)]-p; k=min(r,.45*np.linalg.norm(a),.45*np.linalg.norm(b)); a,b=p+a/np.linalg.norm(a)*k,p+b/np.linalg.norm(b)*k
        out+=[tuple((1-t)**2*a+2*t*(1-t)*p+t*t*b) for t in np.linspace(0,1,n)]
    return out
def inset(o,d):
    c=np.mean(o,0); o=np.array(o); return [tuple(p-(p-c)/max(np.linalg.norm(p-c),1e-6)*d) for p in o]
def block(o,y0,y1,mat,r=.12,b=.07,top=None,foot=0):
    """A box with a drawn outline (x, z), rounded corners and a soft upper edge. top(x, z) tilts it, foot makes it narrower below."""
    o=rounded(o,r); t=top or (lambda x,z:0); q=lambda s,y,f:[(x,y+f*t(x,z),z) for x,z in s]
    return loft([q(inset(o,foot),y0,0),q(o,y1-b,1),q(inset(o,b*.35),y1-b*.3,1),q(inset(o,b),y1,1)],mat,a=50)
def box(x,y,z,mat,r=.05,b=.04): return block([(x[0],z[0]),(x[1],z[0]),(x[1],z[1]),(x[0],z[1])],y[0],y[1],mat,r,b)
def panel(c,u,v,w,h,d,mat,r=.1,b=.03):
    """A flat box that faces any way: its middle c, its sides along u and v, w by h, and d thick toward u x v."""
    c,u,v=(np.array(k,float) for k in (c,u,v)); u/=np.linalg.norm(u); v=v-u*(u@v); v/=np.linalg.norm(v); n=np.cross(u,v)
    o=rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],r,5); q=lambda s,e:[tuple(c+u*a+v*k+n*e) for a,k in s]
    return loft([q(o,0),q(o,d-b if d>0 else d+b),q(inset(o,b),d)],mat,a=50)
def sheet(rows,mat,a=40):
    n=len(rows[0]); return mesh([p for r in rows for p in r],[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n-1)],mat,a)
def clear(name,color,alpha,rough=.05):
    k=M(name,color,0,rough); k.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=alpha; k.surface_render_method='BLENDED'; k.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.22; return k
def export(path,names):
    for o in bpy.context.scene.objects: o.select_set(o.name in names)
    bpy.ops.export_scene.gltf(filepath=path,use_selection=True,export_yup=True,export_apply=True)
