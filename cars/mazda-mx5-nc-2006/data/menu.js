// How the jobs are grouped in the list: [name, ['job', ...]]. Every job is in one group.
export default [
  ['Fluids', ['oilChange', 'coolantChange', 'gearboxOil', 'diffOil', 'brakeFluid', 'clutchFluid', 'steeringFluid']],
  ['Engine', ['airFilter', 'sparkPlugs', 'driveBelt', 'waterPump', 'thermostat', 'alternator', 'starter', 'oxygenSensors', 'radiator', 'throttle', 'compressionTest', 'oilPressure', 'valveCoverGasket', 'valveClearance', 'frontSeal', 'timingChain']],
  ['Fuel', ['fuelPressure', 'injectorsJob', 'fuelPumpJob']],
  ['Brakes and wheels', ['frontPads', 'rearPads', 'frontDiscs', 'rearDiscs', 'parkingBrake', 'calipers', 'brakeHoses', 'frontBearing', 'rearBearing', 'wheelSensors', 'tires']],
  ['Suspension and steering', ['frontShocks', 'rearShocks', 'stabilizerLinks', 'tieRods', 'steeringPump', 'steeringRackJob']],
  ['Clutch and drive line', ['clutch', 'clutchCylinderJob', 'clutchPedal', 'propShaft', 'driveShaft', 'diffSealJob']],
  ['Electrical', ['battery', 'cardKeyBattery', 'bulbs', 'headlightAim', 'reverseSwitchJob', 'fuses', 'horn']],
  ['Heater and A/C', ['blower', 'airFlap', 'acCompressorJob']],
  ['Find the cause', ['wontStart', 'engineLight', 'absLight', 'roughIdle', 'charging', 'overheating', 'coolantLoss', 'cabinFan', 'acWarm', 'lightOut', 'brakesShake', 'clutchBad', 'windowDead', 'locksDead', 'speakersSilent']],
  ['Body and roof', ['roof', 'roofLatch', 'softTopDrains', 'sillRust', 'wiperBlades', 'wiperArms', 'outsideMirror', 'mirrorGlassJob', 'heatedWindow', 'trunkLatch']],
  ['Doors and interior', ['doorPanel', 'doorSpeakers', 'windowRegulator', 'windowSet', 'doorSet', 'doorLatch', 'gloveBox', 'console', 'boseRadio', 'amplifier', 'seat']],
  ['Under the car', ['jacking']],
];
