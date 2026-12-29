"""Original traveler. Local model coordinates are millimetres, scene units metres."""
import math
import random

import bpy
import lib


def actor(t):
    """Pose at absolute time t in seconds. The returned root faces -Y."""
    def obj(name, data, parent=None):
        o = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(o)
        o.parent = parent
        return o

    root = obj("Traveler", None)
    body = obj("Coat", None, root)
    body.scale = (.001,) * 3
    head = obj("Head pivot", None, body)
    head.location.z = 1550

    def dye(name, rgb):
        m = bpy.data.materials.new("Traveler " + name)
        m.diffuse_color = (*rgb, 1.)
        m.use_nodes = True
        node = m.node_tree.nodes.get('Principled BSDF')
        node.inputs['Base Color'].default_value = m.diffuse_color
        node.inputs['Roughness'].default_value = .86
        node.inputs['Specular IOR Level'].default_value = .16
        return m

    skin = dye('ochre', (.79, .34, .17))
    blush = dye('cheek', (.69, .19, .10))
    ink = dye('ink', (.009, .006, .014))
    hair = dye('indigo', (.031, .022, .055))
    sheen = dye('violet', (.074, .047, .095))
    ivory = dye('ivory', (.99, .86, .67))
    honey = dye('honey', (.81, .39, .038))
    iris = dye('umber', (.18, .058, .019))
    coat = dye('peacock', (.021, .143, .168))
    trim = dye('teal', (.049, .255, .261))
    red = dye('vermilion', (.88, .076, .016))
    rust = dye('carmine', (.41, .022, .015))

    def oval(mat, xyz, radii, parent=head, angle=0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16)
        o = bpy.context.object
        o.parent, o.location, o.scale = parent, xyz, radii
        o.rotation_euler.y = angle
        o.data.materials.append(mat)
        if parent == head and mat in (ivory, iris, ink):
            o["eye"] = (xyz[2], radii[2])
        for p in o.data.polygons:
            p.use_smooth = True
        return o

    def stroke(mat, points, parent=head):
        curve = bpy.data.curves.new('Brush', 'CURVE')
        curve.dimensions = '3D'
        curve.bevel_depth = 1
        curve.bevel_resolution = 3
        curve.resolution_u = 5
        path = curve.splines.new('BEZIER')
        path.bezier_points.add(len(points)-1)
        for p, (x,y,z,r) in zip(path.bezier_points, points):
            p.co, p.radius = (x,y,z), r
            p.handle_left_type = p.handle_right_type = 'AUTO'
        curve.materials.append(mat)
        brush = obj('Brush', curve, parent)
        if mat == ink:
            brush["lid"] = [p[2] for p in points]
        if mat in (rust, red):
            brush["tail"] = [p[2] for p in points]
        if points[-1][0] >= 166 and parent == head:
            brush["tip"] = points[-1][2]
        return brush

    # Shoulder silhouette, satchel straps, brass clasps and windblown wool.
    oval(coat, (0,0,1050), (224,143,347), body)
    # Continue the coat below the widest camera crop.
    oval(coat, (0,0,680), (211,139,570), body)
    oval(skin, (0,0,1400), (66,66,110), body)
    for s in (-1, 1):
        oval(coat, (s*209,6,920), (81,110,407), body, -s*.17)
        stroke(trim, [(s*155,30,1332,21),(s*164,-70,1275,23),
                      (s*146,-112,1120,20),(s*135,-97,957,17)], body)
        oval(honey, (s*156,-121,1196), (13,8,13), body)
    stroke(rust, [(0,0,1370,45),(195,42,1396,37),
                  (357,63,1365,26),(501,81,1425,1)], body)
    stroke(red, [(0,21,1365,38),(161,52,1432,30),
                 (274,72,1428,23),(380,90,1480,1)], body)
    oval(rust, (0,0,1335), (180,143,62), body, .12)
    oval(red, (0,-11,1374), (163,141,54), body, -.13)
    stroke(honey, [(-114,-114,1363,1),(0,-153,1358,4),(119,-111,1396,1)], body)

    # Taper the jaw progressively below the eye line.
    face = oval(skin, (0,0,16), (134,122,163))
    for v in face.data.vertices:
        v.co.x *= 1 - .29*max(0, -v.co.z)**1.4
    oval(skin, (0,-119,-26), (11,13,10))
    stroke(iris, [(-22,-110,-64,.6),(0,-107,-69,2),(22,-110,-62,.4)])
    for s in (-1,1):
        oval(skin,(s*126,0,-17),(23,19,36))
        oval(blush,(s*132,-16,-17),(11,5,20))
        oval(honey,(s*131,-9,-55),(7,7,11))
        oval(blush,(s*77,-92,-33),(17,5,6),angle=-s*.22)
        oval(ivory,(s*54,-110,0),(33,12,24))
        oval(iris,(s*52+3,-120,1),(16,5,22))
        oval(ink,(s*52+3,-124,4),(10,3,15))
        oval(ivory,(s*52-2,-127,10),(4,2,4))
        stroke(ink,[(s*22,-123,0,1),(s*52,-124,23,4),
                    (s*82,-113,10,3),(s*92,-106,13,.2)])
        stroke(hair,[(s*24,-119,40,3),(s*58,-106,51+s*3,6),(s*88,-83,44,.5)])
    oval(hair, (0,26,57),(151,142,159))
    for s in (-1,1):
        stroke(hair,[(s*100,-40,134,46),(s*121,-60,66,24),(s*121,-53,-21,1)])
    for i in range(7):
        x = -111 + i*35
        stroke(hair if i%3 else sheen,[
            (x-18,-32,153,36),(x+9,-96,131+14*math.sin(i),31),
            (x+18,-122,84+13*math.cos(i),16),(x+6,-127,49+24*math.sin(i),.3)])
    for i in range(5):
        stroke(hair if i%2 else sheen,[
            (-87+i*20,-32,174,25),(7+i*24,-57,200-i*20,35),
            (100+i*16,-36,198-i*24,25),(166+i*15,-20,238-i*29,.3)])
    pose(root, t)
    return root


def pose(root, t):
    """Deterministic updates on an existing character, including the closed lid."""
    wind = math.sin(4*t) + .4*math.sin(7*t)
    blink = max(.012, min(1., abs((t-1.6+1.55) % 3.1 - 1.55)/.105))
    body = root.children[0]
    head = next(o for o in body.children if o.type == 'EMPTY')
    head.rotation_euler = (.04*math.cos(2*t), -.055, -.18 + .36*math.tanh(2*(t-2.1)))
    for o in head.children:
        if 'eye' in o:
            z, height = o['eye']
            o.location.z = z*blink
            o.scale.z = height*blink
        if 'lid' in o:
            for p, z in zip(o.data.splines[0].bezier_points, o['lid']):
                p.co.z = z*blink
        if 'tip' in o:
            o.data.splines[0].bezier_points[-1].co.z = o['tip'] + wind*9
    for o in body.children:
        if 'tail' in o:
            for p, z, strength in zip(o.data.splines[0].bezier_points, o['tail'], (0,0,14,35)):
                p.co.z = z + strength*wind


BLOOM = dict(strength=.28, threshold=1.6, size=.6)


def wash(name, color, power=1.0):
    m = bpy.data.materials.new(name)
    if hasattr(m, "cycles"):
        m.cycles.emission_sampling = "NONE"
    m.use_nodes = True
    tree = m.node_tree
    shader = tree.nodes.new('ShaderNodeEmission')
    shader.inputs[0].default_value = lib.hex_rgb(color)
    shader.inputs[1].default_value = power
    tree.links.new(shader.outputs[0], tree.nodes.get('Material Output').inputs[0])
    return m


def paint(name, mats, polygons):
    verts, faces, slots = [], [], []
    for index, points in polygons:
        faces.append(tuple(range(len(verts), len(verts)+len(points))))
        verts.extend(points)
        slots.append(index)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for mat in mats:
        mesh.materials.append(mat)
    for polygon, slot in zip(mesh.polygons, slots):
        polygon.material_index = slot
    return lib.link(bpy.data.objects.new(name, mesh))


def dab(x, y, z, w, h):
    return [(x+w*a, y, z+h*b) for a,b in
            [(-1,0), (-.35,.7), (.4,1), (1,.35), (.4,-.4), (-.6,-.5)]]


def landscape(r):
    # Painted flats live at different distances for actual camera parallax.
    sky = wash('Apricot horizon', 'ffbd83', 1.4)
    nt = sky.node_tree
    tex = nt.nodes.new('ShaderNodeTexCoord')
    split = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    for stop, pos, color in zip(ramp.color_ramp.elements, (.46,.75), ('ffc88b','456397')):
        stop.position = pos
        stop.color = lib.hex_rgb(color)
    ramp.color_ramp.elements.new(.54).color = lib.hex_rgb('ee947c')
    nt.links.new(tex.outputs['Generated'], split.inputs[0])
    nt.links.new(split.outputs['Z'], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], nt.nodes.get('Emission').inputs[0])
    paint('Dusk', [sky], [(0,[(-60,35,-35),(60,35,-35),(60,35,35),(-60,35,35)])])
    circle = [(7+1.65*math.cos(i*.062832),28,5.8+1.65*math.sin(i*.062832)) for i in range(100)]
    paint('Sun', [wash('Gold','ffdb98',5)], [(0,circle)])
    # Hand-placed gouache shapes. Coordinates are editable in the sky plane.
    paint('High cloud highlights', [wash('Peach','ffd6a0',1.35)], [
        (0,[(-17,22,4.3),(-12,22,4.48),(-11,22,4.8),(-9,22,4.74),
            (-8,22,4.6),(-4,22,4.52),(-7,22,4.27),(-13,22,4.18)]),
        (0,[(5,22,7.6),(7,22,7.75),(8,22,7.93),(9,22,7.81),
            (13,22,7.72),(11,22,7.58),(8,22,7.52)])])
    clouds = []
    for i in range(38):
        x,z = r.uniform(-21,21),r.uniform(3,14)
        for j in range(14):
            clouds.append((j%2,dab(x+r.uniform(-2,2),25-.003*len(clouds),
                                     z+r.uniform(-.42,.42),r.uniform(.3,2),r.uniform(.05,.38))))
    paint('Cirrus',[wash('Rose','ffad91'),wash('Light','ffcb9d',1.3)],clouds)
    for k,(y,base,color,edge) in enumerate([(19,2.4,'b67980','e39980'),
                                           (11,1.3,'665677','966377'),
                                           (6,.78,'243e56','535374')]):
        strokes = []
        def ridge(x):
            return base+y*(.057*math.sin(x*.7+k)+.027*math.sin(x*1.9)+.012*math.sin(x*5))
        for i in range(480):
            x = (i/240-1)*y
            end = x+y/240
            strokes.append((0,[(x,y,-8),(end,y,-8),(end,y,ridge(end)),(x,y,ridge(x))]))
            strokes.append((1,dab(x,y-.01,ridge(x)-r.random()*.45,.14,.034)))
        paint('Ridge '+str(k),[wash('Slate',color),wash('Ochre',edge)],strokes)
    grass = []
    for i in range(4000):
        x,y = r.uniform(-4,4),r.uniform(-1,5)
        h = r.uniform(.1,.65)+.13*math.sin(4*x)
        grass.append((r.randrange(4),[(x,y,-.2),(x+.055,y,0),(x+.18,y,h)]))
    paint('Meadow',[wash('Reed',c) for c in ('b56035','ffc45e','633440','df8936')],grass)


def build(ctx):
    p = ctx.params
    rng = random.Random(int(p.get('seed',17)))
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'AgX'
    if sc.render.engine == "CYCLES":
        sc.cycles.use_denoising = bool(p.get("denoise", False))
        sc.cycles.max_bounces = 3
        sc.cycles.sample_clamp_indirect = 1.5
    lib.world_color('#adc5fa', .42)
    landscape(rng)
    root = actor(0)
    cam = lib.camera((0,-2,1.4), (0,0,1.45), 52)
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.sensor_height = 36
    for loc,energy,color,size in [((2,2,3),470,'#ffb35c',1.6),((-2,-3,4),185,'#ffe3ca',4)]:
        lib.aim(lib.light('AREA',loc,energy,color,size),(0,0,1.45))
    density = min(.08,max(0,float(p.get('haze',.005))))
    if density:
        bpy.ops.mesh.primitive_cube_add(location=(0,7,2))
        fog = bpy.context.object
        fog.name = 'Pass mist'
        fog.scale = (9,6,6)
        m = bpy.data.materials.new('Scattering')
        m.use_nodes = True
        nt = m.node_tree
        out = nt.nodes.get('Material Output')
        nt.nodes.remove(nt.nodes.get('Principled BSDF'))
        vol = nt.nodes.new('ShaderNodeVolumeScatter')
        vol.inputs['Density'].default_value = density
        vol.inputs['Anisotropy'].default_value = .35
        nt.links.new(vol.outputs[0],out.inputs['Volume'])
        fog.data.materials.append(m)
    dust = []
    gold = wash('Pollen','ffce61',2.2)
    for i in range(55):
        o = paint('Pollen',[gold],[(0,dab(0,0,0,.003,.002))])
        dust.append((o,rng.uniform(-1.9,1.9),rng.uniform(-.72,1),rng.uniform(.5,2.4)))
    ctx.state.update(cam=cam, root=root, dust=dust)
    sc.render.dither_intensity = 0


def update(ctx,t):
    st = ctx.state
    u = min(1,max(0,t/ctx.dur))
    ease = u*u*(3-2*u)
    cam = st['cam']
    cam.location = (-.15+.26*ease,-2.05+.78*ease,1.36+.14*ease)
    lib.aim(cam,(.06,0,1.4+.11*ease))
    pose(st['root'],t)
    for i,(o,x,y,z) in enumerate(st['dust']):
        speed = .12+.05*math.sin(i)
        o.location = ((x+t*speed+1.9)%3.8-1.9,y,z+.046*math.sin(i+t*2))
        o.scale.x = 1+speed*min(1,max(0,float(ctx.params.get('shutter',.5))))/ctx.fps/.006
    if 'finished' not in st:
        grain(ctx)
        st['finished'] = True


def grain(ctx):
    amount = min(.2,max(0,float(ctx.params.get('grain',.035))))
    if not amount:
        return
    sc = bpy.context.scene
    tree = getattr(sc,'compositing_node_group',None) or sc.node_tree
    out = next(n for n in tree.nodes if n.type in ('COMPOSITE','GROUP_OUTPUT'))
    source = out.inputs[0].links[0].from_socket
    # A fixed monochrome texture avoids random frame-to-frame flicker.
    import numpy as np
    w,h = ctx.job['width'],ctx.job['height']
    noise = np.random.default_rng(int(ctx.params.get('seed',17))%2**32)
    tile = bpy.data.images.new('Silver grain',w,h,float_buffer=True)
    pixels = np.repeat(noise.random((h,w,1),dtype=np.float32),4,axis=2)
    pixels[:,:,3] = 1
    tile.pixels.foreach_set(pixels.ravel())
    tile.pack()
    image = tree.nodes.new('CompositorNodeImage')
    image.image = tile
    mix = tree.nodes.new('CompositorNodeMixRGB')
    mix.blend_type = 'OVERLAY'
    mix.inputs[0].default_value = amount
    tree.links.new(source,mix.inputs[1])
    tree.links.new(image.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],out.inputs[0])
