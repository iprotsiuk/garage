// The car itself. `size` in cm.
export default {
  id: 'ram-1500-2023',
  name: '2023 Ram 1500 Big Horn Crew Cab 4x4',
  size: { length: 591.6, width: 208.5, height: 200, wheelbase: 367 },
  saveCar: true,
  // no `drive` for now, so there is no Drive button: its gears need work first, issue 88. To bring it back: import drive from './drive.js' and put `drive,` here
};
