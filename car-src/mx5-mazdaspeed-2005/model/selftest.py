"""Breaks good parts on purpose and expects attach.py or joints.py to notice:  python3 model/selftest.py   (45 s)
Run it after a change to one of them."""
import os,sys,subprocess,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from check import *
import bmesh,anchors
bad=0;SEAT=anchors.at('head.injector.1')
obs={o.name:o for o in load()};D=WORK+'/selftest';os.makedirs(D,exist_ok=True)
def move(o,d,sel=None):
    for v in o.data.vertices:
        if sel is None or sel(o.matrix_world@v.co):v.co+=V(d)
CASES=[('moved_away','turbocharger',lambda o:move(o,(12,0,6)),'FLOATS'),
 ('poked_in','alternator',lambda o:move(o,(-2,0,0)),'APART'),
 ('cut_in_two','oil_pan',lambda o:cut(o),'IN PIECES'),
 ('beside_hole','iat_sensor_1',lambda o:move(o,(0,.6,0)),'NO SEAT'),
 ('injector_beside_hole','fuel_distributor_fittings',lambda o:move(o,(0,.6,0),lambda p:(p-SEAT).length<6 and abs(p.y-SEAT.y)<1.6),'NO SEAT'),
 ('one_bolt_off','gearbox_bolts',lambda o:far(o),'FLOATS')]
def cut(o):
    bm=bmesh.new();bm.from_mesh(o.data);y=sum(v.co.y for v in bm.verts)/len(bm.verts);bmesh.ops.delete(bm,geom=[f for f in bm.faces if abs(f.calc_center_median().y-y)<2.5 or min(v.co.y for v in f.verts)<y<max(v.co.y for v in f.verts)],context='FACES');bm.to_mesh(o.data);bm.free()
def far(o):
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();seen={bm.verts[0]};st=[bm.verts[0]]
    while st:
        for e in st.pop().link_edges:
            for v in e.verts:
                if v not in seen:seen.add(v);st.append(v)
    for v in seen:v.co+=V((0,0,-30))
    bm.to_mesh(o.data);bm.free()
for n,p,f,_ in CASES:
    o=obs[p].copy();o.data=obs[p].data.copy();obs[p].name=p+'_x';o.name=p;f(o);bpy.data.libraries.write(f'{D}/{n}.blend',{o});bpy.data.objects.remove(o);obs[p].name=p
run=lambda n,*a:subprocess.Popen([sys.executable,ROOT+f'/model/{"joints" if n=="poked_in" else "attach"}.py','--',*a,'--json',f'{D}/{n}.json'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
J=run('poked_in','--with',D+'/poked_in.blend');A=[run(n,'--with',f'{D}/{n}.blend') for n,*_ in CASES if n!='poked_in'];[r.wait() for r in A];run('good').wait();J.wait()
def key(n):return {(x['kind'],x['joint'],x['text']) if isinstance(x,dict) else (x[0],x[1],x[3]) for x in json.load(open(f'{D}/{n}.json'))['fail']}
good={k[:2] for k in key('good')}
for n,p,_,want in CASES:
    f=[k for k in key(n) if k[:2] not in good];ok=any(k[0]==want and p in str(k) for k in f);bad+=not ok;print('ok    ' if ok else 'MISSED',n,p,'|',' ; '.join(f'{k[0]} {k[1]}' for k in f[:4]))
sys.stdout.flush();os._exit(bool(bad))
