export default {
  cabinFilter: { name: 'Cabin air filter', area: 'cabin', files: ['dash', 'cabin'], part: 'cabinFilter', parts: ['cabinFilter'], view: { from: [-3.7, 8.7, -11.6], at: [-3.95, 7.2, -6.4] }, related: [['acRefresh', 'It ends with a new filter.']],
    procedures: ['removeGloveBox', 'removeCabinFilter', 'fitCabinFilter', 'fitGloveBox'], was: { cabinFilter: [-3.92, 7.47, -5.22] } },
  acRefresh: { name: 'A/C refresh, foam and spray', area: 'cabin', files: ['dash', 'heater', 'cabin', 'kit', 'bay', 'body'], part: 'drainHose', parts: ['cabinFilter'], view: { from: [-3.6, 7.4, -10.2], at: [-3.1, 4.2, -5] }, related: [['cabinFilter', 'It comes out for the spray, and a new one goes in last.']],
    procedures: ['openFootwell', 'foamEvaporator', 'closeFootwell', 'removeGloveBox', 'removeCabinFilter', 'openHood', 'sprayIntake', 'closeHoodOn', 'airOut', 'fitCabinFilter', 'fitGloveBox'], was: { drainHose: [-2.77, 3.58, -4.74] } },
};
