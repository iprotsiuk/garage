"""spec/dash_anchors.json: points that hang on another thread's part, and the joints as handed over"""
import json,bpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
W='/root/w/src2/';A=W+'spec/dash_anchors.json';J=json.load(open(A));G=json.load(open(W+'spec/gearbox_shifter.json'))
s=J['shift.lever'];s.update(at=G['at'],dir=G['dir'],size=G['size'],type='bore',src='manual, scan',note='foot of the lever in the shifter opening of the gearbox');s['_on']=G['id']
import math
b0=lambda a,h:[round(G['bolt_r']*math.cos(math.radians(a)),3),round(G['bolt_r']*math.sin(math.radians(a)),3),h]
for n,a in enumerate(G['bolts'],1):
    c=dict(type='thread',on='shift.lever',dir=[0,0,1],size=.6,src='manual 2484',by='itself')
    J[f'shift.lever_bolt.{n}']=dict(a='gearbox',b='dash_shift_lever_bolts',at=b0(a,-.6),**c)
    J[f'shift.lever_bolt_head.{n}']=dict(a='dash_shift_dust_boot',b='dash_shift_lever_bolts',at=b0(a,.5),**{**c,'type':'rest','size':1.2,'by':'rests'})
J['shift.dust_boot']=dict(a='dash_shift_lever_plate',b='dash_shift_dust_boot',type='face',on='shift.lever',at=[0,0,.3],dir=[0,0,1],size=[6.4,6.4],src='manual 2484, shape estimate',by='dash_shift_lever_bolts')
s['by']='dash_shift_lever_bolts';s['type']='bore';s['src']='manual 2484, scan'
J['dash.crossbar_lower_l'].update(by='itself',note='the dashboard comes off as one piece with its metal frame (manual 3116)');J['dash.crossbar_lower_r'].update(by='itself',note='as left')
J['cluster.hood_clip.1']['at']=[35.25,79.1,7.2];J['cluster.hood_pin']['at']=[36.95,79.1,7.2]
for k in('harness.radio','harness.radio_loom'):J.pop(k,None)
J['shift.boot_top']['src']='estimate';J['shift.knob']['src']='photo, scan'
with bpy.data.libraries.load(W+'work/x_dash.blend') as(a,d):d.objects=['dash_upper','dash_airbag_door']
D=[]
for o in d.objects:
    m=o.data;m.calc_loop_triangles();D.append((np.array([o.matrix_basis@x.co for x in m.vertices]),np.array([x.vertices for x in m.loop_triangles])))
T=BVHTree.FromPolygons(D[0][0].tolist(),D[0][1].tolist());c=D[1][0][D[1][1]].mean(1);d=np.array([T.find_nearest(V(p))[3] for p in c]);k=c[d<.05];p0=np.array(J['dash.airbag_door']['at'])
P=[k[np.argmin(((k[:,:2]-np.array(q))**2).sum(1))] for q in((-22,89.6),(-44,89.5),(-17,105),(-43,105))]
J['dash.airbag_door']['pads']=[(p-p0).round(2).tolist() for p in P];print(J['dash.airbag_door'],s)
J['tunnel.body']['a']='rear_floor'
for k,x,b in(('dash.crossbar_l',69.3,'front_pillar_left'),('dash.crossbar_r',-69.3,'front_pillar_right')):J[k].update(a=b,at=[x,73.7,-9.8],type='face',by='itself',size=[4.6,5.8],src='manual p. 3116 for two bolts at each end, place estimated')
json.dump(J,open(A,'w'),indent=0)
