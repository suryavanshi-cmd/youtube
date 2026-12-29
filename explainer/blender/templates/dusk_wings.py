"""Five-second portrait study. Run through the existing Blender scene driver."""
import math
import random

import bpy
import lib
from templates import painterly_pass as base

BLOOM = base.BLOOM


def build(ctx):
    base.build(ctx)
    st = ctx.state
    lib.world_color('#849ade', .25)
    sky = bpy.data.materials['Apricot horizon'].node_tree
    ramp = next(n for n in sky.nodes if n.type == 'VALTORGB')
    for stop, color in zip(ramp.color_ramp.elements, ('e37b74','634c89','101c47')):
        stop.color = lib.hex_rgb(color)
    for name, color in [('Rose','815b94'),('Light','a57098'),('Peach','e69492'),
                        ('Gold','a8eaff'),('Slate','664b7d'),('Ochre','845683'),
                        ('Slate.001','363760'),('Ochre.001','494876'),
                        ('Slate.002','132341'),('Ochre.002','273962')]:
        bpy.data.materials[name].node_tree.nodes.get('Emission').inputs[0].default_value = lib.hex_rgb(color)
    bpy.data.objects['Sun'].location = (-9.1,0,3.8)
    for light in bpy.data.lights:
        if light.type == 'AREA':
            light.color = lib.hex_rgb('7acaff' if light.energy > 300 else 'ffcdca')[:3]
            light.energy *= .65
    rng = random.Random(153)
    stars = [(0,base.dab(rng.uniform(-12,12),27,rng.uniform(5,17),.014,.022)) for _ in range(370)]
    base.paint('Stars',[base.wash('Ice','d3edff',4)],stars)
    st['lamp'] = lib.light('POINT', (0,-.3,1.55), .9, '#ffac39')
    st['lamp'].data.shadow_soft_size = .06
    st['wings'] = []
    mats = [base.wash('Ember','ff8108',3),base.wash('Lemon','ffd854',5)]
    for side in (-1,1):
        wing = base.paint('Wing',mats,[
            (0,[(0,0,0),(.014,0,.031),(.046,0,.043),(.04,0,.015),(.02,0,0)]),
            (1,[(0,0,0),(.02,0,.007),(.03,0,-.014),(.018,0,-.026)]),
            (1,[(.007,-.001,.006),(.021,-.001,.03),(.041,-.001,.039)])])
        wing.scale.x = side
        st['wings'].append((wing,side))
    st['trail'] = [base.paint('Spark',mats,[(1,base.dab(0,0,0,.002,.002))]) for _ in range(18)]


def flight(t):
    return (.195*math.tanh(1.45*(t-2.15))+.025*math.sin(5*t),
            -.29+.045*math.sin(3*t),
            1.13+.19*t+.065*math.sin(t*3.5)+.32*max(0,t-4)**2)


def update(ctx,t):
    base.update(ctx,t)
    st = ctx.state
    st['lamp'].location = flight(t)
    st['lamp'].data.energy = 1.6+.45*math.sin(7*t)
    for wing,side in st['wings']:
        wing.location = flight(t)
        wing.rotation_euler = (.25, -.26*math.sin(4*t), side*(.7+.66*math.sin(24*t)))
    for i,o in enumerate(st['trail']):
        x,y,z = flight(t-.019*(i+1))
        o.location = (x+.009*math.sin(i*3+t*6),y,z-.004*i)
        o.scale = (1-i/18,)*3
    head = next(o for o in st['root'].children[0].children if o.type == 'EMPTY')
    head.rotation_euler.x = -.25*math.tanh(t-2.4)
    head.rotation_euler.z = .43*math.tanh(1.6*(t-2.15))
    lib.aim(st['cam'],(.015,0,1.42+.16*t/ctx.dur))
