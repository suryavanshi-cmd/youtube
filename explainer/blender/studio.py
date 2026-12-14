"""Studio look for realistic Blender scenes (Blender 5.x, EEVEE or Cycles). Runs inside Blender's Python.

The "studio" style: real-looking objects (PBR materials) on a seamless light backdrop that matches the
cartoon paper background, soft three-point area lighting, AgX tone mapping, shallow depth of field.
Templates named `studio_*` call setup() in build() and set `BLOOM` low so the white floor does not glow.

Everything here is deterministic: no random numbers without a seed, no keyframes (see lib.py).
"""
from __future__ import annotations

import math

import bpy
from mathutils import Vector

import lib

# Bloom settings read by render_scene.py: a bright floor must stay below the threshold.
BLOOM = {"threshold": 1.6, "strength": 0.35, "size": 0.6}


# ------------------------------------------------------------------ render profiles
# MX_RENDER_PROFILE=draft|preview|final (default preview). Measured on the M4 Mac mini: docs/styles/STUDIO_STYLE.md.
PROFILES = {
    "draft": {"eevee": 8, "cycles": 16, "rt": False},
    "preview": {"eevee": 16, "cycles": 48, "rt": False},
    "final": {"eevee": 48, "cycles": 128, "rt": True},
}


def profile():
    import os
    name = os.environ.get("MX_RENDER_PROFILE", "preview")
    return name if name in PROFILES else "preview"


# ------------------------------------------------------------------ look
def setup(ctx, backdrop="#ECEEF2", samples=None):
    """Seamless backdrop, three soft area lights, AgX view, higher EEVEE quality."""
    sc = bpy.context.scene
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:  # noqa: BLE001 — older builds: keep Standard
        pass
    prof = PROFILES[profile()]
    ee = getattr(sc, "eevee", None)
    if ee is not None and sc.render.engine.startswith("BLENDER_EEVEE"):
        for attr, val in (("taa_render_samples", samples or ctx.job.get("samples") or prof["eevee"]),
                          ("use_raytracing", prof["rt"]), ("use_shadows", True),
                          ("shadow_ray_count", 1 + prof["rt"]), ("shadow_step_count", 6),
                          ("use_gtao", prof["rt"])):
            try:
                setattr(ee, attr, val)
            except Exception:  # noqa: BLE001 — attribute names move between 4.x and 5.x
                pass
    elif sc.render.engine == "CYCLES":
        sc.cycles.samples = samples or ctx.job.get("samples") or prof["cycles"]
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.adaptive_threshold = 0.02
        sc.cycles.use_denoising = True
    lib.world_color(backdrop, 0.55)
    floor = lib.cube((0, 0, -0.05), (60, 60, 0.1), pbr("floor", backdrop, rough=0.55), name="floor")
    floor.visible_shadow = True
    key = lib.light("AREA", (-3.2, -3.4, 5.2), 900, "#FFF1E0", 3.5)
    fill = lib.light("AREA", (4.2, -2.6, 3.0), 260, "#E6EEFF", 5)
    rim = lib.light("AREA", (0.5, 5.5, 4.4), 420, "#FFFFFF", 6)
    for o in (key, fill, rim):
        lib.aim(o, (0, 0.2, 0))
    return {"floor": floor, "key": key, "fill": fill, "rim": rim}


def camera(loc, look_at=(0, 0, 0), lens=40, focus=None, fstop=4.0):
    cam = lib.camera(loc, look_at, lens)
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = focus or (Vector(look_at) - Vector(loc)).length
    return cam


def orbit(cam, t, dur, target=(0, 0.2, 0), radius=8.0, height=6.0, swing_deg=10.0, push=0.12, lens=None):
    """Slow cinematic orbit + push-in. Position is a pure function of t."""
    u = lib.clamp(t / max(1e-6, dur))
    ang = math.radians(-90 - swing_deg / 2 + swing_deg * lib.in_out(u))
    k = 1.0 - push * lib.out_cubic(u)
    intro = 1.0 + 0.25 * (1 - lib.out_cubic(lib.prog(t, 0, 0.9)))  # dolly in during the first 0.9 s
    r = radius * k * intro
    cam.location = (target[0] + r * math.cos(ang), target[1] + r * math.sin(ang), target[2] + height * k * intro)
    lib.aim(cam, target)
    cam.data.dof.focus_distance = (Vector(target) - cam.location).length
    if lens:
        cam.data.lens = lens


# ------------------------------------------------------------------ PBR materials
def _principled(m):
    return next(n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")


def pbr(name, hex_color, metallic=0.0, rough=0.5, coat=0.0, transmission=0.0, ior=1.45, emit_hex=None, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = _principled(m)
    p.inputs["Base Color"].default_value = lib.hex_rgb(hex_color)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    for key, val in (("Coat Weight", coat), ("Transmission Weight", transmission), ("IOR", ior)):
        if key in p.inputs:
            p.inputs[key].default_value = val
    if emit_hex:
        p.inputs["Emission Color"].default_value = lib.hex_rgb(emit_hex)
        p.inputs["Emission Strength"].default_value = emit
    return m


def textured(name, hex_color, metallic=0.0, rough=0.45, bump=0.15, scale=60.0, coat=0.0):
    """Principled + procedural noise bump and roughness variation (reads as a real surface, not flat CG)."""
    m = pbr(name, hex_color, metallic, rough, coat)
    nt = m.node_tree
    p = _principled(m)
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = 8.0
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    nt.links.new(tex.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = max(0.0, rough - 0.12)
    rmap.inputs["To Max"].default_value = min(1.0, rough + 0.12)
    nt.links.new(tex.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], p.inputs["Roughness"])
    return m


def glass(name="glass", tint="#FFFFFF"):
    return pbr(name, tint, 0.0, 0.03, transmission=1.0, ior=1.5)


def set_emit(mat, strength, hex_color=None):
    p = _principled(mat)
    p.inputs["Emission Strength"].default_value = strength
    if hex_color:
        p.inputs["Emission Color"].default_value = lib.hex_rgb(hex_color)


# shared material palette (realistic electronics)
def palette():
    return {
        "pcb": textured("pcb", "#0F5A35", 0.0, 0.42, bump=0.05, scale=140, coat=0.15),
        "copper": pbr("copper", "#C9844E", 1.0, 0.28),
        "gold": pbr("gold", "#E2B450", 1.0, 0.22),
        "ic": textured("ic", "#16171A", 0.0, 0.55, bump=0.08, scale=220),
        "chrome": pbr("chrome", "#D9DCE1", 1.0, 0.12),
        "plastic": pbr("plastic", "#24262B", 0.0, 0.42, coat=0.3),
        "silk": pbr("silk", "#F3F3EE", 0.0, 0.6),
        "glass": glass(),
    }


# ------------------------------------------------------------------ parts
def cylinder(loc, r, depth, mat=None, rot=(0, 0, 0), verts=48, name="cyl", bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 3
    if mat:
        lib.assign(o, mat)
    return o


def board(w, h, mats, name="board"):
    o = lib.cube((0, 0, 0.04), (w, h, 0.08), mats["pcb"], bevel=0.04, name=name)
    return o


def trace(points, mats, glow_hex="#FFB347", z=0.085, width=0.022):
    """A copper trace plus an emissive overlay whose growth is animated with set_flow()."""
    pts = [(x, y, z) for x, y in points]
    base = lib.curve_line(pts, mats["copper"], bevel=width, name="trace")
    gm = pbr("flow", "#2A1A0A", 0.0, 0.4, emit_hex=glow_hex, emit=0.0)
    glow = lib.curve_line([(x, y, z + 0.004) for x, y, _ in pts], gm, bevel=width * 1.15, name="flow")
    glow.data.bevel_factor_end = 0.0
    return {"base": base, "glow": glow, "mat": gm}


def set_flow(tr, k, strength=9.0):
    k = lib.clamp(k)
    tr["glow"].data.bevel_factor_end = k
    tr["glow"].hide_render = k <= 0.001
    set_emit(tr["mat"], strength * (0.6 + 0.4 * (k > 0.999)))


def ic(loc, size, mats, label="", name="ic"):
    """DIP chip: body, legs on both long sides, a silkscreen label in Latin letters."""
    x, y, z = loc
    w, d, h = size
    body = lib.cube((x, y, z + h / 2 + 0.08), (w, d, h), mats["ic"], bevel=0.015, name=name)
    n = max(2, int(w / 0.16))
    for i in range(n):
        px = x - w / 2 + (i + 0.5) * w / n
        for sgn in (-1, 1):
            lib.cube((px, y + sgn * (d / 2 + 0.035), z + 0.1), (0.05, 0.08, 0.03), mats["chrome"], name="pin")
    dot = cylinder((x - w / 2 + 0.1, y - d / 2 + 0.1, z + h + 0.081), 0.03, 0.004, mats["silk"], name="pin1")
    txt = None
    if label:
        txt = lib.text3d(label, (x, y, z + h + 0.085), min(0.24, w / max(2.5, len(label) * 0.62)), 0.002, mats["silk"])
    return {"body": body, "label": txt, "dot": dot}


def toggle(loc, mats, name="sw"):
    """Rocker toggle switch with a chrome lever; animate with set_toggle()."""
    x, y, z = loc
    base = lib.cube((x, y, z + 0.17), (0.42, 0.34, 0.18), mats["plastic"], bevel=0.03, name=name)
    pivot = bpy.data.objects.new(name + "_pivot", None)
    lib.link(pivot)
    pivot.location = (x, y, z + 0.27)
    lever = cylinder((0, 0, 0.17), 0.04, 0.34, mats["chrome"], name=name + "_lever")
    lever.parent = pivot
    knob = lib.sphere((0, 0, 0.35), 0.065, mats["chrome"], name=name + "_knob")
    knob.parent = pivot
    led_mat = pbr(name + "_led", "#3A0A08", 0.0, 0.2, coat=1.0, emit_hex="#FF3B2F", emit=0.0)
    led = lib.sphere((x + 0.32, y, z + 0.12), 0.05, led_mat, name=name + "_led")
    return {"base": base, "pivot": pivot, "led": led, "led_mat": led_mat}


def set_toggle(sw, k):
    """k=0 off (lever tilted back), k=1 on (tilted toward camera)."""
    sw["pivot"].rotation_euler = (math.radians(lib.lerp(28, -28, lib.clamp(k))), 0, 0)
    set_emit(sw["led_mat"], 6.0 * lib.clamp(k), "#3DFF7A" if k > 0.5 else "#FF3B2F")


def bulb(loc, mats, name="bulb", warm="#FFC46B"):
    """Glass bulb with a glowing filament, a metal screw base and a point light."""
    x, y, z = loc
    cylinder((x, y, z + 0.16), 0.17, 0.32, mats["chrome"], name=name + "_base", bevel=0.01)
    for i in range(4):
        cylinder((x, y, z + 0.04 + i * 0.075), 0.182, 0.02, mats["chrome"], name=name + "_thread")
    globe = lib.sphere((x, y, z + 0.58), 0.33, mats["glass"], seg=48, name=name + "_glass")
    fmat = pbr(name + "_fil", "#3A2A1A", 0.6, 0.3, emit_hex=warm, emit=0.0)
    fil = lib.torus((x, y, z + 0.58), 0.08, 0.012, fmat, rot=(math.radians(90), 0, 0), name=name + "_fil")
    ld = bpy.data.lights.new(name + "_light", "POINT")
    ld.energy = 0
    ld.color = lib.hex_rgb(warm)[:3]
    ld.shadow_soft_size = 0.1
    lo = lib.link(bpy.data.objects.new(name + "_light", ld))
    lo.location = (x, y, z + 0.58)
    return {"glass": globe, "fil": fil, "fil_mat": fmat, "light": ld}


def set_bulb(b, k):
    k = lib.clamp(k)
    set_emit(b["fil_mat"], 14.0 * k)
    b["light"].energy = 35.0 * k


def label(body, loc, size, mats, tilt_deg=62.0, mat=None):
    """Upright-ish 3D text facing the camera (Latin letters/digits only)."""
    t = lib.text3d(body, loc, size, 0.03 if tilt_deg else 0.004, mat or mats["plastic"])
    t.rotation_euler = (math.radians(tilt_deg), 0, 0)
    return t


# ------------------------------------------------------------------ entrances (pure functions of t)
def enter(obj, kind, t, start=0.0, dur=0.6, base_loc=None, base_scale=None):
    """pop | rise | drop | slide_l | slide_r | zoom. Call every frame with the object's rest pose."""
    k = lib.prog(t, start, start + dur)
    loc = Vector(base_loc if base_loc is not None else obj.location)
    sc = Vector(base_scale if base_scale is not None else obj.scale)
    if kind == "pop":
        obj.scale = sc * max(0.001, lib.out_back(k))
    elif kind == "zoom":
        obj.scale = sc * max(0.001, lib.out_cubic(k))
    elif kind in ("rise", "drop", "slide_l", "slide_r"):
        off = {"rise": Vector((0, 0, -3)), "drop": Vector((0, 0, 3)),
               "slide_l": Vector((-5, 0, 0)), "slide_r": Vector((5, 0, 0))}[kind]
        obj.location = loc + off * (1 - lib.out_cubic(k))
    obj.hide_render = k <= 0.0 and kind in ("pop", "zoom")
