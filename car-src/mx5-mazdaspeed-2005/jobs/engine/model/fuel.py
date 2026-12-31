"""The fuel pump in the tank and its relay above the accelerator pedal. x_engine.py builds them with the rest, in the same axes: cm, x driver's side, y up, z forward."""
from csg import union,paint,pipe

PUMP=(8,-212);RELAY=(31,-17.5,-66)


def build(part,mat,R,plate,A,hang):
    hang('fuel_tank.fuel_pump')
    mat('fu_steel',(.55,.55,.56),.9,.3);mat('fu_plastic',(.82,.8,.74),0,.45);mat('fu_black',(.03,.03,.033),0,.5)
    x,z=PUMP;up=lambda dx,dz,a,b,r,m,n=40:R((x+dx,a,z+dz),(x+dx,b,z+dz),r,m,n);tube=lambda r,m,*p:paint(pipe([A(x+a,b,z+c) for a,b,c in p],r,12,6),m)
    part('fuel_pump','fu_steel',up(0,0,-19.0,-19.6,5.95,'fu_plastic',64),up(0,0,-19.5,-20.9,4.9,'fu_plastic',64),          # its lid rests on the tank, below the cover
        plate([(x+a,y) for a,y in((-.7,-34.6),(3.1,-34.6),(3.1,-20.8),(-.7,-20.8))],z-2.7,z-2.35,'fu_steel'),up(1.2,0,-34,-34.6,2.6,'fu_plastic',48),   # bracket, holder under the pump
        plate([(x+a,y) for a,y in((-5.2,-32.2),(-2.2,-32.2),(-2.2,-30.8),(-5.2,-30.8))],z-2,z+1,'fu_black'),tube(.14,'fu_steel',(-.4,-28,-2.5),(-2,-29,-2.5),(-3.6,-30.2,-1.4),(-3.6,-31.2,-.6)),   # float of the fuel gauge
        up(1.2,0,-24.6,-33.6,1.9,'fu_steel',48),up(1.2,0,-23.8,-24.7,1.6,'fu_black'),up(1.2,0,-33.5,-34.2,1.5,'fu_black'),    # motor with the pump at its lower end
        up(-2.6,1.8,-23.4,-26.8,1.45,'fu_steel'),up(-2.6,1.8,-26.7,-27.6,.7,'fu_steel',24),                 # pressure regulator
        up(1.2,0,-34.5,-35.1,.9,'fu_black'),plate([(x+a,y) for a,y in((-4.4,-36),(5.4,-36),(5.4,-35),(-4.4,-35))],z-2.6,z+2.6,'fu_plastic'),   # strainer
        tube(.42,'fu_black',(1.2,-24,0),(1.2,-22.6,.1),(-.2,-22.2,1),(-2.6,-22.4,1.8),(-2.6,-23.6,1.8)),tube(.42,'fu_black',(-2.6,-22.6,1.8),(-3.2,-21.8,1.9),(-3.6,-20.6,2)))
    a,b,c=RELAY;hang()                    # nothing in the model holds the relay yet, so its place is typed
    part('fuel_pump_relay','fu_black',plate([(a-1.4,b-1.6),(a+1.4,b-1.6),(a+1.4,b+1.6),(a-1.4,b+1.6)],c-1.3,c+1.3,'fu_black'),plate([(a-1.6,b-2.6),(a+1.6,b-2.6),(a+1.6,b-1.5),(a-1.6,b-1.5)],c-1.5,c+1.5,'fu_plastic'),plate([(a-.5,b+1.5),(a+.5,b+1.5),(a+.5,b+3.4),(a-.5,b+3.4)],c+1.0,c+1.25,'fu_steel'))


def joints(joint,hang):
    hang('fuel_tank.fuel_pump')
    x,z=PUMP;joint('fuel_tank','fuel_pump','face',(x+5.6,-19.6,z),(0,1,0),.5,'itself')
