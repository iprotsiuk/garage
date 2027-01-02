// The rear suspension: axle beam, springs, shock absorbers, and what holds them. Shapes: rear.py in car-src/toyota-prius-2014
const rear = { file: 'rear' }, pair = n => [n, n + '_r'];
export default {
  rearAxleBeam: { ...rear, name: 'Rear axle beam', number: '42101-12171', nodes: ['rear_axle_beam'] },
  rearAxleBushings: { ...rear, name: 'Rear axle beam bushings', nodes: pair('rear_axle_bushing'), specs: [['Part number, car built from October 2013', '48725-47050'], ['Part number, car built before', '48725-47030'], ['Quantity', '2'], ['Outer diameter', '69 mm', 'check'], ['Length of the sleeve', '84 mm', 'check'], ['Mark on the bushing', '75° up from straight ahead']] },
  rearAxleBolts: { ...rear, name: 'Rear axle beam bolts', number: '90119-14131', nodes: pair('rear_axle_bolt'), specs: [['Quantity', '2'], ['Size', '19 mm', 'check'], ['Torque, car standing on its wheels', '100 ft-lb (135 N·m)']] },
  rearSprings: { ...rear, name: 'Rear springs', nodes: pair('rear_spring'), specs: [['Part number, car built from October 2013', '48231-12A91'], ['Part number, car built before', '48231-47140'], ['Quantity', '2'], ['Paint marks', 'To the rear, within 30°']] },
  rearSpringInsulatorsUpper: { ...rear, name: 'Rear spring insulators, upper', number: '48257-52010', nodes: pair('rear_spring_insulator_upper'), specs: [['Quantity', '2'], ['Gap from the stop to the end of the spring', '10 mm or less']] },
  rearSpringInsulatorsLower: { ...rear, name: 'Rear spring insulators, lower', number: '48258-52030', nodes: pair('rear_spring_insulator_lower'), specs: [['Quantity', '2']] },
  rearShocks: { ...rear, name: 'Rear shock absorbers', nodes: pair('rear_shock'), specs: [['Part number, if the old one is marked 48530-47260', '48530-80636', 'check'], ['Part number, if it is marked 48530-47080 or 48530-47140', '48530-80533', 'check'], ['KYB', '349035', 'check'], ['Quantity', '2'], ['Length, pushed in', '385 mm'], ['Length, pulled out', '606 mm']] },
  rearShockBolts: { ...rear, name: 'Rear shock absorber lower bolts', nodes: pair('rear_shock_bolt'), specs: [['Part number', '90119-A0327, in place of 90119-12393', 'check'], ['Quantity', '2'], ['Size', '17 mm', 'check'], ['Torque, car standing on its wheels', '66 ft-lb (90 N·m)']] },
  rearShockNuts: { ...rear, name: 'Rear shock absorber lower nuts', nodes: pair('rear_shock_nut'), specs: [['Part number', '90080-17221, in place of 90178-12009', 'check'], ['Quantity', '2'], ['Size', '17 mm', 'check'], ['Turn', 'The bolt, while the nut is held']] },
  rearShockBumpers: { ...rear, name: 'Rear spring bumpers and dust covers', number: '48341-75010', nodes: pair('rear_shock_bumper'), specs: [['Quantity', '2']] },
  rearShockMounts: { ...rear, name: 'Rear shock absorber upper mounts', number: '48755-12100', nodes: pair('rear_shock_mount'), specs: [['Quantity', '2']] },
  rearShockWashers: { ...rear, name: 'Rear shock absorber cushion washers', number: '90948-02159', nodes: pair('rear_shock_washer'), specs: [['Quantity', '2'], ['Rim', 'Down']] },
  rearShockLockNuts: { ...rear, name: 'Rear shock absorber lock nuts', nodes: pair('rear_shock_lock_nut'), specs: [['Part number', '94130-61200', 'check'], ['Quantity', '2'], ['Size', '17 mm, and 6 mm hex to hold the rod', 'check'], ['Torque', '18 ft-lb (25 N·m)'], ['Reuse', 'No, fit new ones'], ['Thread locker', 'Toyota 1324, Three Bond 1324, or equal']] },
  rearSuspensionMounts: { ...rear, name: 'Body mounts of the rear suspension', nodes: pair('rear_suspension_mount'), specs: [['Square nut for the axle beam bolt', '90173-14004', 'check']] },
  rearSuspensionBrace: { ...rear, name: 'Rear suspension brace', nodes: ['rear_suspension_brace'], specs: [['Part number', '53605-47021, in place of 53605-47020', 'check']] },
  rearBraceBolts: { ...rear, name: 'Rear suspension brace bolts', nodes: ['rear_brace_bolts'], specs: [['Quantity', '4'], ['Size', '14 mm', 'check'], ['Torque', '40 ft-lb (54 N·m)']] },
  rearHubBolts: { ...rear, name: 'Rear hub bolts', nodes: pair('rear_hub_bolts'), specs: [['Quantity', '4 per side'], ['Size', '14 mm', 'check'], ['Torque', '66 ft-lb (90 N·m)']] },
};
