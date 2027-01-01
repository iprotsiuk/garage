// Places on the 1995 GMC Sonoma Extended Cab (2WD, 4.3L VIN Z TBI).
// App units: 1 = 10 cm, [to the truck's left, up, forward], from front axle center on ground.
export const areas = {
  car: { name: 'Truck', view: { from: [47, 34, 42], at: [0, 6.5, -15], wide: true }, light: { at: [0, 8, -17], turn: 0, reach: 30 } },
  bay: { name: 'Engine bay', view: { from: [0, 21, 14], at: [0, 7.2, 0.5], wide: true }, light: { at: [0, 8, 1], turn: 0, reach: 12 } },
  under: { name: 'Underbody', view: { from: [11, 2.2, -1], at: [0, 3.6, -5.5], wide: true }, light: { at: [0, 3.5, -5.5], turn: 45, reach: 12 } },
  cabin: { name: 'Interior', view: { from: [2.5, 13.5, -19.5], at: [1.5, 8.5, -9.0], wide: true }, light: { at: [1, 9, -9], turn: 180, reach: 10 } },
  bed: { name: 'Bed & rear', view: { from: [22, 16, -54], at: [0, 7.5, -33], wide: true }, light: { at: [0, 8, -33], turn: 180, reach: 16 } },
};

export const files = {
  base: { name: 'chassis, engine and interior', area: 'bay', model: 'model/base.glb.txt' },
  body: { name: 'outer body', area: 'bay', model: 'model/body.glb.txt', shell: true },
  wiring: { name: 'electrical harnesses and modules', area: 'cabin', model: 'model/wiring.glb.txt' },
};

export const first = ['body', 'base', 'wiring'];
