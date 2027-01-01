"""Joins the two halves of the gauge cluster job into work/x_cluster.blend and writes anchors.json from the joint lists of both scripts.
./b.sh model/x_cluster.py      after model/cl_unit.py, model/cl_column.py and model/cl_shaft.py
late: what comes off first has the highest number (shadow baking). swap: the two clusters share one place, so each is baked without the other."""
import os,sys,json,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V;from mathutils.bvhtree import BVHTree
from place import CL,CO,cl
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));DASH,LOW,BAR='dash_upper','dash_lower','dash_crossbar'   # the dashboard belongs to the center trim job
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in('cl_unit','cl_column','cl_shaft'):
    with bpy.data.libraries.load(f'{ROOT}/work/{f}.blend') as(a,b):b.objects=a.objects
    for o in b.objects:
        if o.type=='MESH':bpy.context.scene.collection.objects.link(o)
for o in bpy.data.objects:                                  # one copy of every shared material
    for i,m in enumerate(o.data.materials):
        k=re.sub(r'\.\d{3}$','',m.name)
        if k!=m.name and k in bpy.data.materials:o.data.materials[i]=bpy.data.materials[k]
LATE={'cluster_cover_screw':8,'cluster_cover_upper':7,'cluster_hood':6,'cluster_screw':5,'cluster_plug':4,'cluster_old_glass':4,'cluster_new_glass':4,'cluster_old':3,'cluster_new':3}
for o in bpy.data.objects:
    k=max((k for k in LATE if o.name.startswith(k)),key=len,default=None)
    if k:o['late']=LATE[k]
    if o.name.startswith(('cluster_old','cluster_new')):o['swap']=o.name[8:11]
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/work/x_cluster.blend',compress=True)

R=lambda v:[round(x,3) for x in v];U=json.load(open(ROOT+'/work/cl_unit_joints.json'));C=json.load(open(ROOT+'/work/cl_column_joints.json'))
J={}
def j(i,a,b,t,p,d,size,src='estimate',**k):J['cluster.'+i]=dict(a=a,b=b,type=t,on='',at=R(p),dir=R(V(d).normalized()),size=size,src=src,**k)
turn=lambda d:CL.to_3x3()@V(d)
SEAT=1.76                                                   # screw tip behind its seat
for n in range(1,5):
    u=U[f'cluster_screw_{n}'];p=cl(*u['p'])
    j(f'screw.{n}','cluster_old_case',f'cluster_screw_{n}','face',p,turn(u['d']),u['size'],by='itself')
    j(f'boss.{n}',DASH,f'cluster_screw_{n}','thread',p-turn((0,0,1))*.5,turn(u['d']),.42,depth=SEAT-.5,by='itself')
for n in range(1,4):
    u=U[f'cluster_plug_{n}'];w=U[f'cluster_socket_{n}'];b=U[f'cluster_plug_{n}_bundle']
    j(f'plug.{n}','cluster_old_circuit',f'cluster_plug_{n}','plug',cl(*w['p']),turn(w['d']),w['size'],src='manual 3587',pins=w['pins'],by='itself')
    j(f'loom.{n}','cluster_harness',f'cluster_plug_{n}','weld',cl(*b['p']),turn(b['d']),b['size'],by='weld')
for s in('left','right'):
    u=U['cluster_harness_clip_'+s];w=U['cluster_harness_clip_pin_'+s]
    j('loom_clip.'+s,LOW,'cluster_harness','rest',cl(*u['p']),-turn(u['d']),u['size'],hole=R(cl(*w['p'])),hole_size=w['size'],by='itself')
def tree(n):
    o=bpy.data.objects[n];bpy.context.view_layer.update();v=[o.matrix_world@q.co for q in o.data.vertices];return BVHTree.FromPolygons(v,[tuple(p.vertices) for p in o.data.polygons]),v
def touch(a,b,near=lambda p:True):                           # where two parts of the unit come closest: the middle of all places within .05 of that, moved to the nearest one
    t,_=tree(a);_,v=tree(b);h=[(*t.find_nearest(p),p) for p in v if near(p)];h=[(d,p,q) for q,_,_,d,p in h];m=min(x[0] for x in h);c=[(p+q)/2 for d,p,q in h if d<m+.05];mid=sum(c,V())/len(c);return min(c,key=lambda p:(p-mid).length),m
D5=[24.1-36,30.3-36,0,41.7-36,47.9-36]               # the five dials from right to left, car x from the middle
DIAL=[-1e9]+[(a+b)/2 for a,b in zip(D5,D5[1:])]+[1e9]
IN={'circuit':('case','weld'),'plate':('case','weld'),'faces':('plate','weld'),'odometer':('plate','weld'),'glass':('plate','itself')}
for s in('old','new'):
    j(f'{s}.place',DASH,f'cluster_{s}_case','face',cl(-13,1.2,-1.76),turn((0,0,1)),2,by=[f'cluster_screw_{n}' for n in range(1,5)])
    for n,(on,by) in IN.items():
        best=min(((*touch(f'cluster_{s}_{k}',f'cluster_{s}_{n}'),k) for k in dict.fromkeys((on,'case','plate','faces','circuit')) if k!=n),key=lambda x:(x[1]>.1,x[2]!=on,x[1]) if x[1]<=.1 else (True,False,x[1]))
        print(s,n,'on',best[2],round(best[1],3));j(f'{s}.{n}',f'cluster_{s}_{best[2]}',f'cluster_{s}_{n}','weld',best[0],turn((0,0,1)),2,by=by)
        if n=='faces':                                      # five loose dials, a joint for each
            del J[f'cluster.{s}.{n}']
            for k in range(5):p,d=touch(f'cluster_{s}_{best[2]}',f'cluster_{s}_{n}',lambda p:DIAL[k]<p.x-CL.translation.x<DIAL[k+1]);j(f'{s}.{n}.{k+1}',f'cluster_{s}_{best[2]}',f'cluster_{s}_{n}','weld',p,turn((0,0,1)),2,by=by)
    for k in('tach','speed','oil','fuel','temp'):            # each needle on its axis, in the middle of its hub
        u=U[f'cluster_{s}_needle_{k}'];j(f'{s}.needle.{k}',f'cluster_{s}_faces',f'cluster_{s}_needle_{k}','weld',cl(*u['p']),turn(u['d']),u['size'],by='itself')
    for k in('charge','brake','airbag','abs','engine'):
        u=U['light_'+k];j(f'{s}.light.{k}',f"cluster_{s}_{u['on']}",f'cluster_{s}_light_{k}','weld',cl(*u['p']),turn(u['d']),u['size'],by='weld',src='Quick Tips 2005, page 4' if s=='old' else 'estimate')
    J[f'cluster.{s}.glass']['size']=.4
    J[f'cluster.{s}.circuit'].update(at=R(cl(-1.6,-2.293,-5.407)),size=8,sink=.3)          # the board sits in a pocket of the case
for n in range(1,8):
    u=C[f'hood_clip_{n}'];j(f'hood_clip.{n}',DASH if n<4 else LOW,'cluster_hood_clips','bore',u['p'],-V(u['d']),u['slot'],src='manual 3120, place estimate',by='itself')
j('hood_clips','cluster_hood','cluster_hood_clips','weld',C['hood_clip_1']['p'],C['hood_clip_1']['d'],[1,.6],by='itself')
j('hood_pin',DASH,'cluster_hood','bore',C['hood_pin']['p'],-V(C['hood_pin']['d']),C['hood_pin']['size'],src='manual 3120, place estimate',by='itself')
for n in range(1,4):
    u=C[f'cover_screw_{n}'];p=V(u['p']);d=V(u['d'])
    j(f'cover_screw.{n}','cluster_cover_lower',f'cluster_cover_screw_{n}','face',p,d,.8,by='itself')
    j(f'cover_thread.{n}',u['into'],f'cluster_cover_screw_{n}','thread',p-d*(u['length']-.6),d,u['size'],by='itself')
j('covers','cluster_cover_lower','cluster_cover_upper','face',CO@V((5.9,0,-12)),CO.to_3x3()@V((0,1,0)),1,by=['cluster_cover_screw_1','cluster_cover_screw_2'])
j('cover_lower','cluster_column','cluster_cover_lower','face',C['cover_screw_3']['p'],C['cover_screw_3']['d'],.8,by=['cluster_cover_screw_3'])
for i,b in(('column_mount_left',BAR),('column_mount_right',BAR),('column_lower_left','pedal_column_support'),('column_lower_right','pedal_column_support')):
    u=C[i];j(i.replace('column_','column.'),b,'cluster_column','thread',u['p'],-V(u['d']),u['size'],by='itself')
for i,a,b,t in(('wheel_on_shaft','cluster_column','cluster_steering_wheel','bore'),('stalk_lights','cluster_switch','cluster_stalk_lights','bore'),('stalk_wiper','cluster_switch','cluster_stalk_wiper','bore'),('switch_on_column','cluster_column','cluster_switch','bore')):
    u=C[i];d=V(u['d']);j(i,a,b,t,u['p'],-d if i=='switch_on_column' else d,u['size'],by='itself' if 'stalk' in i else ['cluster_column'] if 'wheel' in i else 'itself')
for i,a,b,t in(('lock_cylinder','cluster_column','cluster_lock_cylinder','bore'),('key','cluster_lock_cylinder','cluster_key','plug')):
    u=C[i];j(i,a,b,t,u['p'],u['d'],u['size'],src='manual 2788, place estimate',by='itself')
J.update(json.load(open(ROOT+'/work/cl_shaft_joints.json')))        # intermediate shaft, coupling at the steering gear, their bolts
os.makedirs(ROOT+'/out',exist_ok=True)
for k in('left','right'):J.pop(f'cluster.column.lower_{k}')            # the pedal job has these two bolts: footwell.column_support.column_*
open(ROOT+'/out/anchors.json','w').write('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k,v in J.items())+'\n}\n')
print(len(bpy.data.objects),'objects,',sum(len(p.vertices)-2 for o in bpy.data.objects for p in o.data.polygons),'triangles,',len(J),'joints')
