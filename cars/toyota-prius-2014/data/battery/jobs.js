export default {
  battery: { name: '12-volt battery', area: 'trunk', files: ['trunk', 'cabin', 'gate'], part: 'battery12', parts: ['battery12'], view: { from: [.4, 12.6, -31.2], at: [-6.1, 5.9, -31.8] }, procedures: ['readyForBattery', 'openBatteryBay', 'disconnectBattery', 'disconnectPositive', 'removeBattery', 'fitBattery', 'connectPositive', 'connectBattery', 'closeBatteryBay', 'afterBattery'], related: [['jumpStart', 'It gets the car going when the battery is flat.']], was: { battery12: [-6.39, 5.5, -31.93] } },
};
