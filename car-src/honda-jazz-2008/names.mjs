// Which 3D file and which object a mesh of the model goes to. Object names are the part ids in small letters, with _r for the car's right.
const F = {
  engine: 'block bearingBridge head valveCover rocker chainCase sump oilCap dipstick oilFilter intake injectors throttle exhaustManifold alternator waterPump egr compressor belt pulley thermostat starter coils engineMount',
  gearbox: 'gearCase gbDowel14 gbCableBracket gbHarnessStay gbCableBracketBolt gbBreatherBracket gbBreatherBracketBolt gbBreatherClip gbJointBolt gbHanger gbPipeClip gbSealingScrew gbWasher14 gbDrain gbWasher20 gbFiller gbWasher18 gbMountStud gbShiftCover gbShiftCoverBolt gbDustCover gbBreather gbBreatherPlug gbBreatherClamp gbInnerJoint gbShaftSetRing gbShaftBar gbShaftBoot gbShaftStopRing gbOuterJoint gbBootBand gbTripodClip gbShaftDamper gbHeatCover gbHeatCoverBolt',
  bay: 'radiator battery servo airbox washerBottle horn fuseBox fuseCover loom ecu absUnit bonnetSeal hingeCovers bonnetStayClip splashShield',
  under: 'brakePipes brakeF strut lowerArm rack subframe subframeWeight brakeR rearBeam rearSpring tank exhaust handbrake eps innerFender spareWheel toolKit',
  cabin: 'dash glovebox cluster radio heater steering pedals lever console seats seatFootCovers magic beltAdjuster rearSillTrim bootTrim bootFloor roofLining sunvisors grabHandles ceilingLamp mapLamp centreMirror doorTrim impactSensor carpet floorMats bonnetRelease pillarTrim sillTrim seatBelts',
}
const FILE = Object.fromEntries(Object.entries(F).flatMap(([f, l]) => l.split(' ').map(id => [id, f])))
const TAPS = { 'carpet': 'carpet', 'floor-mats': 'floorMats', 'bonnet-release': 'bonnetRelease', 'bonnet-lever': 'bonnetRelease', 'pillar-trim': 'pillarTrim', 'b-pillar-trim': 'pillarTrim', 'kick-moulding': 'sillTrim', 'kick-panel': 'sillTrim', 'front-sill-trim': 'sillTrim', 'seat-belt': 'seatBelts', 'abs-unit': 'absUnit', 'abs-plug': 'absUnit', 'abs-nuts': 'absUnit' }
const SKIP = new Set(['front-label', 'ac-label', 'jacking-point'])
/** Made for both sides, so that each side is an object of its own */
const PAIR = new Set('wheel brakeF brakeR strut lowerArm rearSpring innerFender impactSensor sunvisors beltAdjuster gbOuterJoint gbInnerJoint gbShaftBar gbShaftBoot gbBootBand gbShaftSetRing gbShaftStopRing gbTripodClip seatBelts pillarTrim'.split(' '))
/** Names that say more than the ids of the model */
const ALIAS = { brakeF: 'frontBrakes', brakeR: 'rearBrakes', magic: 'rearSeats', seats: 'frontSeats', servo: 'brakeServo', sump: 'oilPan', lever: 'gearLever', head: 'cylinderHead', eps: 'powerSteering', rack: 'steeringRack', block: 'cylinderBlock', loom: 'engineLoom', strut: 'frontStrut', tank: 'fuelTank', belt: 'accessoryBelt', pulley: 'crankPulley', egr: 'egrValve', steering: 'steeringWheel' }
export const snake = s => s.replace(/[A-Z]/g, c => '_' + c.toLowerCase())
const side = mid => (mid[2] > 0 ? '_r' : '')
const one = (file, name, pair) => ({ file, node: mid => name + (pair ? side(mid) : '') })
const lum = m => (m.color ? (m.color[0] + m.color[1] + m.color[2]) / 3 : 1)
export function place(e, m, b) {
  if (SKIP.has(e.name)) return null
  let id = e.id
  if (id === 'wheel') {
    const tyre = !m.metal && lum(m) < 0.05
    return { file: 'base', node: mid => `${tyre ? 'tire' : 'wheel'}_${mid[0] > 0 ? 'front' : 'rear'}${side(mid)}` }
  }
  if (id === 'body') {
    const P = { FL: 'front_door', FR: 'front_door_r', RL: 'rear_door', RR: 'rear_door_r', bonnet: 'bonnet', boot: 'tailgate' }[e.panel]
    if (P) { const r = P.endsWith('_r') ? '_r' : '', q = P.replace('_r', ''); return one('body', e.name === 'door-glass' ? q.replace('door', 'window') + r : e.name === 'handle' ? q + '_handle' + r : e.name === 'rear-wiper' ? 'rear_wiper' : q === 'tailgate' && m.tr ? 'tailgate_glass' : P) }
    if (e.name === 'bumper-cover') return { file: 'body', node: mid => (mid[0] > 0 ? 'front_bumper' : 'rear_bumper') }
    if (e.name.startsWith('lamp-')) return one('body', 'headlight', true)
    const across = b[2] < 0 && b[5] > 0, near = across ? 0 : Math.min(Math.abs(b[2]), Math.abs(b[5])), paint = m.type === 'MeshPhysicalMaterial' && m.metal === 0.5
    if (across && b[0] > 1.4 && b[3] > 1.6 && b[1] > 0.5 && b[4] < 0.9 && !paint) return one('body', 'grille')
    if (across && b[0] > 1.4 && b[4] < 0.9) return one('body', 'front_bumper')
    if (!paint && b[0] > 1.2 && b[1] > 0.52 && b[4] < 1.05 && near > 0.28) return one('body', 'headlight', true)
    if (!paint && b[3] < -1.4 && b[1] > 0.55 && b[4] < 1.25 && near > 0.4) return one('body', 'tail_light', true)
    if (m.tr && m.type === 'MeshPhysicalMaterial') return one('body', across ? 'windscreen' : 'side_glass', !across)
    if (across && b[0] < -1.85 && b[3] < -1.2 && b[4] < 0.85) return one('body', 'rear_bumper')
    return one('body', 'body_shell')
  }
  if (id === 'rocker') return one('engine', 'cylinder_head') // only the heads of its bolts show
  if (id === 'magic' && b[1] > 1.2) return one('cabin', 'roof_lining') // the cover of the middle belt's reel
  if (id === 'impactSensor') return { file: 'cabin', node: mid => (mid[0] > 1 ? 'front_impact_sensor' : 'side_impact_sensor') + side(mid) }
  if (id === 'fuelFlap' || id === 'fuelCap') return one('body', snake(id))
  if (!id) { id = TAPS[e.name]; if (!id) return one('frame', 'inner_body') }
  if (/^fr[A-Z]/.test(id)) return one('frame', 'underframe')
  if (id === 'doorTrim') { const [q, r] = { FL: ['front_', ''], FR: ['front_', '_r'], RL: ['rear_', ''], RR: ['rear_', '_r'] }[e.panel]; return one('cabin', q + 'door_trim' + r) }
  if (e.name === 'wiring' && id !== 'loom') return one('bay', 'engine_wiring')
  return one(FILE[id] ?? (console.warn('no file for', id), 'bay'), snake(ALIAS[id] ?? id.replace(/^gb/, 'gearbox')), PAIR.has(id))
}
