// The spark plugs with their coils, and the sensors of the engine and the exhaust. Shapes: ignition.py in car-src/toyota-prius-2014. The intake pressure sensor is in engine.py
const at = { file: 'ignition' }, under = { ...at, area: 'under' }, bay = { file: 'bay' };
// the wrench sizes that go with the threads
const small = ['Socket', '10 mm', 'check'], torque10 = ['Torque', '7 ft-lb (10 N·m)'];
const exhaust = [['Wrench', '22 mm, slotted for the cable', 'check'], ['Special tool', '09224-00010'], ['Torque', '32 ft-lb (44 N·m)'], ['Torque with the special tool', '30 ft-lb (40 N·m), with a 300 mm torque wrench in line with it']];
export default {
  sparkPlugs: { ...at, name: 'Spark plugs', number: '90919-01275', nodes: ['spark_plugs'], specs: [['Quantity', '4'], ['Replaces', '90919-01253'], ['Same plug from Denso', 'SC16HR11', 'check'], ['Socket', '14 mm spark plug socket'], ['Torque', '15 ft-lb (20 N·m)'], ['Gap, new', '0.039 to 0.043 in (1.0 to 1.1 mm)', 'check'], ['Gap, used, at most', '0.051 in (1.3 mm)', 'check']] },
  ignitionCoils: { ...at, name: 'Ignition coils', number: '90919-02258', nodes: ['ignition_coils'], specs: [['Quantity', '4'], ['Replaces', '90919-02252']] },
  ignitionCoilBolts: { ...at, name: 'Ignition coil bolts', nodes: ['ignition_coil_bolts'], specs: [['Quantity', '4'], small, torque10] },
  ignitionCoilPlugs: { ...at, name: 'Ignition coil connectors', nodes: ['ignition_coil_plugs'] },
  camshaftSensor: { ...at, name: 'Camshaft position sensor', number: '90919-T5005', nodes: ['camshaft_sensor'], specs: [['Replaces', '90919-05060'], ['Name in the parts list', 'Crank position sensor No. 1'], ['When fitting', 'A little engine oil on the O-ring']] },
  camshaftSensorBolt: { ...at, name: 'Camshaft position sensor bolt', nodes: ['camshaft_sensor_bolt'], specs: [small, torque10] },
  camshaftSensorPlug: { ...at, name: 'Camshaft position sensor connector', nodes: ['camshaft_sensor_plug'] },
  crankshaftSensor: { ...under, name: 'Crankshaft position sensor', number: '90919-A5004', nodes: ['crankshaft_sensor'], specs: [['Replaces', '90919-05070'], ['When fitting', 'A little engine oil on the O-ring']] },
  crankshaftSensorBolt: { ...under, name: 'Crankshaft position sensor bolt', nodes: ['crankshaft_sensor_bolt'], specs: [small, torque10] },
  crankshaftSensorPlug: { ...under, name: 'Crankshaft position sensor connector', nodes: ['crankshaft_sensor_plug'] },
  knockSensor: { ...at, name: 'Knock sensor', number: '89615-06010', nodes: ['knock_sensor'], specs: [['Replaces', '89615-20090'], ['Direction', 'Connector straight down, within 20° to either side']] },
  knockSensorBolt: { ...at, name: 'Knock sensor bolt', nodes: ['knock_sensor_bolt'], specs: [['Socket', '12 mm', 'check'], ['Torque', '15 ft-lb (20 N·m)']] },
  knockSensorPlug: { ...at, name: 'Knock sensor connector', nodes: ['knock_sensor_plug'] },
  coolantTempSensor: { ...at, name: 'Engine coolant temperature sensor', number: '89422-33030', nodes: ['coolant_temp_sensor'], specs: [['Socket', '19 mm, deep', 'check'], ['Torque', '14 ft-lb (20 N·m)']] },
  coolantTempGasket: { ...at, name: 'Engine coolant temperature sensor gasket', number: '90430-12221', nodes: ['coolant_temp_gasket'], specs: [['Reuse', 'No']] },
  coolantTempSensorPlug: { ...at, name: 'Engine coolant temperature sensor connector', nodes: ['coolant_temp_sensor_plug'] },
  oilPressureSwitch: { ...under, name: 'Oil pressure switch', nodes: ['oil_pressure_switch'], specs: [['Part number', '83530-12060', 'check'], ['Replaces', '83530-12050, 83530-12070'], ['Also listed for this engine', '83530-0E010, in place of 83530-28020'], ['Socket', '24 mm, deep'], ['Torque', '11 ft-lb (15 N·m)'], ['Sealant', 'Toyota Adhesive 1344 or Three Bond 1344, on 2 or 3 threads'], ['Before starting the engine', '1 hour at least']] },
  oilPressureSwitchPlug: { ...under, name: 'Oil pressure switch connector', nodes: ['oil_pressure_switch_plug'] },
  airFuelSensor: { ...at, name: 'Air-fuel ratio sensor', number: '89467-52060', nodes: ['air_fuel_sensor'], specs: [['Also called', 'Bank 1 sensor 1, upstream sensor'], ...exhaust] },
  airFuelSensorPlug: { ...at, name: 'Air-fuel ratio sensor connector', nodes: ['air_fuel_sensor_plug'] },
  oxygenSensor: { ...under, name: 'Oxygen sensor', nodes: ['oxygen_sensor'], specs: [['Part number', '89465-47080 or 89465-76010', 'check'], ['Also called', 'Bank 1 sensor 2, downstream sensor'], ...exhaust] },
  oxygenSensorGrommet: { ...under, name: 'Oxygen sensor grommet', nodes: ['oxygen_sensor_grommet'] },
  oxygenSensorBracket: { ...under, name: 'Oxygen sensor cable bracket', nodes: ['oxygen_sensor_bracket'] },
  oxygenSensorPlug: { ...at, area: 'cabin', name: 'Oxygen sensor connector', nodes: ['oxygen_sensor_plug'] },
  intakePressureSensor: { ...bay, name: 'Intake pressure sensor', number: '89421-47010', nodes: ['intake_pressure_sensor'], specs: [['Also called', 'Manifold absolute pressure (MAP) sensor']] },
  intakePressureSensorBolt: { ...bay, name: 'Intake pressure sensor bolt', nodes: ['intake_pressure_sensor_bolt'], specs: [small, ['Torque', '62 in-lb (7.0 N·m)']] },
};
