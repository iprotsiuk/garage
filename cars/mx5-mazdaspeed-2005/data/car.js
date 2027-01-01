// One file per car. Procedures and parts can be chosen by engine or by installed mods.
import start from './start.js';

export default {
  id: 'mx5-mazdaspeed-2005',
  name: '2005 Mazda MX-5 Mazdaspeed',
  engine: 'BP turbo',
  mods: ['mishimoto-radiator'],
  // off while the app is being tried out: a part put on or a job finished counts only until the page is reloaded. What was saved before stays where it is, and is used again once this is on
  saveCar: false,
  start,
};
