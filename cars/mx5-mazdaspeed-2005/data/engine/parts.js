// What moves inside the engine. Only on show while the engine starts, see ../start.js.
const J = { file: 'engine', spare: true }, all = name => [1, 2, 3, 4].map(n => `${name}_${n}`);

export default {
  crankshaft: { name: 'Crankshaft', ...J, nodes: ['crankshaft'], specs: [['Stroke', '3.35 in (85 mm)']] },
  mainBearings: { name: 'Main bearings', ...J, nodes: ['main_bearings'], specs: [['Quantity', '5']] },
  connectingRods: { name: 'Connecting rods', ...J, nodes: all('connecting_rods'), specs: [['Length, center to center', '5.23 in (132.9 mm)']] },
  pistons: { name: 'Pistons', ...J, nodes: all('pistons'), specs: [['Cylinder bore', '3.27 in (83 mm)'], ['Piston pin', '0.787 in (20 mm)']] },
  intakeCamshaft: { name: 'Intake camshaft', ...J, nodes: ['intake_camshaft'], specs: [['Lobe height', '1.76 in (44.8 mm)']] },
  exhaustCamshaft: { name: 'Exhaust camshaft', ...J, nodes: ['exhaust_camshaft'], specs: [['Lobe height', '1.77 in (44.9 mm)']] },
  intakeValves: { name: 'Intake valves', ...J, nodes: [...all('intake_valves'), ...all('intake_valve_springs')], specs: [['Quantity', '8']] },
  exhaustValves: { name: 'Exhaust valves', ...J, nodes: [...all('exhaust_valves'), ...all('exhaust_valve_springs')], specs: [['Quantity', '8']] },
  sparkPlugs: { name: 'Spark plugs', ...J, nodes: ['spark_plugs'], specs: [['Quantity', '4'], ['Gap', '0.028–0.031 in (0.7–0.8 mm)']] },
};
