// The transmission fluid flush: the pan and filter, then an exchange of the rest at the cooler line. Its steps are in procedures.js next to this file.
export default {
  transFlush: {
    name: 'Transmission fluid flush, pan and filter', area: 'bay', files: ['driveline', 'links'], part: 'transmissionPan', parts: ['transmissionFilter', 'transmissionPanGasket'], view: { from: [-5, 1.5, -3], at: [0, 4.9, -6.8] },
    procedures: ['parkForTrans', 'raiseLevel', 'transShieldOff', 'transPanOff', 'transFilterSwap', 'transPanOn', 'transFillFirst', 'transCheckCold', 'lowerLevel', 'driveWarm', 'raiseLevel', 'transExchange', 'transCheckHot', 'transShieldOn', 'lowerLevel', 'unplugScanTool'],
    related: [['oilChange', 'The engine oil drains on the same stands, and the oil filter sits right ahead of the transmission.']], was: { transmissionPan: [0, 4.94, -6.95] },
  },
};
