export default {
  outsideBulbs: { name: 'Outside light bulbs', area: 'bay', files: ['lamps', 'bay', 'body'], part: 'lowBeamBulbs', parts: [], sides: true, view: { from: [17, 14, 21], at: [5, 6.6, 5] },
    why: 'The tail, brake, third brake, rear side marker, and daytime running lights are LEDs and have no bulb to replace.', related: [['insideBulbs', 'For a light in the cabin or a front door.']], procedures: [], was: { lowBeamBulbs: [6.55, 7.25, 4.01] } },
  insideBulbs: { name: 'Inside light bulbs', area: 'cabin', files: ['lamps', 'cabin'], part: 'domeLight', parts: [], sides: true, view: { from: [.4, 10.4, -14.6], at: [.4, 13.7, -10.6] },
    related: [['outsideBulbs', 'For a headlight, a turn signal, or another light outside.']], procedures: [], was: { domeLight: [0, 14.3, -18.5] } },
};
