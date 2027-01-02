// Small parts of the brakes that come off for new pads, the wheel nuts and covers, and the place for the jack at the rear. Shapes: brakes.py, build.py, and chassis.py in car-src/toyota-prius-2014. The larger brake parts are in underbody/
const brakes = { file: 'brakes' }, pair = n => [n, n + '_r'], nuts = [['Part number', '90942-01033'], ['Quantity', '5 per wheel'], ['Size', '21 mm'], ['Nut circle', '5 x 100 mm'], ['Torque', '76 ft-lb (103 N·m)']], grease = ['Grease', 'Lithium soap base glycol'];
export default {
  frontWheelNuts: { name: 'Front wheel nuts', nodes: pair('wheel_front_nuts'), specs: nuts },
  rearWheelNuts: { name: 'Rear wheel nuts', nodes: pair('wheel_rear_nuts'), specs: nuts },
  frontWheelCovers: { name: 'Front wheel covers', nodes: pair('wheel_front_cover') },
  rearWheelCovers: { name: 'Rear wheel covers', nodes: pair('wheel_rear_cover') },
  frontCaliperPistons: { ...brakes, name: 'Front brake caliper pistons', number: '47731-47060', nodes: ['front_caliper_piston'], specs: [['Goes back in', 'Pushed straight']] },
  rearCaliperPistons: { ...brakes, name: 'Rear brake caliper pistons', number: '47831-52050', nodes: ['rear_caliper_piston'], specs: [['Goes back in', 'Turned clockwise, never pushed']] },
  frontSlidePins: { ...brakes, name: 'Front brake caliper slide pins', nodes: ['front_slide_pins'], specs: [['Part number, No. 1, upper', '47715-52190'], ['Part number, No. 2, lower', '47715-12A10'], grease] },
  rearSlidePins: { ...brakes, name: 'Rear brake caliper slide pins', number: '47835-12150', nodes: ['rear_slide_pins'], specs: [['Quantity', '2 per side'], grease] },
  frontPadClips: { ...brakes, name: 'Front brake pad clips', nodes: ['front_pad_clips'], specs: [['Part number, fitting kit', '04947-42050'], ['Quantity', '4 per side'], ['Shapes', 'Two different ones, each has its place']] },
  rearPadClips: { ...brakes, name: 'Rear brake pad clips', nodes: ['rear_pad_clips'], specs: [['Part number, fitting kit', '04948-12060'], ['Quantity', '2 per side'], ['Shapes', 'The upper and the lower one differ']] },
  rearPadSprings: { ...brakes, name: 'Rear brake pad springs', nodes: ['rear_pad_springs'], specs: [['Quantity', '2 per side'], ['Replace', 'With every set of pads']] },
  rearJackPoint: { file: 'chassis', name: 'Jack point, rear', nodes: ['rear_jack_point'] },
};
