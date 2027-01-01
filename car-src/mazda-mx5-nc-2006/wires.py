"""The wiring, wire by wire. Colors, ends and fuses: the wiring diagrams of the 2006 MX-5 2.0 (North America). Where a wire runs between its ends is an estimate: it follows the harnesses that can be seen in the engine bay, the left sill and the tunnel."""
from lib import *
C={'B':(.012,.012,.013),'BR':(.15,.05,.02),'G':(.01,.2,.05),'GY':(.25,.27,.29),'L':(.015,.09,.45),'LG':(.2,.55,.05),'O':(.8,.2,.012),'P':(.8,.25,.38),'R':(.55,.023,.018),'V':(.15,.06,.33),'W':(.9,.9,.86),'Y':(.86,.55,.012)}
# the ways the harnesses take
R=dict(
 bay=[(4.9,5.6,1.7),(5.6,6.7,1.1),(6.05,7.0,.3),(6.2,7.15,-.9),(6.3,7.2,-2.2),(6.25,7.1,-3.4),(6.1,6.4,-4.5),(6.1,5.5,-5.6)],
 front=[(4.0,5.7,2.8),(3.5,6.3,4.0),(2.4,6.62,4.55),(0,6.7,4.62),(-2.4,6.6,4.5),(-3.4,6.4,3.9)],
 back=[(6.5,4.2,-6.3),(7.0,2.8,-8.2),(7.05,2.75,-12),(7.0,2.75,-16),(6.2,3.8,-18.2),(5.9,6.0,-20.2),(5.9,6.3,-23),(5.8,6.4,-27)],
 cross=[(5.4,5.9,-28.2),(3,5.6,-28.9),(0,5.5,-29.1),(-3,5.6,-28.9),(-5.4,5.9,-28.2)],
 dash=[(5.5,6.1,-7.2),(3.0,6.2,-7.5),(0,6.2,-7.6),(-3.0,6.2,-7.5),(-5.5,6.1,-7.2)],
 tunnel=[(.7,5.6,-8.2),(.8,3.6,-8.8),(.85,2.6,-11),(.85,2.6,-14),(.85,2.7,-17.2),(2.2,4.6,-18.6),(3.4,6.4,-18.85)],
 door=[(6.4,5.6,-6.4),(6.95,5.6,-7.1),(7.05,5.5,-8.2)],
 engine=[(3.8,5.5,1.0),(3.3,5.9,-.4),(3.0,6.6,-1.3)])
FB,CF=(4.3,5.38,1.9),(6.0,4.4,-6.8); K=(6.1,5.5,-5.6)
IG,COL,PCM,FL=(3.1,7.35,-9.0),(3.5,7.0,-9.3),(1.6,4.95,4.25),(5.15,6.3,-7.65)
G=dict(front_l=(5.2,6.3,2.6),front_r=(-5.2,6.3,2.4),dash=(5.9,5.0,-6.0),middle=(.8,4.9,-7.4),rear=(4.6,5.2,-27.6),shelf=(3.2,6.0,-18.9),body=(-4.0,5.6,.6),tunnel=(.8,2.65,-12.8),cowl=(3.4,7.2,-4.4))
ENG=[(3.2,5.0,3.3),(3.8,5.5,1.0),(3.3,5.9,-.4)]; TOP=[(2.7,7.0,-.7),(1.2,7.75,-.5)]; ABS=(-3.5,6.25,-1.28); KM,SOCK=(5.75,6.0,-8.0),(5.45,5.1,-8.25); CZ=(-.62,-1.58,-2.54,-3.5)
RIGHT=[(-4.4,6.5,2.6),(-5.0,6.8,1.0),(-4.7,6.8,-.9),ABS]                          # from the front harness to the stability control unit
def r(name,a=0,b=None): return R[name][a:b]
def back(name,a=0,b=None): return R[name][a:b][::-1]
mir=lambda p:[(-x,y,z) for x,y,z in p]
# id, name, colors, runs from, runs to, carries, fuse, points
W=[
 # ---- battery, charging, starting
 ('battery','Battery cable to the fuse box','B','Battery positive terminal','Engine bay fuse box','12 V, always on','',[(-1.3,6.78,2.72),(-.75,6.5,2.2),(-.6,5.7,1.35),(.5,5.15,1.25),(3.2,5.15,1.3),FB]),
 ('ground','Battery ground cable','B','Battery negative terminal','Car body','Ground','',[(-2.85,6.78,2.72),(-3.3,6.7,2.3),(-3.5,6.1,1.4),G['body']]),
 ('starter','Starter cable','B','Battery positive terminal','Starter, terminal B','12 V, always on','None',[(-1.3,6.78,2.74),(-.7,6.4,2.1),(-.55,5.6,1.4),(.5,5.02,1.35),(3.1,5.02,1.2),(3.15,5.2,-.3),(2.5,5.2,-1.6),(1.68,5.02,-2.1)]),
 ('charge','Charging cable','W','Alternator','Engine bay fuse box','Charging current while the engine runs','MAIN, 120 A',[(-1.5,6.2,-.1),(-1.1,6.32,.45),(-.55,6.12,1.25),(-.35,5.5,1.5),(.6,5.28,1.4),(3.2,5.28,1.5),FB]),
 ('alt_sense','Alternator signal wire','LG/R','Alternator','Engine computer','Signal','',[(-1.75,6.2,-.2),(-1.15,6.38,.4),(-.55,6.2,1.28),(-.3,5.4,1.7),(.2,5.0,2.6),PCM]),
 ('alt_control','Alternator control wire','BR/W','Engine computer','Alternator','Signal that sets the charging voltage','',[(1.7,4.95,4.25),(.1,4.95,2.6),(-.36,5.4,1.7),(-.6,6.2,1.28),(-1.2,6.38,.4),(-1.8,6.2,-.2)]),
 ('key_main','Ignition switch supply wire','W/G','Engine bay fuse box','Ignition switch','12 V, always on','IG KEY1, 40 A',[FB,*r('bay'),r('dash')[0],(4.0,6.7,-8.2),IG]),
 ('key_two','Second ignition switch supply wire','Y/B','Engine bay fuse box','Ignition switch','12 V, always on','IG KEY2, 15 A',[FB,*r('bay'),r('dash')[0],(4.0,6.7,-8.2),IG]),
 ('start_key','Start signal wire','W/L','Ignition switch','Starter relay','12 V with the key at START','IG KEY2, 15 A',[IG,(4.0,6.7,-8.2),r('dash')[0],*back('bay'),FB]),
 ('start_clutch','Starter relay ground wire, relay to clutch','G/W','Starter relay','Clutch switch','Ground side of the relay','',[FB,*r('bay'),(5.3,5.9,-6.3),(4.5,5.6,-5.95)]),
 ('start_pcm','Starter relay ground wire, clutch to computer','W/G','Clutch switch','Engine computer','Ground side of the relay','',[(4.5,5.55,-5.9),(5.3,5.8,-6.2),*back('bay'),(4.2,5.2,2.9),(3.0,4.9,4.35),PCM]),
 ('start_motor','Starter signal wire','L/R','Starter relay','Starter, terminal S','12 V while starting','ST, 20 A',[FB,*r('engine',0,2),(2.4,5.3,-1.7),(1.87,4.86,-2.15)]),
 # ---- headlights
 ('low','Left low beam wire','V/W','Engine bay fuse box','Left low beam bulb','12 V with the low beams on','HEAD LOW L, 15 A',[FB,(4.9,5.9,2.5),(5.62,6.62,3.05)]),
 ('low_right','Right low beam wire','W/B','Engine bay fuse box','Right low beam bulb','12 V with the low beams on','HEAD LOW R, 15 A',[FB,*r('front'),(-4.6,6.4,3.2),(-5.62,6.62,3.05)]),
 ('low_ground','Left low beam ground wire','B/Y','Left low beam bulb','Car body','Ground','',[(5.62,6.55,3.05),(5.5,6.3,2.8),G['front_l']]),
 ('low_ground_right','Right low beam ground wire','B/Y','Right low beam bulb','Left low beam ground wire','Ground','',[(-5.62,6.55,3.05),(-4.6,6.3,3.2),*back('front'),(4.9,5.9,2.6),G['front_l']]),
 ('high','Left high beam wire','LG/B','Engine bay fuse box','Left high beam bulb','12 V with the headlights on','HEAD, 15 A',[FB,(4.5,5.9,3.0),(4.24,6.6,4.05)]),
 ('high_right','Right high beam wire','LG/B','Engine bay fuse box','Right high beam bulb','12 V with the headlights on','HEAD, 15 A',[FB,*r('front'),(-3.8,6.4,3.8),(-4.24,6.6,4.05)]),
 ('high_return','High beam ground wire to the switch','BR','Left high beam bulb','Light switch','Ground through the switch with the high beams on','',[(4.24,6.53,4.05),(4.8,5.8,2.6),*r('bay'),r('dash')[0],(4.0,6.5,-8.4),COL]),
 ('high_return_right','Right high beam ground wire','BR','Right high beam bulb','Left high beam ground wire','Ground through the switch with the high beams on','',[(-4.24,6.53,4.05),(-3.8,6.3,3.8),*back('front'),(4.8,5.8,2.6)]),
 ('head_switch','Headlight relay wire','Y/R','Headlight relay','Light switch','Ground through the switch with the headlights on','',[FB,*r('bay'),r('dash')[0],(4.0,6.5,-8.4),COL]),
 ('tail_switch','Parking light relay wire','BR/B','Parking light relay','Light switch','Ground through the switch with the lights on','',[FB,*r('bay'),r('dash')[0],(4.0,6.5,-8.4),COL]),
 ('switch_ground','Light switch ground wire','B','Light switch','Car body','Ground','',[COL,(4.1,6.4,-8.3),(5.3,5.6,-7.0),G['dash']]),
 # ---- parking, tail and plate lights
 ('park','Left parking light wire','B/G','Parking light relay','Left parking light bulb','12 V with the lights on','TAIL, 15 A',[FB,(4.6,5.9,2.8),(5.0,6.3,3.6)]),
 ('park_right','Right parking light wire','B/G','Parking light relay','Right parking light bulb','12 V with the lights on','TAIL, 15 A',[FB,*r('front'),(-4.2,6.3,3.4),(-5.0,6.3,3.6)]),
 ('park_ground','Left parking light ground wire','B','Left parking light bulb','Car body','Ground','',[(5.0,6.23,3.6),(5.1,6.2,3.0),G['front_l']]),
 ('park_ground_right','Right parking light ground wire','B/R','Right parking light bulb','Car body','Ground','',[(-5.0,6.23,3.6),(-5.1,6.2,3.0),G['front_r']]),
 ('tail_feed','Taillight supply wire','B/G','Parking light relay','Left taillight','12 V with the lights on','TAIL, 15 A',[FB,*r('bay'),*r('back'),(5.0,6.6,-28.6),(4.6,7.3,-29.4)]),
 ('tail_right','Right taillight wire','B/G','Taillight supply wire','Right taillight','12 V with the lights on','TAIL, 15 A',[(5.8,6.4,-27),*r('cross'),(-5.0,6.6,-28.6),(-4.6,7.3,-29.4)]),
 ('plate_feed','License plate light wire','B/G','Taillight supply wire','License plate lights','12 V with the lights on','TAIL, 15 A',[(5.8,6.4,-27),*r('cross',0,2),(1.6,6.4,-30.4),(.75,7.45,-31.1),(0,7.5,-31.05),(-.75,7.45,-31.1)]),
 ('rear_ground','Left rear light ground wire','B','Left rear lights','Car body','Ground','',[(4.6,7.22,-29.4),(4.9,6.3,-28.8),G['rear']]),
 ('rear_ground_right','Right rear light ground wire','B','Right rear lights','Left rear light ground wire','Ground','',[(-4.6,7.22,-29.4),(-4.9,6.3,-28.7),*back('cross'),G['rear']]),
 ('plate_ground','License plate light ground wire','B','License plate lights','Car body','Ground','',[(-.7,7.45,-31.1),(0,7.45,-31.05),(.8,7.45,-31.1),(1.7,6.3,-30.4),(3,5.55,-28.9),G['rear']]),
 # ---- turn signals and hazard lights
 ('hazard_feed','Hazard light supply wire','L/B','Engine bay fuse box','Flasher module','12 V, always on','HAZARD, 10 A',[FB,*r('bay'),(5.7,5.9,-7),FL]),
 ('key_on','Ignition switch wire to the METER fuse','G/W','Ignition switch','Interior fuse box','12 V with the key ON','IG KEY1, 40 A',[IG,(4.2,6.5,-8.2),(5.4,5.6,-7.4),CF]),
 ('turn_feed','Turn switch supply wire','B/Y','Interior fuse box','Turn signal switch','12 V with the key ON','METER, 15 A',[CF,(5.4,5.5,-7.4),(4.2,6.4,-8.2),COL]),
 ('turn_switch','Turn switch wires',['G/Y','B/R'],'Turn signal switch','Flasher module','12 V while the lever is up or down','METER, 15 A',[COL,(4.3,6.5,-8.4),FL]),
 ('turn_front','Left front turn signal wire','G/B','Flasher module','Left front turn signal','12 V, flashing','HAZARD, 10 A',[FL,(5.7,5.9,-7),*back('bay'),(5.9,6.4,1.9),(6.4,6.7,2.4)]),
 ('turn_front_right','Right front turn signal wire','G/W','Flasher module','Right front turn signal','12 V, flashing','HAZARD, 10 A',[FL,(5.7,5.9,-7),*back('bay'),*r('front'),(-5.3,6.3,2.6),(-6.4,6.7,2.4)]),
 ('turn_rear','Left rear turn signal wire','G/B','Flasher module','Left rear turn signal','12 V, flashing','HAZARD, 10 A',[FL,(5.9,5.6,-7),*r('back'),(6.0,6.9,-28),(6.35,7.2,-28.4)]),
 ('turn_rear_right','Right rear turn signal wire','G/W','Flasher module','Right rear turn signal','12 V, flashing','HAZARD, 10 A',[FL,(5.9,5.6,-7),*r('back'),*r('cross'),(-6.0,6.8,-28),(-6.35,7.2,-28.4)]),
 ('hazard_switch','Hazard switch wire','O','Flasher module','Hazard light switch','Ground through the switch','',[FL,(3.0,6.35,-7.6),(.6,7.2,-8.2),(0,8.0,-9.1)]),
 ('hazard_ground','Hazard switch ground wire','B','Hazard light switch','Car body','Ground','',[(.05,7.95,-9.1),(.5,6.6,-8.2),G['middle']]),
 ('turn_ground','Left front turn signal ground wire','B/R','Left front turn signal','Car body','Ground','',[(6.4,6.62,2.4),(5.9,6.3,2.3),G['front_l']]),
 ('turn_ground_right','Right front turn signal ground wire','B','Right front turn signal','Car body','Ground','',[(-6.4,6.62,2.4),(-5.9,6.3,2.3),G['front_r']]),
 # ---- brake and back-up lights
 ('brake_feed','Brake light supply wire','R/B','Engine bay fuse box','Brake switch','12 V, always on','STOP, 10 A',[FB,*r('bay'),(4.8,5.8,-6.1),(3.45,5.6,-5.85)]),
 ('brake_rear','Brake light wire to the rear','B/Y','Brake switch','Left brake light','12 V with the brake pedal pressed','STOP, 10 A',[(3.45,5.55,-5.85),(4.8,5.6,-6.1),*r('back'),(5.1,6.7,-28.5),(4.65,7.35,-29.4)]),
 ('brake_right','Right brake light wire','B/Y','Brake light wire to the rear','Right brake light','12 V with the brake pedal pressed','STOP, 10 A',[(5.8,6.4,-27),*r('cross'),(-5.1,6.7,-28.5),(-4.65,7.35,-29.4)]),
 ('brake_high','Third brake light wire','B/Y','Brake light wire to the rear','Third brake light','12 V with the brake pedal pressed','STOP, 10 A',[(5.9,6.3,-23),(5.4,8.0,-24),(2.6,8.7,-24.4),(.3,9.4,-24.9)]),
 ('brake_high_ground','Third brake light ground wire','B','Third brake light','Car body','Ground','',[(.2,9.35,-24.9),(2.6,8.6,-24.4),(5.2,7.8,-24.2),(5.4,6.2,-26.4),G['rear']]),
 ('reverse_feed','Back-up light supply wire','B/Y','Interior fuse box','Back-up light switch','12 V with the key ON','METER, 15 A',[CF,(5.2,5.5,-7),(2.0,5.9,-7),(.6,5.6,-6.6),(-.6,5.4,-7.6),(-1.1,4.55,-9)]),
 ('reverse_rear','Back-up light wire to the rear','R/Y','Back-up light switch','Left back-up light','12 V in reverse','METER, 15 A',[(-1.1,4.5,-9.05),(-.6,5.3,-7.6),(.6,5.5,-6.6),(2.0,5.8,-7),(5.2,5.4,-7),*r('back'),(5.6,6.6,-28.2),(5.68,7.2,-28.75)]),
 ('reverse_right','Right back-up light wire','R/Y','Back-up light wire to the rear','Right back-up light','12 V in reverse','METER, 15 A',[(5.8,6.4,-27),*r('cross'),(-5.6,6.6,-28.2),(-5.68,7.2,-28.75)]),
 # ---- horn, fan, fuel pump
 ('horn','Horn wire','L/B','Horn relay','Horn','12 V while the horn sounds','HORN, 15 A',[FB,*r('front',0,4),(-1.7,6.2,4.9),(-1.9,4.5,5.5)]),
 ('horn_switch','Horn switch wire','G/O','Horn relay','Horn switch, through the steering wheel','Ground through the switch','STOP, 10 A',[FB,*r('bay'),r('dash')[0],(4.0,6.5,-8.4),COL]),
 ('fan','Radiator fan supply wires',['L','R'],'Fan relays 1 and 2','Radiator fan','12 V while the fan runs','FAN, 30 A',[FB,(4.0,5.0,2.8),(3.1,4.7,3.8),(1.2,4.7,4.0)]),
 ('fan_ground','Radiator fan ground wires',['G','B'],'Radiator fan','Fan relay 3 and the car body','Ground','',[(1.2,4.6,4.0),(3.1,4.6,3.8),(4.2,5.0,2.9),G['front_l']]),
 ('fan_control','Fan relay control wires',['Y/B','R/W','G'],'Fan relays','Engine computer','Ground that the computer switches','FAN, 7.5 A',[FB,(4.0,5.1,2.9),(3.0,4.9,4.35),PCM]),
 ('pump_feed','Fuel pump supply wire','W/R','Fuel pump relay','Fuel pump','12 V while the pump runs','FUEL PUMP, 15 A',[FB,*r('bay'),*r('back',0,5),(2.0,5.35,-19.2),(-1.7,5.25,-19.4)]),
 ('pump_ground','Fuel pump ground wire','B','Fuel pump','Car body','Ground','',[(-1.75,5.22,-19.45),(2.0,5.3,-19.6),(5.6,5.9,-20.4),(5.5,6.2,-25),G['rear']]),
 ('pump_control','Fuel pump relay control wire','R/W','Fuel pump relay','Engine computer','Ground that the computer switches','',[FB,(4.0,5.1,2.9),(3.0,4.9,4.35),PCM]),
 ('fuel_gauge','Fuel gauge wires',['G','R'],'Fuel level sensor','Gauges','Signal','',[(-1.7,5.2,-19.5),(2.0,5.25,-19.3),*back('back',0,5),r('dash')[0],(4.0,7.0,-8.4),(3.5,7.8,-9.0)]),
 # ---- windows, rear window heater, mirrors
 ('window_feed','Window switch supply wire','G/Y','Ignition relay','Window switch','12 V with the key ON','P.WIND, 20 A',[FB,*r('bay'),*r('dash',0,2),*r('tunnel',0,2),(.95,4.6,-11),(.3,5.1,-13.2)]),
 ('window_left','Left window motor wires',['R/G','R/W'],'Window switch','Left window motor','12 V one way to open, the other way to close','P.WIND, 20 A',[(.25,5.05,-13.2),(.75,4.3,-11),(.7,4.4,-9.4),(.75,5.2,-8.3),*back('dash',0,2),*r('door'),(7.1,5.2,-10),(7.05,5.15,-12.2)]),
 ('window_right','Right window motor wires',['W/R','G/R'],'Window switch','Right window motor','12 V one way to open, the other way to close','P.WIND, 20 A',[(-.25,5.05,-13.2),(-.75,4.3,-11),(-.7,4.4,-9.4),(-.75,5.2,-8.3),*r('dash',3),*mir(r('door')),(-7.1,5.2,-10),(-7.05,5.15,-12.2)]),
 ('window_ground','Window switch ground wire','B','Window switch','Car body','Ground','',[(.3,5.0,-13.3),(.9,4.2,-13.1),G['tunnel']]),
 ('defrost','Rear window heater wire','B/L','Rear window heater relay','Rear window heater','12 V while the heater is on','DEFOG, 20 A',[FB,*r('bay'),*r('back',0,5),(4.9,7.8,-19.6),(4.2,9.4,-20.4)]),
 ('defrost_ground','Rear window heater ground wire','B','Rear window heater','Car body','Ground','',[(-4.2,9.4,-20.4),(-4.0,8.6,-19.7),(0,8.2,-19.6),(4.6,7.4,-19.7),(5.4,6.2,-22),(5.3,6.0,-25.8),G['rear']]),
 ('defrost_switch','Rear window heater control wire','Y','Rear window heater relay','Climate control','Ground that the climate control switches','',[FB,*r('bay'),*r('dash',0,2),(.9,6.2,-8.2),(.7,6.1,-9.3)]),
 ('mirror_feed','Mirror switch supply wire','R/B','Interior fuse box','Mirror switch','12 V with the key at ACC or ON','ACC, 7.5 A',[CF,(6.2,5.3,-6.4),*r('door'),(7.0,7.2,-9.4)]),
 ('mirror_left','Left mirror wires',['LG/B','BR/Y','BR'],'Mirror switch','Left mirror motors','12 V, direction set by the switch','ACC, 7.5 A',[(7.0,7.15,-9.4),(7.0,7.55,-9.2),(7.0,7.95,-9.3)]),
 ('mirror_right','Right mirror wires',['L/Y','BR/B','BR'],'Mirror switch','Right mirror motors','12 V, direction set by the switch','ACC, 7.5 A',[(6.95,7.1,-9.35),*back('door'),*r('dash'),*mir(r('door')),(-7.0,7.55,-9.2),(-7.0,7.95,-9.3)]),
 ('mirror_ground','Mirror switch ground wire','B','Mirror switch','Car body','Ground','',[(6.95,7.05,-9.4),*back('door'),(6.2,5.2,-6.3),G['dash']]),
 # ---- wipers and washer
 ('wiper_feed','Wiper switch supply wire','B/LG','Ignition relay','Wiper switch','12 V with the key ON','WIPER, 20 A',[FB,*r('bay'),r('dash')[0],(4.0,6.5,-8.4),COL]),
 ('wiper_park','Wiper motor supply wire','B/LG','Ignition relay','Wiper motor','12 V with the key ON','WIPER, 20 A',[FB,*r('bay',0,6),(4.4,7.3,-4.3),(2.7,7.6,-4.55)]),
 ('wiper_run','Wiper motor wires',['B/Y','B/L','B/G'],'Wiper switch','Wiper motor','12 V: one wire for slow, one for fast, one to park','WIPER, 20 A',[COL,(4.0,6.4,-8.2),r('dash')[0],K,(6.1,6.4,-4.5),(4.6,7.2,-4.35),(2.7,7.55,-4.55)]),
 ('wiper_ground','Wiper motor ground wire','B','Wiper motor','Car body','Ground','',[(2.7,7.5,-4.55),(3.1,7.35,-4.45),G['cowl']]),
 ('washer','Washer pump wire','L/O','Wiper switch','Washer pump','12 V while you pull the lever','WIPER, 20 A',[COL,(4.0,6.4,-8.2),r('dash')[0],*back('bay'),*r('front'),(-4.2,5.2,2.8),(-4.75,3.75,1.5)]),
 ('washer_ground','Washer pump ground wire','B','Washer pump','Car body','Ground','',[(-4.75,3.7,1.4),(-4.3,4.6,2.4),G['front_r']]),
 # ---- sound
 ('radio_feed','Radio memory wire','L/R','Engine bay fuse box','Radio','12 V, always on','ROOM, 15 A',[FB,*r('bay'),*r('dash',0,2),(.9,6.5,-8.0),(.3,6.8,-8.9)]),
 ('acc','Ignition switch wire to the ACC fuse','W/R','Ignition switch','Interior fuse box','12 V with the key at ACC or ON','IG KEY1, 40 A',[IG,(4.2,6.5,-8.2),(5.4,5.6,-7.4),CF]),
 ('radio_key','Radio ignition wire','R/B','Interior fuse box','Radio','12 V with the key at ACC or ON','ACC, 7.5 A',[CF,(5.5,5.7,-7),*r('dash',1,2),(.9,6.5,-8.0),(.25,6.75,-8.9)]),
 ('radio_ground','Radio ground wire','B','Radio','Car body','Ground','',[(.2,6.7,-8.9),(.7,6.0,-8.2),G['middle']]),
 ('amp_main','Audio supply wire to the interior fuse box','G','Engine bay fuse box','Interior fuse box','12 V, always on','BTN, 30 A',[FB,*r('bay'),(6.1,4.8,-6.3),CF]),
 ('amp_feed','Amplifier supply wire','L','Interior fuse box','Bose amplifier','12 V, always on','AUDIO, 20 A',[CF,(5.5,5.6,-7),*r('dash',1,2),*r('tunnel'),(4.0,6.6,-19.0)]),
 ('amp_ground','Amplifier ground wire','B','Bose amplifier','Car body','Ground','',[(4.1,6.45,-19.0),(3.6,6.1,-18.9),G['shelf']]),
 ('amp_signal','Radio signal wires',['R','W','G','B','L/Y','Y','G/B','G/O'],'Radio','Bose amplifier','Sound signal, not loud enough for a speaker','',[(.1,6.65,-8.9),*r('tunnel'),(4.2,6.6,-19.0)]),
 ('amp_link','Two more wires between radio and amplifier',['Y/B','P/B'],'Radio','Bose amplifier','Signal','',[(.0,6.6,-8.9),*r('tunnel'),(4.3,6.6,-19.0)]),
 ('speaker_rear','Rear speaker wires',['P','V'],'Bose amplifier','Both rear speakers','Sound','',[(4.0,6.8,-19.0),(3.0,7.6,-18.9),(.83,8.1,-18.72),(0,8.15,-18.8),(-.83,8.1,-18.72)]),
 ('speaker_dash','Dash speaker wires',['G/Y','L/B'],'Bose amplifier','Dash speaker','Sound','',[(4.0,6.55,-19.0),*back('tunnel'),(.5,7.6,-7.9),(0,8.45,-7.75)]),
 ('speaker_left','Left door speaker wires',['R','G'],'Bose amplifier','Both left door speakers','Sound','',[(4.1,6.55,-19.0),*back('tunnel'),*back('dash',0,2),*r('door'),(6.9,5.6,-9.1),(6.55,4.6,-9.1)]),
 ('speaker_right','Right door speaker wires',['W/B','Y/R'],'Bose amplifier','Both right door speakers','Sound','',[(4.2,6.55,-19.0),*back('tunnel'),*r('dash',2),*mir(r('door')),(-6.9,5.6,-9.1),(-6.55,4.6,-9.1)]),
 # ---- engine control. From here on: the wiring diagrams of the 2007 MX-5 2.0
 ('coil_feed','Ignition coil supply wire','B/W','Ignition relay','All four ignition coils','12 V with the key ON','ENGINE, 15 A',[FB,*r('engine'),*TOP,*[(.45,7.78,z) for z in CZ]]),
 ('coil_ground','Ignition coil ground wire','B','All four ignition coils','Car body','Ground','',[*[(.4,7.72,z) for z in CZ],(1.0,7.6,-4.2),G['cowl']]),
 ('coil_signal','Ignition coil signal wires',['Y/B','R/G','W/L','GY/R'],'Engine computer','Ignition coils 1 to 4, in that order','Signal, one wire for each coil','',[PCM,*ENG,*TOP,*[(.48,7.74,z) for z in CZ]]),
 ('injector_feed','Injector supply wires','W/L','Main relay','All four injectors','12 V with the engine on','EGI INJ, 10 A',[FB,*r('engine'),*[(1.6,7.1,z) for z in CZ]]),
 ('injector_signal','Injector control wires',['W/G','R','Y/R','W/B'],'Injectors 1 to 4, in that order','Engine computer','Ground that the computer switches','',[*[(1.66,7.06,z) for z in CZ[::-1]],*r('engine')[::-1],(3.2,5.0,3.3),PCM]),
 ('crank_sense','Crankshaft sensor wires',['L/O','G/R','G/Y'],'Crankshaft sensor','Engine computer','Signal','',[(-.95,4.7,.8),(-.4,4.9,1.6),(.4,4.85,2.6),PCM]),
 ('cam_sense','Camshaft sensor wires',['LG/B','L/B','R/B'],'Camshaft sensor','Engine computer','Signal','',[(.85,7.45,-4.12),(1.5,7.5,-3.8),(2.0,7.4,-2.0),TOP[0],*ENG[::-1],PCM]),
 ('coolant_sense','Coolant temperature sensor wires',['Y','R/L'],'Coolant temperature sensor','Engine computer','Signal','',[(1.45,6.6,-4.1),(1.9,6.9,-3.7),(2.2,7.1,-2.0),TOP[0],*ENG[::-1],PCM]),
 ('air_sense','Air flow sensor wires',['L/B','R/L','GY/R','R/G'],'Air flow sensor','Engine computer','Signals of the air flow and the air temperature','',[(3.2,7.2,1.65),(3.9,6.6,2.0),(3.4,5.4,3.2),PCM]),
 ('air_feed','Air flow sensor supply wire','B/L','Main relay','Air flow sensor','12 V with the engine on','EGI COMP2, 10 A',[FB,(4.2,6.3,2.0),(3.25,7.22,1.65)]),
 ('throttle_wires','Throttle body wires',['B/W','B/R','B/G','BR/B','B/Y','B/L'],'Throttle body','Engine computer','Power for its motor and signals of its position','',[(3.1,6.5,-.3),(3.6,6.0,.4),(3.8,5.5,1.0),(3.2,5.0,3.3),PCM]),
 ('o2_feed','Oxygen sensor heater supply wire','B/W','Ignition relay','Both oxygen sensors','12 V with the key ON','ENGINE, 15 A',[FB,*r('engine'),(1.9,7.3,-3.4),(.6,7.4,-4.45),(-1.6,6.9,-4.3),(-3.2,5.6,-2.3),(-3.0,4.4,-2.7),(-3.1,3.6,-2.95)]),
 ('o2_front','Front oxygen sensor wires',['G/B','W/R','L/R'],'Front oxygen sensor','Engine computer','Ground of the heater, and the signal','',[(-3.65,5.5,-1.95),(-3.2,6.2,-3.0),(-1.6,7.0,-4.3),(.6,7.5,-4.45),(1.9,7.4,-3.2),TOP[0],*ENG[::-1],PCM]),
 ('o2_rear','Rear oxygen sensor wires',['L/W','R/Y','W/L'],'Rear oxygen sensor','Engine computer','Ground of the heater, and the signal','',[(-3.15,3.65,-3.0),(-3.1,5.0,-3.2),(-1.6,6.9,-4.35),(.6,7.4,-4.5),(1.9,7.3,-3.2),TOP[0],*ENG[::-1],PCM]),
 ('oil_switch','Oil pressure wire','LG','Oil pressure sensor','Gauges','Ground through the sensor, which works as a switch','',[(1.8,4.35,-1.6),(2.6,5.0,-1.4),(3.3,5.9,-.4),(3.8,5.5,1.0),*r('bay'),r('dash')[0],(4.0,7.0,-8.4),(3.5,7.8,-9.0)]),
 # ---- air conditioning
 ('ac_clutch','A/C compressor wire','BR','A/C relay','A/C compressor','12 V while the compressor runs','MAG, 7.5 A',[FB,(3.8,5.0,1.4),(2.9,4.6,.9),(2.3,4.7,.7)]),
 ('ac_control','A/C relay control wire','BR/Y','A/C relay','Engine computer','Ground that the computer switches','',[FB,(4.0,5.1,2.9),(3.0,4.9,4.35),PCM]),
 # ---- brakes with ABS and stability control
 ('abs_feed','Stability control supply wires',['W','R/B'],'Engine bay fuse box','ABS and stability control unit','12 V, always on: one wire for the valves, one for the pump','ABS, 30 A and 40 A',[FB,*r('front'),*RIGHT]),
 ('abs_key','Stability control ignition wire','B/W','Ignition relay','ABS and stability control unit','12 V with the key ON','ENGINE, 15 A',[FB,*r('front'),*RIGHT]),
 ('abs_ground','Stability control ground wires',['B','B/L'],'ABS and stability control unit','Car body','Ground','',[ABS,(-4.4,6.4,-2.0),(-5.2,6.5,-3.0)]),
 ('speed_front','Left front wheel speed wires',['B/R','B'],'Left front wheel speed sensor','ABS and stability control unit','Signal','',[(4.9,4.4,.9),(5.0,5.4,1.4),*r('front'),*RIGHT]),
 ('speed_front_right','Right front wheel speed wires',['B/L','B/O'],'Right front wheel speed sensor','ABS and stability control unit','Signal','',[(-4.9,4.4,.9),(-4.9,5.6,.6),(-4.6,6.5,-.7),ABS]),
 ('speed_rear','Left rear wheel speed wires',['V/Y','G/W'],'Left rear wheel speed sensor','ABS and stability control unit','Signal','',[(4.9,4.4,-22.4),(5.3,5.4,-21.6),*R['back'][0:6][::-1],*back('bay'),*r('front'),*RIGHT]),
 ('speed_rear_right','Right rear wheel speed wires',['L/R','R/B'],'Right rear wheel speed sensor','ABS and stability control unit','Signal','',[(-4.9,4.4,-22.4),(-4.6,5.35,-21.2),(0,5.4,-20.8),(5.0,5.5,-21.0),*R['back'][0:6][::-1],*back('bay'),*r('front'),*RIGHT]),
 ('yaw_sense','Combined sensor wires',['Y/R','W/R','R','Y/B','L'],'Combined sensor','ABS and stability control unit','Signals: how the car turns and slides','',[(0,4.86,-17.05),(.5,4.4,-17.3),*r('tunnel',0,5)[::-1],*r('dash',0,2)[::-1],*back('bay'),*r('front'),*RIGHT]),
 ('abs_brake','Brake switch wire to the stability control','B/Y','Brake switch','ABS and stability control unit','12 V with the brake pedal pressed','STOP, 10 A',[(3.45,5.55,-5.85),(4.8,5.7,-6.1),K,*back('bay'),*r('front'),*RIGHT]),
 # ---- data lines
 ('socket_feed','Diagnostic socket supply wire','L/R','Engine bay fuse box','Diagnostic socket','12 V, always on','ROOM, 15 A',[FB,*r('bay'),(5.8,5.4,-7.4),SOCK]),
 ('socket_ground','Diagnostic socket ground wire','B','Diagnostic socket','Car body','Ground','',[SOCK,(5.7,5.0,-7.2),G['dash']]),
 ('data_engine','Data lines to the engine computer',['L/W','G/B'],'Diagnostic socket','Engine computer','Data. The two wires are twisted together','',[SOCK,(5.8,5.5,-7.4),*back('bay'),(4.2,5.2,2.9),(3.0,4.9,4.35),PCM]),
 ('data_abs','Data lines to the stability control',['L/W','G/B'],'Diagnostic socket','ABS and stability control unit','Data','',[SOCK,(5.8,5.5,-7.4),*back('bay'),*r('front'),*RIGHT]),
 ('data_gauges','Data lines to the gauges',['L/W','G/B'],'Diagnostic socket','Gauges','Data','',[SOCK,(5.2,6.0,-7.7),(4.2,7.2,-8.3),(3.6,7.9,-9.0)]),
 ('data_steering','Data lines to the steering angle sensor',['L/W','G/B'],'Diagnostic socket','Steering angle sensor','Data','',[SOCK,(5.0,5.9,-7.8),COL]),
 ('data_keyless','Data lines to the keyless control unit',['L/W','G/B'],'Diagnostic socket','Keyless control unit','Data','',[SOCK,(5.75,5.4,-7.95),KM]),
 # ---- cabin fan and A/C. The diagrams show the A/C without automatic
 ('blower_feed','Cabin fan supply wire','L/W','Blower relay','Cabin fan motor','12 V with the key ON','HEATER, 40 A',[FB,*r('bay'),*r('dash',0,4),(-4.0,5.9,-7.9),(-3.85,5.43,-7.1)]),
 ('blower_return','Cabin fan return wire','B/R','Cabin fan motor','Cabin fan control','Ground that the control lets through, more or less','',[(-3.85,5.4,-7.0),(-3.6,5.3,-7.9),(-2.62,5.6,-8.85),(-2.6,5.87,-8.72)]),
 ('blower_sense','Cabin fan control wires',['BR','V/W'],'A/C controls','Cabin fan control','Signal for the speed, and the answer','',[(-.6,5.9,-9.55),(-1.2,5.6,-9.2),(-2.45,5.6,-8.95),(-2.5,5.87,-8.72)]),
 ('blower_ground','Cabin fan control ground wire','B','Cabin fan control','Car body','Ground','',[(-2.55,5.8,-8.72),(-3.2,5.3,-8.7),(-5.2,5.4,-8.0),(-5.6,5.3,-6.6)]),
 ('climate_feed','A/C controls supply wires',['L/O','L/R'],'Fuse boxes','A/C controls','12 V with the key ON, and 12 V all the time','A/C, 7.5 A, and ROOM, 15 A',[CF,(5.6,5.6,-7.3),(3.0,6.1,-7.6),(1.0,5.9,-9.0),(.4,5.9,-9.55)]),
 ('climate_ground','A/C controls ground wire','B','A/C controls','Car body','Ground','',[(-.3,5.8,-9.55),(-1.3,5.35,-9.0),(-4.8,5.3,-8.4),(-5.6,5.3,-6.6)]),
 ('climate_flap','Air direction motor wires',['L/Y','W/B','B'],'A/C controls','Air direction motor','Power and data','',[(.7,5.9,-9.55),(1.5,6.0,-9.0),(1.6,6.15,-7.9),(1.35,6.25,-7.4)]),
 ('ac_request','A/C request wire','L/W','A/C controls','A/C pressure switch','Ground that the controls switch','',[(-.1,5.95,-9.55),(1.2,6.1,-8.4),*r('dash',0,2)[::-1],*back('bay'),(4.3,5.6,2.4),*r('front'),(-3.55,6.78,3.15)]),
 ('ac_pressure','A/C pressure switch wires',['LG/R','Y/R','B'],'A/C pressure switch','Engine computer','Ground when the pressure is right','',[(-3.55,6.8,3.15),*back('front',1),PCM]),
 # ---- locks and card key
 ('lock_feed','Door lock supply wire','W/G','Interior fuse box','Keyless control unit','12 V, always on','D.LOCK, 20 A',[CF,(6.1,5.2,-7.3),KM]),
 ('lock_room','Keyless control unit supply wire','L/R','Engine bay fuse box','Keyless control unit','12 V, always on','ROOM, 15 A',[FB,*r('bay'),(6.0,5.8,-7.4),KM]),
 ('lock_ground','Keyless control unit ground wire','B','Keyless control unit','Car body','Ground','',[KM,(6.0,5.4,-7.6),G['dash']]),
 ('lock_left','Left door lock wires',['GY','LG'],'Keyless control unit','Left door lock motor','12 V one way to lock, the other way to unlock','D.LOCK, 20 A',[KM,(6.3,5.8,-7.2),*r('door',1),(7.15,5.3,-12),(7.2,5.8,-17.1)]),
 ('lock_right','Right door lock wires',['G/B','LG'],'Keyless control unit','Right door lock motor','12 V one way to lock, the other way to unlock','D.LOCK, 20 A',[KM,*r('dash'),*mir(r('door')),(-7.15,5.3,-12),(-7.2,5.8,-17.1)]),
 ('antenna_left','Left door aerial wires',['W','W/B'],'Keyless control unit','Card key aerial in the left door','Signal that wakes the card key','',[KM,(6.3,5.7,-7.2),*r('door',1),(7.2,5.5,-12),(7.45,6.15,-15.6)]),
 ('antenna_right','Right door aerial wires',['R','L'],'Keyless control unit','Card key aerial in the right door','Signal that wakes the card key','',[KM,*r('dash'),*mir(r('door')),(-7.2,5.5,-12),(-7.45,6.15,-15.6)]),
 ('steering_lock','Steering lock wires',['BR/R','G/R','LG/R'],'Keyless control unit','Steering lock and start knob','Data, and the signal of the pressed knob','',[KM,(4.8,6.4,-7.9),(3.8,6.9,-8.6),IG]),
 ('trunk_feed','Trunk opener supply wire','L/R','Engine bay fuse box','Trunk opener relay','12 V, always on','ROOM, 15 A',[FB,*r('bay'),*r('back'),*r('cross',0,2),(1.6,5.2,-29.6),(.65,5.0,-29.95)]),
 ('trunk_signal','Trunk opener signal wire','V','Trunk opener relay','Keyless control unit','Ground that the unit switches. A cancel switch in the trunk can cut it','',[(.65,4.98,-29.95),(1.6,5.1,-29.6),*R['cross'][0:2][::-1],*back('back'),(6.0,5.6,-7.2),KM]),
 ('trunk_motor','Trunk opener wire','L','Trunk opener relay','Trunk latch','12 V while it opens','ROOM, 15 A',[(.6,5.0,-29.95),(.3,5.8,-30.6),(.2,7.3,-30.35)]),
 ('trunk_ground','Trunk opener ground wire','B','Trunk latch','Car body','Ground','',[(-.1,7.3,-30.35),(-.3,5.8,-30.6),(-.2,5.3,-29.6)]),
]
BIG={'battery':.075,'ground':.075,'starter':.09,'charge':.07}
def make():
    NOW[0]='wires'; mats={k:M('wire_'+k.lower(),v,0,.45) for k,v in C.items()}
    grid=[(i,j) for k in range(12) for i in range(k+1) for j in (k-i,)][:120]; n=0
    for id_,name,cols,a,b,car,fuse,pts in W:
        cols=[cols] if isinstance(cols,str) else cols; rad=BIG.get(id_,.024); P=through(pts,5); out=[]
        t=np.linspace(0,1,len(P)); w=np.clip(np.minimum(t,1-t)*9,0,1)[:,None]                 # apart on the way, together at both ends
        for c in cols:
            i,j=grid[n%60]; n+=1; o=np.array((i*.028-.09,j*.028-.09,(i-j)*.008)); q=P+o*w+np.array((.05*cols.index(c),0,0))*(1-w)
            base,_,st=c.partition('/'); out.append(tube(q,rad,mats[base],8,line=True))
            if st: out.append(tube(q+np.array((0,rad*.62,rad*.3)),rad*.52,mats[st],5,line=True))
        join('wire_'+id_,out)
