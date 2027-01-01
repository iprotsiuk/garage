import parts from './parts.js';
const look = [.03, -1, -.4], system = 'Fuse box under the dash', box = ['cabin_fuse_box'];
const fuse = id => ({ node: parts[id].nodes[0], note: parts[id].specs[0][1] });

export default {
  cabinFuses: { name: 'All fuses under the dash', system, look, with: [...box, ...Object.values(parts).filter(p => p.specs && p.nodes[0] !== 'obd_port').flatMap(p => p.nodes)], does: 'The box faces the floor. Crouch at the driver’s door and look straight up to the right of the parking brake pedal. Press the tab at the rear end of the cover to take it off. Click a fuse to see what it protects.', legs: [{ path: ['cabin_fuse_box'] }] },
  obd: { name: 'OBD-II port', system, look: [.05, -.6, -1], with: [...box, 'obd_panel', 'tire_reset_switch'], does: 'If a scan tool gets no power from the port, check this fuse.', legs: [{ path: [fuse('cabinObd'), 'obd_port'] }] },
};
