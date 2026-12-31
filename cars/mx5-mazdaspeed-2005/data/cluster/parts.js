// Goes into data/parts.js. Gauge cluster job.
// Screw axes follow the frames in spec/place.json: cluster screws along the cluster normal, cover screws square to the column.
const clusterTool = ['Tool', 'Phillips screwdriver, No.\u00a02', 'check'];
const unit = c => ['case', 'circuit', 'faces', 'plate', 'odometer', 'needle_tach', 'needle_speed', 'needle_oil', 'needle_fuel', 'needle_temp', 'light_charge', 'light_brake', 'light_airbag', 'light_abs', 'light_engine'].map(n => `cluster_${c}_${n}`);

export default {
  clusterHood: { name: 'Gauge cluster hood', file: 'cluster', nodes: ['cluster_hood'], anchor: [3.6, 1.45, -10.35], specs: [['Held by', '7 clips and 1 pin']], was: { clusterHood: [3.6, 0.42, -9.18] } },
  clusterHoodClips: { name: 'Hood clips', file: 'cluster', nodes: ['cluster_hood_clips'], specs: [['Quantity', '7']] },
  clusterOld: { name: 'Gauge cluster, standard', file: 'cluster', until: 'gaugeCluster', nodes: unit('old'), specs: [['Warning lights', 'Charge, brake and airbag in the middle, ABS at the far left, check engine in the tachometer', 'check'], ['Faces', 'White'], ['Held by', '4 screws'], ['Clips', '3, on the back', 'check'], ['Fuses', 'METER 15\u00a0A, ROOM 10\u00a0A']] },
  clusterNew: { name: 'Gauge cluster, Mazdaspeed', file: 'cluster', spare: 'gaugeCluster', replaces: ['clusterOld'], nodes: unit('new'), specs: [['Warning lights', 'Charge, brake and airbag in the middle, ABS at the far left, check engine in the tachometer', 'check'], ['From', '2004 or 2005 Mazdaspeed'], ['Faces', 'Silver'], ['Tachometer', 'MAZDASPEED on the face, red zone from 6500'], ['Speedometer', 'Miles, numbers to 140\u00a0mph'], ['Connectors', 'Same as the standard cluster', 'check'], ['Held by', '4 screws'], ['Clips', '3, on the back', 'check'], ['Fuses', 'METER 15\u00a0A, ROOM 10\u00a0A']] },
  clusterOldLens: { name: 'Lens, standard cluster', file: 'cluster', until: 'gaugeCluster', nodes: ['cluster_old_glass'] },
  clusterNewLens: { name: 'Lens, Mazdaspeed cluster', file: 'cluster', spare: 'gaugeCluster', replaces: ['clusterOldLens'], nodes: ['cluster_new_glass'] },
  clusterScrew1: { name: 'Cluster screw, upper left', file: 'cluster', nodes: ['cluster_screw_1'], axis: [0, 0.34, -0.94], specs: [clusterTool, ['Torque', 'No value given. Snug, by hand']], manual: [3260] },
  clusterScrew2: { name: 'Cluster screw, upper right', file: 'cluster', nodes: ['cluster_screw_2'], axis: [0, 0.34, -0.94], specs: [clusterTool, ['Torque', 'No value given. Snug, by hand']], manual: [3260] },
  clusterScrew3: { name: 'Cluster screw, lower left', file: 'cluster', nodes: ['cluster_screw_3'], axis: [0, 0.34, -0.94], specs: [clusterTool, ['Torque', 'No value given. Snug, by hand']], manual: [3260] },
  clusterScrew4: { name: 'Cluster screw, lower right', file: 'cluster', nodes: ['cluster_screw_4'], axis: [0, 0.34, -0.94], specs: [clusterTool, ['Torque', 'No value given. Snug, by hand']], manual: [3260] },
  clusterPlug1: { name: 'Cluster connector, left', file: 'cluster', nodes: ['cluster_plug_1'], anchor: [4.373, 0.46, -9], specs: [['Pins', '16']], was: { clusterPlug1: [4.34, 0.28, -9.07] } },
  clusterPlug2: { name: 'Cluster connector, middle', file: 'cluster', nodes: ['cluster_plug_2'], anchor: [3.6, 0.62, -8.95], specs: [['Pins', '10']], was: { clusterPlug2: [3.6, 0.35, -9.01] } },
  clusterPlug3: { name: 'Cluster connector, right', file: 'cluster', nodes: ['cluster_plug_3'], anchor: [2.827, 0.46, -9], specs: [['Pins', '16'], ['Color', 'Black']], was: { clusterPlug3: [2.86, 0.28, -9.07] } },
  clusterHarness: { name: 'Gauge cluster harness', file: 'cluster', nodes: ['cluster_harness'], specs: [['Connectors', '3']] },
  clusterColumn: { name: 'Steering column', file: 'cluster', nodes: ['cluster_column'] },
  ignitionLock: { name: 'Ignition lock cylinder', file: 'cluster', nodes: ['cluster_lock_cylinder'], specs: [['Positions', 'LOCK, ACC, ON, START']] },
  ignitionKey: { name: 'Ignition key', file: 'cluster', nodes: ['cluster_key'], spare: true },
  steeringShaft: { name: 'Intermediate shaft', number: 'NC10-32-090D', file: 'cluster', nodes: ['steering_intermediate_shaft'], specs: [['Location', 'From the steering column through the firewall']] },
  steeringShaftCoupling: { name: 'Steering shaft coupling', number: 'NC10-32-850', file: 'cluster', nodes: ['steering_shaft_coupling'], specs: [['Location', 'On the input shaft of the steering gear']] },
  steeringShaftBolts: { name: 'Steering shaft bolts', file: 'cluster', nodes: ['steering_shaft_bolts'], specs: [['Quantity', '3'], ['Torque', '14–19 ft-lb (18–26 N·m)']], manual: [2787, 5099] },
  clusterSwitch: { name: 'Combination switch', file: 'cluster', nodes: ['cluster_switch'], specs: [['Airbag wiring', 'Yellow. Don’t pull on it or test it']] },
  clusterStalkLights: { name: 'Light and turn signal lever', file: 'cluster', nodes: ['cluster_stalk_lights'], specs: [['Location', 'Left of the steering column']] },
  clusterStalkWiper: { name: 'Wiper lever', file: 'cluster', nodes: ['cluster_stalk_wiper'], specs: [['Location', 'Right of the steering column']] },
  clusterSteeringWheel: { name: 'Steering wheel', file: 'cluster', nodes: ['cluster_steering_wheel'] },
  clusterCoverUpper: { name: 'Steering column cover, upper', file: 'cluster', nodes: ['cluster_cover_upper'], specs: [['Screws', '3, from below', 'check']] },
  clusterCoverLower: { name: 'Steering column cover, lower', file: 'cluster', nodes: ['cluster_cover_lower'], specs: [['Screws', '3, from below', 'check']] },
  clusterCoverScrew1: { name: 'Column cover screw, rear left', file: 'cluster', nodes: ['cluster_cover_screw_1'], axis: [0, -0.93, -0.37], specs: [clusterTool, ['Type', 'Self-tapping', 'check'], ['Torque', 'No value given. Snug, by hand']], manual: [2787] },
  clusterCoverScrew2: { name: 'Column cover screw, rear right', file: 'cluster', nodes: ['cluster_cover_screw_2'], axis: [0, -0.93, -0.37], specs: [clusterTool, ['Type', 'Self-tapping', 'check'], ['Torque', 'No value given. Snug, by hand']], manual: [2787] },
  clusterCoverScrew3: { name: 'Column cover screw, front', file: 'cluster', nodes: ['cluster_cover_screw_3'], axis: [0, -0.93, -0.37], specs: [clusterTool, ['Type', 'Machine screw', 'check'], ['Torque', 'No value given. Snug, by hand']], manual: [2787] },
};
