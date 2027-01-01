// How the jobs are grouped in the list: [name, ['job', ...]]. Every job is in one group.
export default [
  ['Find the cause', ['noStart', 'engineHot', 'beltNoise', 'brakeTrouble', 'highwayShake', 'frontNoise', 'climateTrouble', 'stuckGear']],
  ['Engine service', ['oilChange', 'engineAirFilter', 'sparkPlugs']],
  ['Battery', ['jumpStart', 'battery12v']],
  ['Belts and cooling', ['mainBelt', 'waterPumpBelt', 'coolant', 'thermostat', 'radiatorHoses']],
  ['Brakes', ['frontPads', 'frontRotors', 'rearPads', 'rearRotors', 'brakeFluid']],
  ['Wheels and tires', ['flatTire', 'tireRotation']],
  ['Transmission and axles', ['transmissionFluid', 'frontAxleFluid', 'rearAxleFluid', 'transferCaseFluid']],
  ['Lights', ['headlightUnit', 'fogLightUnit', 'taillightUnit', 'highBrakeLight']],
  ['Cab and windshield', ['cabinAirFilter', 'wiperBlades']],
];
