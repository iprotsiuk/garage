export default {
  wiperBlades: {
    ask: 'Which wiper?',
    ends: {
      front: { name: 'Windshield, both blades', part: 'wiperBladeLeft', parts: ['wiperBladeLeft', 'wiperBladeRight'], procedures: ['swapLeftBlade', 'swapRightBlade', 'tryWipers'] },
      rear: { name: 'Rear window', part: 'rearWiperBlade', parts: ['rearWiperBlade'], view: { from: [12, 21, -42], at: [3.8, 13, -29.4] }, procedures: ['swapRearBlade'], was: { rearWiperBlade: [4.38, 13.1, -28.73] } },
    },
  },
};
