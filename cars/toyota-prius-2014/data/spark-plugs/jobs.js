export default {
  sparkPlugs: { name: 'Spark plugs', area: 'bay', files: ['ignition', 'bay', 'electrics', 'cowl', 'body'], part: 'sparkPlugs', parts: ['sparkPlugs'], view: { from: [-.4, 14.6, 7.6], at: [-1.4, 7.4, 1.2] }, procedures: ['openHood', 'removeWipers', 'removeCowl', 'removeEngineCover', 'removeCoils', 'removeSparkPlugs', 'fitSparkPlugs', 'fitCoils', 'fitEngineCover', 'fitCowl', 'fitWipers', 'closeHood', 'tryFittedWipers', 'afterSparkPlugs'], related: [['airFilter', 'It is quick to change while the hood is open.']], was: { sparkPlugs: [-1.39, 6.74, 1.41] } },
};
