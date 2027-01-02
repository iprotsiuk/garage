// Places on the car where one of several parts can sit. Example and fields: cars/mx5-mazdaspeed-2005/data/fitted.js
export default {
  visors: { name: 'Sun visors', now: 'Up', options: { down: 'Down' }, poses: { down: [{ parts: ['sunVisors', 'vanityMirrors'], pivot: [3, 13.35, -9.78], axis: [1, 0, 0], deg: -100 }] } },
  oilAccess: { name: 'Oil filter access cover', now: 'Fitted', options: { missing: 'Missing' }, takesOff: { missing: ['oilAccessCover', 'oilAccessClips'] } },
};
