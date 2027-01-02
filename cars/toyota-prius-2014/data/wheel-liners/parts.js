// What lines the wheel wells. Shapes: liners.py in car-src/toyota-prius-2014
const liners = { file: 'liners' }, pair = n => [n, n + '_r'];
const ten = ['Size', '10 mm', 'check'], clip = ['Kind', 'Push clip'];
export default {
  wheelLiners: { ...liners, name: 'Front fender liners', nodes: pair('wheel_liner'), specs: [['Part number, left', '53876-47071, in place of 53876-47070'], ['Part number, right', '53875-47031, in place of 53875-47030'], ['Fasteners', '9 push clips, 1 larger clip, 1 pin clip, and 4 screws per side']] },
  linerCornerScrews: { ...liners, name: 'Fender liner front screws', nodes: pair('liner_corner_screw'), axis: [0, -1, 0], specs: [['Part number', '90159-60488'], ten, ['Quantity', '1 per side']] },
  linerCornerClips: { ...liners, name: 'Fender liner lower clips', nodes: pair('liner_corner_clip'), specs: [['Part number', '52161-16010 or 52161-02020', 'check'], clip, ['Quantity', '1 per side', 'check']] },
  linerClips: { ...liners, name: 'Fender liner clips', nodes: pair('liner_clips'), specs: [['Part number', '90467-10183'], clip, ['Quantity', '9 per side']] },
  linerPinClips: { ...liners, name: 'Fender liner pin clips', nodes: pair('liner_pin_clip'), specs: [['Part number, pin', '47749-58010', 'check'], ['Part number, holder', '53879-58010', 'check'], ['Turn', 'A quarter turn, then pull the pin out'], ['Quantity', '1 per side', 'check']] },
  linerScrews: { ...liners, name: 'Fender liner rear screws', nodes: pair('liner_screws'), specs: [['Part number, upper and inner', '90159-60602'], ['Part number, lower', '90159-60383'], ['Part number, upper nut', '90189-06006'], ['Part number, inner nut', '90189-06013'], ten, ['Quantity', '3 per side']] },
  frontMudStrips: { ...liners, name: 'Front mud strips', nodes: pair('front_mud_strip'), specs: [['Part number, left', '53852-47020', 'check'], ['Part number, right', '53851-47040', 'check']] },
  mudStripBolts: { ...liners, name: 'Front mud strip bolts', nodes: pair('mud_strip_bolts'), axis: [0, 0, -1], specs: [['Part number', '91673-A0616'], ten, ['Quantity', '3 per side']] },
  frontWheelHouses: { ...liners, name: 'Front wheel housings', nodes: pair('front_wheel_house') },
  rearWheelHouses: { ...liners, name: 'Rear wheel housings', nodes: pair('rear_wheel_house'), specs: [['Liner', 'None on a 2014 Prius Two'], ['Liner on other versions, left', '65638-47021', 'check'], ['Liner on other versions, right', '65637-47021']] },
  rearHouseFrontPlates: { ...liners, name: 'Rear wheel house front plates', nodes: pair('rear_house_front_plate'), specs: [['Fasteners', '1 clip and 1 screw per side']] },
  rearHouseFrontClips: { ...liners, name: 'Rear wheel house front plate clips', nodes: pair('rear_house_front_plate_clip'), specs: [['Quantity', '1 per side'], ['Reuse', 'No, fit new ones']] },
  rearHouseFrontScrews: { ...liners, name: 'Rear wheel house front plate screws', nodes: pair('rear_house_front_plate_screw'), axis: [0, -1, 0], specs: [['Quantity', '1 per side']] },
  rearHouseRearPlates: { ...liners, name: 'Panels behind the rear wheels', nodes: pair('rear_house_rear_plate'), specs: [['Clips in sight', '2 per side']] },
  rearHouseRearClips: { ...liners, name: 'Rear wheel panel clips', nodes: pair('rear_house_rear_clips'), specs: [clip, ['Quantity', '2 per side in sight']] },
};
