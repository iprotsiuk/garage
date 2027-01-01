export default {
  openAmpBay: {
    name: 'Open the amplifier bay', safety: [],
    steps: [
      { do: 'Switch the radio and the ignition off.', tools: [], stuck: ['Lower the soft top if you need more room behind the seats.'], view: { from: [0.9, 1.57, -25.01], at: [0.15, -0.48, -20.61] } },
      { part: 'speaker_amp_cover', do: 'Unclip the amplifier cover and take it off.', tools: ['flashlight', 'trimTool'], specs: [['Location', 'Back of the windbreaker, in the middle'], ['Tabs', '5', 'check']], stuck: ['Work the trim tool in at one edge and free the tabs one by one.', 'If the cover is already missing, go on.'], view: { from: [0.9, 1.57, -25.01], at: [0.15, -0.48, -20.61] }, motion: { kind: 'pull', out: [[0, 0.05, -0.3], [0, 0.7, -1.4]] }, removes: ['speaker_amp_cover'], was: { speaker_amp_cover: [0.17, -0.39, -20.69] } },
      { part: 'speaker_car_connector', do: 'Press the latch and pull the white 6-wire connector apart.', tools: [], specs: [['Location', 'Next to the amplifier']], stuck: ['Pull on the connector, not on the wires.', 'Look for bent, green or pushed-back terminals.'], view: { from: [-0.7, 0.47, -22.71], at: [-0.25, -0.63, -20.66] }, was: { speaker_car_connector: [-0.31, -0.58, -20.68] } },
    ],
  },
  closeAmpBay: {
    name: 'Close the amplifier bay', safety: [],
    steps: [
      { part: 'speaker_car_connector', do: 'Push the 6-wire connector together until it clicks.', tools: [], stuck: ['Pull lightly on both halves. They must stay together.'], view: { from: [-0.7, 0.47, -22.71], at: [-0.25, -0.63, -20.66] }, was: { speaker_car_connector: [-0.31, -0.58, -20.68] } },
      { part: 'speaker_amp_cover', do: 'Clip the amplifier cover back on.', specs: [['Tabs', '5', 'check']], stuck: ['Keep the wires clear of the edge.'], view: { from: [0.9, 1.57, -25.01], at: [0.15, -0.48, -20.61] }, motion: { kind: 'fit', out: [[0, 0.05, -0.3], [0, 0.7, -1.4]] }, fits: ['speaker_amp_cover'], was: { speaker_amp_cover: [0.17, -0.39, -20.69] } },
    ],
  },
  openEndCovers: {
    name: 'Open the end covers', safety: [],
    steps: [
      { part: 'speaker_end_cover_L', do: 'Unclip the cover at the driver’s end.', tools: ['trimTool'], specs: [['Location', 'Back of the windbreaker, under the speaker']], stuck: ['Free one edge first, then swing the cover off.', 'If a cover is already missing, go on.'], view: { from: [5.4, 0.77, -23.61], at: [4.95, -0.53, -20.66] }, seeThrough: ['rearWheelhouse', 'rearWheelhouseR', 'softTopWell', 'softTopWellR'], motion: { kind: 'pull', out: [[0, 0.05, -0.3], [0, 0.7, -1.4]] }, removes: ['speaker_end_cover_L'], was: { speaker_end_cover_L: [5.04, -0.51, -20.64] } },
      { part: 'speaker_end_cover_R', do: 'Unclip the cover at the passenger’s end.', tools: ['trimTool'], specs: [['Location', 'Back of the windbreaker, under the speaker']], stuck: ['Free one edge first, then swing the cover off.'], view: { from: [-5.4, 0.77, -23.61], at: [-4.95, -0.53, -20.66] }, seeThrough: ['rearWheelhouse', 'rearWheelhouseR', 'softTopWell', 'softTopWellR'], motion: { kind: 'pull', out: [[0, 0.05, -0.3], [0, 0.7, -1.4]] }, removes: ['speaker_end_cover_R'], was: { speaker_end_cover_R: [-5.04, -0.51, -20.64] } },
      { part: 'speaker_plug_L', do: 'Unplug both 2-wire speaker connectors.', tools: [], specs: [['Location', 'One at each end']], stuck: ['Press the latch and pull on the connector.'], view: { from: [5.4, 0.77, -23.61], at: [4.95, -0.53, -20.66] }, seeThrough: ['rearWheelhouse', 'rearWheelhouseR', 'softTopWell', 'softTopWellR'], was: { speaker_plug_L: [4.82, -0.67, -20.65] } },
    ],
  },
  closeEndCovers: {
    name: 'Close the end covers', safety: [],
    steps: [
      { part: 'speaker_plug_L', do: 'Plug in both 2-wire speaker connectors.', specs: [['Location', 'One at each end']], stuck: ['Push until the latch clicks.'], view: { from: [5.4, 0.77, -23.61], at: [4.95, -0.53, -20.66] }, seeThrough: ['rearWheelhouse', 'rearWheelhouseR', 'softTopWell', 'softTopWellR'], was: { speaker_plug_L: [4.82, -0.67, -20.65] } },
      { part: 'speaker_end_cover_L', do: 'Clip on the cover at the driver’s end.', tools: [], stuck: ['Keep the wires inside the cover.'], view: { from: [5.4, 0.77, -23.61], at: [4.95, -0.53, -20.66] }, seeThrough: ['rearWheelhouse', 'rearWheelhouseR', 'softTopWell', 'softTopWellR'], motion: { kind: 'fit', out: [[0, 0.05, -0.3], [0, 0.7, -1.4]] }, fits: ['speaker_end_cover_L'], was: { speaker_end_cover_L: [5.04, -0.51, -20.64] } },
      { part: 'speaker_end_cover_R', do: 'Clip on the cover at the passenger’s end.', tools: [], stuck: ['Keep the wires inside the cover.'], view: { from: [-5.4, 0.77, -23.61], at: [-4.95, -0.53, -20.66] }, seeThrough: ['rearWheelhouse', 'rearWheelhouseR', 'softTopWell', 'softTopWellR'], motion: { kind: 'fit', out: [[0, 0.05, -0.3], [0, 0.7, -1.4]] }, fits: ['speaker_end_cover_R'], was: { speaker_end_cover_R: [-5.04, -0.51, -20.64] } },
    ],
  },
  wireDoorSignal: {
    name: 'Connect the door speaker signal', supplies: ['2 RCA cables', 'Crimp connectors', 'Heat-shrink tubing'], safety: ['speakerWires'],
    steps: [
      { part: 'dash_radio_plug', do: 'Unplug the car’s radio connector.', specs: [['Location', 'Behind the radio']], stuck: ['Take a picture of the wires first.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
      { part: 'dash_radio_plug', do: 'Separate the radio’s speaker wires from the black, green, red and white car wires.', tools: ['crimper'], specs: [['Car wires', 'Black, green, red, white'], ['Check', 'Color at the car’s connector, not at the adapter']], stuck: ['The adapter may use other colors. Follow each wire to its place in the car’s connector.', 'The thick black wire is the ground. Leave it connected.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
      { part: 'dash_radio_plug', do: 'Insulate the end of every radio speaker wire on its own.', tools: ['crimper'], specs: [['Wires', 'Up to 8']], stuck: ['No two ends may touch each other or metal.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
      { part: 'dash_radio_plug', do: 'Connect the front left RCA output to the black and green car wires.', tools: ['crimper'], specs: [['Center', 'Black', 'check'], ['Shield', 'Green', 'check']], stuck: ['Use an RCA cable with one end cut off and stripped.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
      { part: 'dash_radio_plug', do: 'Connect the front right RCA output to the red and white car wires.', tools: ['crimper'], specs: [['Center', 'Red', 'check'], ['Shield', 'White', 'check']], stuck: ['Keep the cable away from the power wires. That prevents hum.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
    ],
  },
  wireRearSignal: {
    name: 'Connect the windbreaker signal', supplies: ['1 RCA cable', 'Crimp connectors', 'Heat-shrink tubing'], safety: ['speakerWires'],
    steps: [
      { part: 'dash_radio_plug', do: 'Unplug the car’s radio connector.', specs: [['Location', 'Behind the radio']], stuck: ['Skip this if it’s already unplugged.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
      { part: 'dash_radio_plug', do: 'Separate the blue/yellow, yellow, green/orange and green/black car wires from everything they are joined to.', tools: ['crimper'], specs: [['Wires', '4'], ['Check', 'Color at the car’s connector, not at the adapter']], stuck: ['Insulate the end of each radio speaker wire on its own.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
      { part: 'dash_radio_plug', do: 'Connect one rear RCA output to the blue/yellow and yellow wires.', tools: ['crimper'], specs: [['Center', 'Blue/yellow', 'check'], ['Shield', 'Yellow', 'check']], stuck: ['Use only one rear output. The windbreaker plays the same sound on both sides.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
      { part: 'dash_radio_plug', do: 'Insulate the green/orange and green/black wires. Leave them unconnected.', tools: ['crimper'], specs: [['Wires', '2']], stuck: ['They are joined to the other two inside the windbreaker.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
      { part: 'dash_radio_plug', do: 'Plug the car’s radio connector in.', stuck: ['Push until it clicks.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
    ],
  },
  wireTurnOn: {
    name: 'Connect the turn-on wire', supplies: ['Crimp connector'], safety: [],
    steps: [
      { part: 'dash_radio_plug', do: 'Find the light green/black wire at the car’s radio connector.', specs: [['Goes to', 'Audio relay']], stuck: ['Follow it through the adapter.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
      { part: 'dash_radio_plug', do: 'Join it to the radio’s amplifier turn-on wire.', tools: ['crimper'], specs: [['Radio wire', 'Usually blue/white', 'check']], stuck: ['Check the label on the wire or the radio’s wiring diagram.', 'Don’t use a wire that has power with the radio off. It drains the battery.'], view: { from: [-2, 3.252, -11.402], at: [0, -0.798, -11.702] }, was: { dash_radio_plug: [0.29, -0.91, -10.54] } },
    ],
  },
  replaceAudioFuse: {
    name: 'Replace the audio fuse', supplies: ['20 A fuse'], safety: [],
    steps: [
      { do: 'Switch the ignition off and pull the AUDIO fuse.', tools: ['fusePuller'], specs: [['Fuse', '20 A, AUDIO'], ['Location', 'Cabin fuse box, driver’s side']], stuck: ['The cover shows where each fuse sits.'], view: { from: [3.6, -1.2, -14.2], at: [4.9, -2.9, -8.0] } },
      { do: 'Push in a new fuse of the same rating.', tools: [], specs: [['Rating', '20 A']], stuck: ['Never fit a larger fuse.', 'If the new fuse blows too, a wire or an amplifier has a short circuit.'], view: { from: [3.6, -1.2, -14.2], at: [4.9, -2.9, -8.0] } },
    ],
  },
  replaceAudioRelay: {
    name: 'Replace the audio relay', supplies: ['Audio relay'], safety: [],
    steps: [
      { do: 'Find the audio relay.', tools: ['trimTool', 'phillips?'], specs: [['Location', 'Behind the center lower panel', 'check'], ['Wire colors', 'Red, blue/orange, light green/black, black']], stuck: ['Several relays sit side by side. Go by the wire colors.'], view: { from: [-2.4, -0.037, -16.698], at: [-0.5, -2.237, -11.498] } },
      { do: 'Unplug the relay and slide it off its bracket.', specs: [['Terminals', '4']], stuck: ['Press the latch on the connector.'], view: { from: [-2.4, -0.037, -16.698], at: [-0.5, -2.237, -11.498] } },
      { do: 'Slide the new relay on and plug it in.', specs: [['Terminals', '4']], stuck: ['The new relay must match the old one.'], view: { from: [-2.4, -0.037, -16.698], at: [-0.5, -2.237, -11.498] } },
    ],
  },
  cleanAudioGround: {
    name: 'Clean the ground point', safety: [],
    steps: [
      { do: 'Find the ground point of the audio system.', specs: [['Location', 'Low behind the center panel, passenger’s side', 'check'], ['Wire', 'Black']], stuck: ['The radio uses the same point.'], view: { from: [-2.4, -0.037, -16.698], at: [-0.5, -2.237, -11.498] } },
      { do: 'Remove the bolt and clean the terminal and the metal under it.', tools: ['socket10?', 'ratchet', 'wireBrush'], stuck: ['Both must be bright metal.'], view: { from: [-2.4, -0.037, -16.698], at: [-0.5, -2.237, -11.498] } },
      { do: 'Fit the terminal and tighten the bolt.', tools: ['socket10?', 'ratchet'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['The terminal must not turn by hand.'], view: { from: [-2.4, -0.037, -16.698], at: [-0.5, -2.237, -11.498] } },
    ],
  },
  replaceWindbreakerAmp: {
    name: 'Replace the amplifier', safety: [],
    steps: [
      { part: 'speaker_amp_plug', do: 'Unplug the wide white connector from the amplifier.', tools: [], stuck: ['Rock it gently from side to side. Don’t pull on the wires.'], view: { from: [0.55, 0.67, -23.41], at: [0.5, -0.53, -20.61] }, was: { speaker_amp_plug: [0.68, -0.82, -20.61] } },
      { part: 'speaker_amp_screw', do: 'Remove the screw at the corner of the circuit board.', tools: ['phillips'], specs: [['Screws', '1', 'check']], stuck: ['Check for more screws before you pull.'], view: { from: [0.55, 0.67, -23.41], at: [0.5, -0.53, -20.61] }, motion: { kind: 'turn', deg: -720, lift: 0.4 }, removes: ['speaker_amp_screw'], was: { speaker_amp_screw: [1.11, -0.83, -20.52] } },
      { part: 'speaker_amp', do: 'Lift the old amplifier out.', specs: [['Part number', 'NE02-66-92XB', 'check']], stuck: ['Tilt the connector side out first.'], view: { from: [0.55, 0.67, -23.41], at: [0.5, -0.53, -20.61] }, motion: { kind: 'pull', out: [[0, 0.05, -0.3], [0, 0.7, -1.4]] }, removes: ['speaker_amp'], was: { speaker_amp: [0.71, -0.43, -20.62] } },
      { part: 'speaker_amp', do: 'Set the new amplifier in place.', specs: [['Part number', 'NE02-66-92XB', 'check']], stuck: ['Compare the connector with the old one first.'], view: { from: [0.55, 0.67, -23.41], at: [0.5, -0.53, -20.61] }, motion: { kind: 'fit', out: [[0, 0.05, -0.3], [0, 0.7, -1.4]] }, fits: ['speaker_amp'], was: { speaker_amp: [0.71, -0.43, -20.62] } },
      { part: 'speaker_amp_screw', do: 'Fit the screw.', tools: ['phillips'], stuck: ['Tighten it only until it’s snug. It goes into plastic.'], view: { from: [0.55, 0.67, -23.41], at: [0.5, -0.53, -20.61] }, motion: { kind: 'turn', deg: 720 }, fits: ['speaker_amp_screw'], was: { speaker_amp_screw: [1.11, -0.83, -20.52] } },
      { part: 'speaker_amp_plug', do: 'Push the wide connector on.', tools: [], stuck: ['It must sit flat along its whole length.'], view: { from: [0.55, 0.67, -23.41], at: [0.5, -0.53, -20.61] }, was: { speaker_amp_plug: [0.68, -0.82, -20.61] } },
    ],
  },
  replaceWindbreakerSpeaker: {
    name: 'Replace the speaker', safety: [],
    steps: [
      { part: 'speaker_grille_L', do: 'Pry off the grille over the failed speaker.', tools: ['trimTool'], specs: [['Held by', 'Clips', 'check'], ['Side', 'The side that failed']], stuck: ['Start at the edge next to the lid.', 'Put tape on the plastic to protect it.'], view: { from: [4, 1.57, -17.41], at: [4.4, 0.47, -20.41] }, motion: { kind: 'pull', out: [[0, 0.1, 0.2], [0, 0.95, 1.4]] }, removes: ['speaker_grille_L'], was: { speaker_grille_L: [4.35, 0.69, -20.34] } },
      { part: 'speaker_driver_L', do: 'Remove the screws and lift the speaker out.', tools: ['phillips?'], specs: [['Screws', '4', 'check'], ['Size', '2 in', 'check']], stuck: ['Feed its wire out with it.', 'Don’t touch the cone.'], view: { from: [4, 1.57, -17.41], at: [4.4, 0.47, -20.41] }, motion: { kind: 'pull', out: [[0, 0.06, 0.12], [0, 0.12, 0.25]] }, removes: ['speaker_driver_L'], was: { speaker_driver_L: [4.53, 0.18, -20.53] } },
      { part: 'speaker_driver_L', do: 'Set the new speaker in and tighten the screws evenly.', tools: ['phillips?'], specs: [['Torque', 'No value given. Snug, by hand'], ['Screws', '4', 'check'], ['Resistance', 'Same as the old speaker']], stuck: ['Feed the wire through first.', 'The other speaker still works. Measure it for the right resistance.'], view: { from: [4, 1.57, -17.41], at: [4.4, 0.47, -20.41] }, motion: { kind: 'fit', out: [[0, 0.06, 0.12], [0, 0.12, 0.25]] }, fits: ['speaker_driver_L'], was: { speaker_driver_L: [4.53, 0.18, -20.53] } },
      { part: 'speaker_grille_L', do: 'Press the grille on.', tools: [], stuck: ['Push along the whole edge.'], view: { from: [4, 1.57, -17.41], at: [4.4, 0.47, -20.41] }, motion: { kind: 'fit', out: [[0, 0.1, 0.2], [0, 0.95, 1.4]] }, fits: ['speaker_grille_L'], was: { speaker_grille_L: [4.35, 0.69, -20.34] } },
    ],
  },
};
