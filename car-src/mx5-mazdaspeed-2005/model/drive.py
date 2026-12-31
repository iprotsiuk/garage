"""The engine parts that come as finished models, in parts/.
  group5c, 6b, 7c, 8c   timing drive, water pump with inlet pipe, transmission, oil pan with drain plug: made by Codex, files stay as they came.
                        What has to differ to fit the rest of the bay is done here, on the joints of spec/anchors.json.
                        Pump and timing drive fit each other only in these versions, and so do transmission and pan: exchange them together.
  engine_set            engine block, cylinder head, belt-driven parts with brackets and bolts, oil cooler, oil filter: made by Codex, already corrected to the joints.
                        A joint on one of them can't move by editing spec/anchors.json alone: edit the mesh too (model/part.py). ./check_all.sh tells.
  add(col,MATS)         links the first four into the model (solids.py)      engine_set(col,MATS)  links the engine set"""
import math,os,numpy as np,bpy
import anchors as A,bosses
from mathutils import Vector
from csg import Z,rod,union,cut,M
FILES=[f'{A.ROOT}/parts/group{g}.blend' for g in('5c','6b','7c','8c')]
FACE=3.0                                                       # front of block and head
def part(n):
    """one object of the files as an exact solid"""
    from csg import solid
    O=load();g=solid(O[n])
    for o in O.values():bpy.data.objects.remove(o)
    return g
def middle(n):
    """middle of the box round an object: for a pulley a point on its axis"""
    b=np.array(part(n).bounding_box());return Vector((b[:3]+b[3:])/2)
def engine_set(col,mats):
    with bpy.data.libraries.load(f'{A.ROOT}/parts/engine_set.blend') as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        o.name=o.name.split('.')[0];o['finished']=True;col.objects.link(o)
        for s in o.material_slots:
            n=s.material.name.split('.')[0]
            if n!='alternator_enamel':s.material=mats[n]                      # that one comes with the file
    from part import Part                                     # the holes for the nozzles of the injectors
    p=Part(bpy.data.objects['cylinder_head']);h=[(A.at(f'head.injector.{k}'),A.axis(f'head.injector.{k}')) for k in(1,2,3,4)];p.g=cut(p.g,[p.paint(rod(q+d*.6,q-d*.1,.5,28)+rod(q,q-d*2.2,.4,24),'dark') for q,d in h]);p.write()
def structure(col,mats):
    """the car round the engine: parts/body.blend, built by body/*.py on the shared outline model/body_if.py"""
    with bpy.data.libraries.load(f'{A.ROOT}/parts/body.blend') as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        o.name=o.name.split('.')[0];o['finished']=True;o['sys']='solids';col.objects.link(o)
        for s in o.material_slots:s.material=mats[s.material.name.split('.')[0]]
def inlet_pipe(ob):
    """dark floors in the two hose ends, so that they read as pipes once a hose is off"""
    from part import Part
    p=Part(ob);p.ob.data.materials.append(bpy.data.materials['bore']);p.names.append('bore');f=[]
    for i,r in(('water_inlet_pipe.bypass_hose',.56),('water_inlet_pipe.lower_radiator_hose',1.4)):
        q=np.array(A.at(i));d=np.array(A.axis(i));f.append(rod(q-d*.3,q+d*.12,r,28))
    p.g=union([cut(p.g,[p.paint(union(f),'castdk')]),p.paint(union(f),'bore')]);p.write()
def plug(ob,ratio):
    """27,000 triangles for one bolt: down to what can be seen"""
    d=ob.modifiers.new('d','DECIMATE');d.ratio=ratio;d.use_collapse_triangulate=True
    ob.data=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear()
AIR=.08
# cover bolts that reach the engine: the other three (top of the upper cover, driver's side of the middle one) have the belt or the pump behind them
LONG=[('timing_cover_upper_bolts',-9.4,-19.6),('timing_cover_upper_bolts',12.2,-19.6),('timing_cover_middle_bolts',-5.37,-34.6),('timing_cover_lower_bolts',-4.17,-40.6),('timing_cover_lower_bolts',5.58,-39.6)]
def longer(O):
    for n,x,z in LONG:
        v=[q for q in O[n].data.vertices if math.hypot(q.co.x-x,q.co.z-z)<1.2];y=max(q.co.y for q in v)
        for q in v:
            if q.co.y>y-.01:q.co.y=FACE+.5
CLEAR=[('timing_cover_middle',('water_pump','water_pump_seal','timing_tensioner','timing_tensioner_bolt','timing_tensioner_spring','timing_idler','timing_idler_bolt','timing_belt')),
 ('timing_cover_lower',('water_pump','timing_backplate')),('timing_cover_upper',('thermostat_housing','timing_backplate')),('thermostat_housing',('cam_sprocket_intake',)),('water_pump_seal',('timing_belt',)),
 ('timing_backplate',('thermostat_housing','cam_sprocket_intake','cam_sprocket_exhaust','crank_sprocket')),('water_pump',('timing_belt','timing_tensioner','timing_tensioner_bolt','timing_tensioner_spring','timing_idler','timing_idler_bolt'))]
def wider(g,e=AIR):
    """g with e cm of air round it"""
    return g.simplify(.004).minkowski_sum(M.sphere(e,8))
def room(p,others,mat,e=AIR):
    """cut the others, with air round them, out of part p; crumbs go"""
    for g in others:
        b=p.g.bounding_box();o=g.bounding_box();lo=[max(a,c)-.5 for a,c in zip(b[:3],o[:3])];hi=[min(a,c)+.5 for a,c in zip(b[3:],o[3:])]
        if any(h-l<.7 for l,h in zip(lo,hi)):continue                    # too far apart
        g=g^p.paint(M.cube([h-l for l,h in zip(lo,hi)]).translate(lo),mat)
        if g.is_empty():continue
        p.g=cut(p.g,[p.paint(wider(g,e),mat)])
    p.g=union([x for x in p.g.decompose() if x.volume()>.05])
def clear(O):
    """parts that Codex cut exactly to the shape of their neighbour, or that pass closer than half a millimetre, get a little air"""
    from part import Part
    P={}
    for n,L in CLEAR:
        p=P.setdefault(n,Part(O[n]));m=p.names[int(np.bincount(p.mi).argmax())]
        room(p,[(P.get(k) or Part(O[k])).g for k in L],m)
        p.write()
def load():
    O={}
    for f in FILES:
        with bpy.data.libraries.load(f) as(a,b):b.objects=list(a.objects)
        for o in b.objects:
            if o and o.type=='MESH':O[o.name.split('.')[0]]=o
    bpy.data.objects.remove(O['gearbox'])                                  # its own file: the frame lug on the passenger's side, as in the manual
    with bpy.data.libraries.load(f'{A.ROOT}/parts/gearbox.blend') as(a,b):b.objects=list(a.objects)                 # real length, with its switches, speed sensor and shift housing bolts
    for o in b.objects:O[o.name.split('.')[0]]=o
    for v in O['valve_cover_gasket'].data.vertices:v.co.z+=.56             # lies on the head, in a groove of the valve cover
    return O
def add(col,mats):
    O=load()
    for n,o in O.items():
        o.name=n;col.objects.link(o)
        for s in o.material_slots:s.material=mats.get(s.material.name.split('.')[0],s.material)
    from part import Part                                     # the gasket passes inside the bosses of the valve cover bolts
    p=Part(O['valve_cover_gasket']);b=[A.at(f'valve_cover.bolts.{k}') for k in range(1,12)];p.g=cut(p.g,[p.paint(Z(-9,-5,q.x,q.y,.9,32),'rubber') for q in b if abs(q.x-1)>5]);print('gasket',len(p.g.decompose()),'pieces');p.write()
    longer(O);clear(O);p=Part(O['timing_cover_upper']);p.g=cut(p.g,[p.paint(bosses.cam_sensor(.12),'stain')]);p.write()                       # room for the camshaft sensor, which sits in the head
    inlet_pipe(O['water_inlet_pipe'])
    for n,r in(('gearbox_fill_plug',.13),('gearbox_drain_plug',.13),('oil_drain_plug',.25)):plug(O[n],r)
    return O
