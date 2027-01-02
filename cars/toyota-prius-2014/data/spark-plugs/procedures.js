// The coils and the spark plugs, out and back in. Order of work, wrench, torques, and what to do afterward: repair manual of the 2014 Prius, "Ignition Coil And Spark Plug" and "Initialization"
const pull = (a, b) => ({ kind: 'pull', out: [a, b] }), fit = (a, b) => ({ kind: 'fit', out: [a, b] });
const top = { from: [-.4, 14.6, 7.6], at: [-1.4, 7.7, 1.2] }, button = { from: [.2, 9.2, -10.6], at: [1.75, 8.1, -7.3] };
const out = { plug: [[0, .05, -.2], [0, .8, -.7]], bolt: [[0, .2, -.03], [0, 1.2, .3]], coil: [[0, .98, -.17], [0, 3.2, .4]], spark: [[0, 1.48, -.26], [0, 3.6, .4]] };      // along the wells, which lean back
const seeThrough = ['headCover', 'camshaftHousing', 'cylinderHead'];
const held = up => ({ parts: ['sparkPlugs'], pivot: [-1.39, 6.74, 1.41], axis: [1, 0, 0], deg: 0, move: up ? [0, 2.1, -.3] : [0, 0, 0] });      // above the wells, to look at
const plugTools = ['sparkSocket14', 'extension'], dropped = 'Don’t use a plug that was dropped.';

export default {
  removeCoils: { name: 'Take the ignition coils out', safety: ['cold', 'highVoltage'], steps: [
    { part: 'ignitionCoilPlugs', do: 'Press the tab and pull the connector off each coil.', tools: [], specs: [['Quantity', '4']], stuck: ['Pull on the connector, not on the wires.'], view: top, motion: pull(...out.plug), removes: ['ignitionCoilPlugs'], was: { ignitionCoilPlugs: [-1.1, 7.92, 0.83] } },
    { part: 'ignitionCoilBolts', do: 'Take out the bolt of each coil.', tools: ['socket10?', 'extension', 'ratchet'], specs: [['Quantity', '4']], view: top, motion: pull(...out.bolt), removes: ['ignitionCoilBolts'], was: { ignitionCoilBolts: [-1.69, 7.96, 1.19] } },
    { part: 'ignitionCoils', do: 'Twist each coil a little to free it, then pull it straight out of its well. Keep the coils in order.', tools: [], specs: [['Quantity', '4']], stuck: ['Don’t damage the seal around the top of the well.', 'Oil in a well means that its seal leaks.'], view: top, motion: pull(...out.coil), removes: ['ignitionCoils'], was: { ignitionCoils: [-1.44, 7.46, 1.23] } },
  ] },
  removeSparkPlugs: { name: 'Take the old spark plugs out', safety: ['cold', 'openEngine'], steps: [
    { part: 'sparkPlugs', do: 'Look into the wells with a flashlight and blow out any dirt.', tools: ['airBlower', 'glasses', 'flashlight'], stuck: ['Dirt that stays in a well falls into the cylinder when the plug comes out.'], view: top, seeThrough, was: { sparkPlugs: [-1.39, 6.74, 1.41] } },
    { part: 'sparkPlugs', do: 'Unscrew the plugs and lift them out with the socket.', tools: [...plugTools, 'ratchet'], specs: [['Quantity', '4']], stuck: ['If one is tight, turn it back a little, then out again. Never force it.'], view: top, seeThrough, motion: pull(...out.spark), removes: ['sparkPlugs'], was: { sparkPlugs: [-1.39, 6.74, 1.41] } },
  ] },
  fitSparkPlugs: { name: 'Fit the new spark plugs', safety: ['cold', 'openEngine'], supplies: ['4 spark plugs'], steps: [
    { part: 'sparkPlugs', do: 'Compare the number on an old plug with the new ones. If they differ, find out which plug this engine takes before you go on.', tools: ['flashlight'], specs: [['Part number', '90919-01275'], ['Number on the plug', 'SC16HR11', 'check']], stuck: ['The engine may have been replaced, or the plugs changed for another type.'], view: top, pose: held(true), fits: ['sparkPlugs'], was: { sparkPlugs: [-1.39, 6.74, 1.41] } },
    { part: 'sparkPlugs', do: 'Look at the gap of each new plug.', tools: ['flashlight'], specs: [['Gap, new', '0.039 to 0.043 in (1.0 to 1.1 mm)', 'check']], stuck: [dropped, 'Don’t bend the tip or scrape it. If the gap is wrong, use another plug.'], view: top, was: { sparkPlugs: [-1.39, 6.74, 1.41] } },
    { part: 'sparkPlugs', do: 'Lower each plug into its well in the socket. Turn it in by hand, with only the extension, until it seats.', tools: plugTools, specs: [['Quantity', '4']], stuck: ['If it binds, stop, take it out, and start again. A crossed thread ruins the cylinder head.'], view: top, seeThrough, pose: held(false), was: { sparkPlugs: [-1.39, 6.74, 1.41] } },
    { part: 'sparkPlugs', do: 'Tighten each plug.', tools: [...plugTools, 'torqueFt'], specs: [['Torque', '15 ft-lb (20 N·m)']], stuck: ['Pull the socket straight up afterward. Check that it left no rubber on the plug.'], view: top, seeThrough, was: { sparkPlugs: [-1.39, 6.74, 1.41] } },
  ] },
  fitCoils: { name: 'Put the ignition coils back', safety: ['highVoltage'], steps: [
    { part: 'ignitionCoils', do: 'Push each coil straight down onto its plug until it sits on the engine.', tools: [], specs: [['Quantity', '4']], stuck: ['Don’t damage the seal around the top of the well.'], view: top, motion: fit(...out.coil), fits: ['ignitionCoils'], was: { ignitionCoils: [-1.44, 7.46, 1.23] } },
    { part: 'ignitionCoilBolts', do: 'Start the bolts by hand, then tighten them.', tools: ['socket10?', 'extension', 'torqueFt'], specs: [['Quantity', '4'], ['Torque', '7 ft-lb (10 N·m)']], view: top, motion: fit(...out.bolt), fits: ['ignitionCoilBolts'], was: { ignitionCoilBolts: [-1.69, 7.96, 1.19] } },
    { part: 'ignitionCoilPlugs', do: 'Push the connector onto each coil until it clicks.', tools: [], specs: [['Quantity', '4']], view: top, motion: fit(...out.plug), fits: ['ignitionCoilPlugs'], was: { ignitionCoilPlugs: [-1.1, 7.92, 0.83] } },
  ] },
  afterSparkPlugs: { name: 'Try the engine', safety: ['fumes', 'selfStart'], steps: [
    { part: 'startButton', do: 'In P, hold the brake pedal and turn the car on. Let the engine run and listen to it.', tools: [], specs: [['Check', 'It runs evenly, and no warning light stays on']], stuck: ['If it shakes or the engine light comes on, turn the car off and check the connectors of the coils.', 'If it still runs badly, or a trouble code was stored before the job, have a shop reset the learned values and do the idle learning with a scan tool.'], view: button, area: 'cabin', was: { startButton: [1.82, 8.08, -7.27] } },
  ] },
};
