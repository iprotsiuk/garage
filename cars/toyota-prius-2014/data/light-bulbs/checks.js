const front = { area: 'bay', files: ['lamps', 'bay', 'body'] }, well = { area: 'car', files: ['lamps', 'base', 'liners', 'body'] }, back = { area: 'trunk', files: ['lamps', 'trunk', 'cabin', 'gate'] }, roof = { area: 'cabin', files: ['lamps', 'cabin'] };
export default {
  outsideBulbs: {
    ask: 'Which light is out?',
    ends: {
      lowBeam: { name: 'Low beam', ...front, part: 'lowBeamBulbs', parts: ['lowBeamBulbs'], procedures: ['openHood', 'swapLowBeam', 'closeHood', 'tryFrontLights'] },
      highBeam: { name: 'High beam', ...front, part: 'highBeamBulbs', parts: ['highBeamBulbs'], procedures: ['openHood', 'swapHighBeam', 'closeHood', 'tryFrontLights'] },
      parking: { name: 'Parking light', ...front, part: 'parkingBulbs', parts: ['parkingBulbs'], procedures: ['openHood', 'swapParkingBulb', 'closeHood', 'tryFrontLights'] },
      sideMarker: { name: 'Front side marker', ...front, part: 'sideMarkerBulbs', parts: ['sideMarkerBulbs'], procedures: ['openHood', 'swapSideMarker', 'closeHood', 'tryFrontLights'] },
      frontTurn: { name: 'Front turn signal', ...well, part: 'frontTurnBulbs', parts: ['frontTurnBulbs'], procedures: ['openFenderLiner', 'swapFrontTurn', 'closeFenderLiner'] },
      rearTurn: { name: 'Rear turn signal', ...back, part: 'rearTurnBulbs', parts: ['rearTurnBulbs'], procedures: ['openLiftgate', 'openTaillightCover', 'swapRearTurn', 'closeTaillightCover', 'closeLiftgate'] },
      backup: { name: 'Backup light', ...back, part: 'backupBulbs', parts: ['backupBulbs'], procedures: ['openLiftgate', 'openTaillightCover', 'swapBackupBulb', 'closeTaillightCover', 'closeLiftgate', 'tryBackupLights'] },
      plate: { name: 'License plate light', ...back, side: 'both', part: 'plateBulbs', parts: ['plateBulbs'], procedures: ['openLiftgate', 'swapPlateBulb', 'closeLiftgate'] },
    },
  },
  insideBulbs: {
    ask: 'Which light is out?',
    ends: {
      reading: { name: 'Front reading light', ...roof, part: 'mapBulbs', parts: ['mapBulbs'], procedures: ['swapReadingBulb'] },
      dome: { name: 'Dome light', ...roof, side: 'both', part: 'domeBulb', parts: ['domeBulb'], procedures: ['swapDomeBulb'] },
      vanity: { name: 'Vanity mirror light', ...roof, part: 'vanityBulbs', parts: ['vanityBulbs'], procedures: ['swapVanityBulb'] },
      door: { name: 'Front door light', ...roof, part: 'courtesyBulbs', parts: ['courtesyBulbs'], procedures: ['swapDoorBulb'] },
      cargo: { name: 'Cargo light', ...back, side: 'both', part: 'cargoBulb', parts: ['cargoBulb'], procedures: ['openLiftgate', 'swapCargoBulb', 'closeLiftgate'] },
    },
  },
};
