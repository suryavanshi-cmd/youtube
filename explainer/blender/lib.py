"""Shared Blender helpers (Blender 4.2 – 5.x). Runs inside Blender's Python.

Design: templates are deterministic. build(ctx) creates objects once;
update(ctx, t) sets every animated value from scene time t (seconds).
The renderer loops frames itself, so no keyframes/fcurves are needed —
this keeps templates portable across Blender's changing animation API.
"""
from __future__ import annotations

import math
import os
import random

import bpy
from mathutils import Vector

FONT_DIR = os.environ.get("MX_FONTS") or os.path.join(os.path.dirname(__file__), "..", "..", "assets", "fonts")


# ------------------------------------------------------------------ easing
def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def prog(t, a, b):
    return clamp((t - a) / max(1e-6, b - a))


def out_cubic(x):
    return 1 - (1 - x) ** 3


def in_out(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def out_back(x):
    c1 = 1.70158
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def lerp(a, b, k):
    return a + (b - a) * k


def hex_rgb(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


# ------------------------------------------------------------------ scene setup
def reset(width, height, fps, engine="eevee", samples=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, height, 100
    r.fps = fps
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.film_transparent = False
    if engine == "cycles":
        r.engine = "CYCLES"
        sc.cycles.samples = samples or 48
        sc.cycles.use_denoising = True
        try:
            sc.cycles.device = "GPU" if _enable_gpu() else "CPU"
        except Exception:  # noqa: BLE001
            pass
    else:
        for name in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try:
                r.engine = name
                break
            except TypeError:
                continue
        try:
            sc.eevee.taa_render_samples = samples or 32
        except Exception:  # noqa: BLE001
            pass
    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
    except Exception:  # noqa: BLE001
        pass
    world = bpy.data.worlds.new("World")
    sc.world = world
    return sc


def _enable_gpu():
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                if any(d.type == kind for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = True
                    return True
            except Exception:  # noqa: BLE001
                continue
    except Exception:  # noqa: BLE001
        pass
    return False


def world_color(hex_bg, strength=1.0):
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = hex_rgb(hex_bg)
    bg.inputs[1].default_value = strength
    out = w.node_tree.nodes.get("World Output") or w.node_tree.nodes.new("ShaderNodeOutputWorld")
    w.node_tree.links.new(bg.outputs[0], out.inputs[0])


def bloom(strength=0.9, threshold=0.6, size=0.7):
    """Compositor bloom. Blender 5 uses node-group compositing; 4.x uses scene.node_tree."""
    sc = bpy.context.scene
    try:
        if hasattr(sc, "compositing_node_group"):
            ng = bpy.data.node_groups.new("MXComp", "CompositorNodeTree")
            ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            rl = ng.nodes.new("CompositorNodeRLayers")
            gl = ng.nodes.new("CompositorNodeGlare")
            out = ng.nodes.new("NodeGroupOutput")
            gl.inputs["Type"].default_value = "Bloom"
            gl.inputs["Threshold"].default_value = threshold
            gl.inputs["Strength"].default_value = strength
            gl.inputs["Size"].default_value = size
            ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
            ng.links.new(gl.outputs["Image"], out.inputs[0])
            sc.compositing_node_group = ng
        else:
            sc.use_nodes = True
            tree = sc.node_tree
            tree.nodes.clear()
            rl = tree.nodes.new("CompositorNodeRLayers")
            gl = tree.nodes.new("CompositorNodeGlare")
            comp = tree.nodes.new("CompositorNodeComposite")
            gl.glare_type = "BLOOM" if "BLOOM" in [e.identifier for e in gl.bl_rna.properties["glare_type"].enum_items] else "FOG_GLOW"
            gl.threshold = threshold
            try:
                gl.size = 8
            except Exception:  # noqa: BLE001
                pass
            tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
            tree.links.new(gl.outputs["Image"], comp.inputs["Image"])
    except Exception as e:  # noqa: BLE001 — bloom is cosmetic
        print("MX_WARN bloom disabled:", e)


# ------------------------------------------------------------------ materials
def emission(name, hex_color, strength=4.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em.inputs["Color"].default_value = hex_rgb(hex_color)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def set_emission(mat, strength=None, color=None):
    em = next(n for n in mat.node_tree.nodes if n.bl_idname == "ShaderNodeEmission")
    if strength is not None:
        em.inputs["Strength"].default_value = strength
    if color is not None:
        em.inputs["Color"].default_value = color if len(color) == 4 else (*color, 1)


def glossy(name, hex_color, metallic=0.6, rough=0.25, emit_hex=None, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = hex_rgb(hex_color)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    if emit_hex:
        p.inputs["Emission Color"].default_value = hex_rgb(emit_hex)
        p.inputs["Emission Strength"].default_value = emit
    return m


def assign(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
    return obj


# ------------------------------------------------------------------ objects
def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def cube(loc=(0, 0, 0), size=(1, 1, 1), mat=None, bevel=0.0, name="cube"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 3
    if mat:
        assign(o, mat)
    return o


def sphere(loc=(0, 0, 0), r=0.2, mat=None, seg=24, name="sphere"):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    if mat:
        assign(o, mat)
    return o


def torus(loc=(0, 0, 0), major=1.0, minor=0.02, mat=None, rot=(0, 0, 0), name="ring"):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc, rotation=rot,
                                     major_segments=96, minor_segments=8)
    o = bpy.context.active_object
    o.name = name
    if mat:
        assign(o, mat)
    return o


def curve_line(points, mat=None, bevel=0.01, name="line"):
    """Poly curve through points; animate growth via obj.data.bevel_factor_end."""
    cd = bpy.data.curves.new(name, "CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = bevel
    cd.bevel_resolution = 2
    sp = cd.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    cd.use_fill_caps = True
    o = link(bpy.data.objects.new(name, cd))
    if mat:
        o.data.materials.append(mat)
    return o


def arc_points(a, b, height=1.0, n=32):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    up = mid.normalized() if mid.length > 1e-4 else Vector((0, 0, 1))
    pts = []
    for i in range(n + 1):
        u = i / n
        p = a.lerp(b, u) + up * math.sin(math.pi * u) * height
        pts.append(tuple(p))
    return pts


def text3d(body, loc=(0, 0, 0), size=1.0, extrude=0.08, mat=None, align="CENTER", name="text"):
    cd = bpy.data.curves.new(name, "FONT")
    cd.body = body
    cd.size = size
    cd.extrude = extrude
    cd.bevel_depth = extrude * 0.25
    cd.align_x = align
    cd.align_y = "CENTER"
    for fn in ("Mukta-ExtraBold.ttf", "Archivo.ttf"):
        fp = os.path.join(FONT_DIR, fn)
        if os.path.exists(fp):
            try:
                cd.font = bpy.data.fonts.load(fp, check_existing=True)
                break
            except Exception:  # noqa: BLE001
                pass
    o = link(bpy.data.objects.new(name, cd))
    o.location = loc
    if mat:
        o.data.materials.append(mat)
    return o


def camera(loc, look_at=(0, 0, 0), lens=35):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    r = bpy.context.scene.render
    if r.resolution_x > r.resolution_y:
        cd.sensor_fit = "VERTICAL"
        cd.sensor_height = 48.0
    else:
        cd.sensor_fit = "AUTO"
    o = link(bpy.data.objects.new("cam", cd))
    o.location = loc
    aim(o, look_at)
    bpy.context.scene.camera = o
    return o


def aim(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def light(kind="AREA", loc=(0, 0, 5), energy=500, color="#FFFFFF", size=4):
    ld = bpy.data.lights.new("l", kind)
    ld.energy = energy
    ld.color = hex_rgb(color)[:3]
    if kind == "AREA":
        ld.size = size
    o = link(bpy.data.objects.new("l", ld))
    o.location = loc
    aim(o, (0, 0, 0))
    return o


def rng(seed):
    return random.Random(seed)
