// Loads the data files of a car, in the order asked. On the published page scripts/pack.mjs puts another file here, which gets them all from the car's one data.js
export default (at, names) => Promise.all(names.map(n => import(`../${at}data/${n}.js`)));
