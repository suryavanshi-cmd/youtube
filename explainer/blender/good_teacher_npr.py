"""V2 Cinema Diorama Library for Good Teacher Blender 5.2+ (`bpy`) templates.

Inspired by top viral 3D essay channels (Fern, Hoog, Imperial) fused with
@littlebitbetter7's high-contrast visual metaphor storytelling:
  - Telephoto miniature camera compression (60mm+ lens, shallow DoF f/2.4)
  - AgX High-Contrast cinematic look + architectural tiled cutaway islands
  - Blurred background monolith skylines + soft volumetric spotlight beams
  - Sculpted, sleek, faceless Fern/Little-Bit-Better human figures (no buggy toy eyes)
  - Pure deterministic function of `t` (no keyframes, no unseeded randomness).
"""
from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector

import lib
import studio

BLOOM = {"threshold": 1.15, "strength": 0.48, "size": 0.72}


def _ink_mat(color_hex: str = "#090D16"):
    name = f"gt_ink_{color_hex}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lib.hex_rgb(color_hex)
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def add_outline(obj, thickness: float = 0.010, ink_hex: str = "#090D16"):
    """Subtle architectural graphic outline via inverted-hull Solidify."""
    if obj.type != "MESH":
        return obj
    ink = _ink_mat(ink_hex)
    if len(obj.data.materials) == 0:
        obj.data.materials.append(studio.pbr("base_fallback", "#CCCCCC"))
    obj.data.materials.append(ink)
    mod = obj.modifiers.new("gt_outline", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = len(obj.data.materials) - 1
    return obj


def tiled_slab_mat(name: str, c1: str, c2: str, mortar: str, scale: float = 12.0, rough: float = 0.58):
    """Architectural tiled/blueprint grid material for diorama island decks."""
    m = studio.pbr(name, c1, metallic=0.06, rough=rough)
    nt = m.node_tree
    p = studio._principled(m)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = scale
    brick.inputs["Brick Width"].default_value = 0.5
    brick.inputs["Row Height"].default_value = 0.5
    brick.inputs["Mortar Size"].default_value = 0.018
    brick.inputs["Color1"].default_value = lib.hex_rgb(c1)
    brick.inputs["Color2"].default_value = lib.hex_rgb(c2)
    brick.inputs["Mortar"].default_value = lib.hex_rgb(mortar)
    nt.links.new(brick.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.06
    nt.links.new(brick.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    return m


def npr_mat(
    name: str,
    hex_color: str,
    *,
    rim_hex: str | None = None,
    rim_strength: float = 0.25,
    metallic: float = 0.0,
    rough: float = 0.45,
    coat: float = 0.12,
    emit_hex: str | None = None,
    emit: float = 0.0,
):
    m = studio.pbr(name, hex_color, metallic=metallic, rough=rough, coat=coat, emit_hex=emit_hex, emit=emit)
    if rim_hex and rim_strength > 0 and emit <= 0.0:
        nt = m.node_tree
        p = studio._principled(m)
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.26
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.55
        ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        ramp.color_ramp.elements[1].position = 0.90
        ramp.color_ramp.elements[1].color = lib.hex_rgb(rim_hex)
        nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = rim_strength
    return m


def beam_mat(name: str, hex_color: str, alpha: float = 0.055):
    """Silky soft volumetric-style light shaft with smooth edge fade (zero hard cone edge!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    try:
        m.blend_method = "BLEND"
    except Exception:  # noqa: BLE001
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lib.hex_rgb(hex_color)
    em.inputs["Strength"].default_value = 1.4
    # Smooth squared Facing falloff -> completely invisible at cone silhouette edges!
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.6
    nt.links.new(inv.outputs["Value"], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = alpha
    nt.links.new(pw.outputs["Value"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def water_glass_mat(name: str = "gt_water_blk", hex_color: str = "#0284C7", opacity: float = 0.24):
    """True crystal-clear cutaway glass-ocean material for EEVEE (shows submerged iceberg!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    try:
        m.blend_method = "BLEND"
    except Exception:  # noqa: BLE001
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.72, 0.92, 1.0, 1.0)
    pr = nt.nodes.new("ShaderNodeBsdfPrincipled")
    pr.inputs["Base Color"].default_value = lib.hex_rgb(hex_color)
    pr.inputs["Roughness"].default_value = 0.08
    pr.inputs["Emission Color"].default_value = lib.hex_rgb("#0EA5E9")
    pr.inputs["Emission Strength"].default_value = 0.25
    mix.inputs["Fac"].default_value = opacity
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(pr.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def palette(world: str = "obsidian"):
    is_light = world == "editorial"
    return {
        "ink_hex": "#1E2534" if is_light else "#050812",
        "slab_top": tiled_slab_mat(
            "gt_slab_top",
            "#EFE9DC" if is_light else "#121B2E",
            "#E7E0D0" if is_light else "#162138",
            "#C8BDA7" if is_light else "#233554",
            scale=14.0,
            rough=0.68 if is_light else 0.48,
        ),
        "slab_side": studio.pbr("gt_slab_side", "#CFC5B2" if is_light else "#090F1D", rough=0.72),
        "slab_trim": studio.pbr("gt_slab_trim", "#C29B47" if is_light else "#1E2F4D", metallic=0.72, rough=0.28),
        "monolith": studio.pbr("gt_monolith", "#DAD2C3" if is_light else "#131D31", rough=0.64),
        "monolith_dark": studio.pbr("gt_monolith_d", "#BFB6A5" if is_light else "#0A101E", rough=0.68),
        # Sculpted Fern / Little-Bit-Better matte architectural figure materials
        "fig_head": npr_mat("gt_fhead", "#FFFFFF" if is_light else "#EEF2F7", rim_hex="#FFE8A3", rim_strength=0.22, rough=0.30),
        "fig_coat": npr_mat("gt_fcoat", "#182A4E", rim_hex="#60A5FA", rim_strength=0.28, rough=0.56),
        "fig_muted": npr_mat("gt_fmut", "#334155" if is_light else "#24324A", rim_hex="#94A3B8", rim_strength=0.20, rough=0.60),
        "fig_pants": studio.pbr("gt_fpants", "#0F172A", rough=0.68),
        "scarf": npr_mat("gt_scarf", "#FFB703", rim_hex="#FFF3C4", rim_strength=0.45, rough=0.38),
        # Metals, glass & glowing accents
        "gold": studio.pbr("gt_gold", "#F5B82E", metallic=0.92, rough=0.20, emit_hex="#6B4200", emit=0.25),
        "gold_glow": studio.pbr("gt_gold_glow", "#FFD166", metallic=0.82, rough=0.18, emit_hex="#FFB703", emit=2.4),
        "cyan": studio.pbr("gt_cyan", "#38BDF8", metallic=0.25, rough=0.16, emit_hex="#0EA5E9", emit=2.8),
        "emerald": studio.pbr("gt_emerald", "#22C55E", metallic=0.25, rough=0.22, emit_hex="#22C55E", emit=1.8),
        "crimson": studio.pbr("gt_crimson", "#EF4444", metallic=0.16, rough=0.28, emit_hex="#DC2626", emit=2.2),
        "obsidian": studio.pbr("gt_obs", "#0E1422", metallic=0.14, rough=0.62, coat=0.0),
        "slate": studio.pbr("gt_slate", "#27354E", metallic=0.15, rough=0.48),
        "ceramic": npr_mat("gt_ceramic", "#F8FAFC", rim_hex="#FFFFFF", rim_strength=0.18, rough=0.34),
        "ink_text": studio.pbr("gt_ink_text", "#0F172A", metallic=0.1, rough=0.32),
        "accent_dark": studio.pbr("gt_acc_dark", "#0369A1", metallic=0.15, rough=0.28),
        "ice": npr_mat("gt_ice", "#38BDF8", rim_hex="#E0F2FE", rim_strength=0.85, rough=0.18, emit_hex="#0284C7", emit=0.65),
        "water_block": water_glass_mat("gt_water_blk", "#0369A1", opacity=0.22),
        "beam_gold": beam_mat("gt_beam_gold", "#FFE4A0", alpha=0.055),
        "beam_crimson": beam_mat("gt_beam_crim", "#FF4D5A", alpha=0.048),
        "beam_cyan": beam_mat("gt_beam_cyan", "#38BDF8", alpha=0.048),
    }


def setup_stage(ctx, world: str = "obsidian"):
    """Set up Fern/Hoog atmospheric stage: AgX High Contrast, directional key/rim, no flat floor glare."""
    is_light = world == "editorial"
    bg = "#E9E3D5" if is_light else "#050914"
    sc = bpy.context.scene
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - High Contrast"
    except Exception:  # noqa: BLE001
        pass

    prof = studio.PROFILES[studio.profile()]
    ee = getattr(sc, "eevee", None)
    if ee is not None and sc.render.engine.startswith("BLENDER_EEVEE"):
        for attr, val in (("taa_render_samples", ctx.job.get("samples") or prof["eevee"]),
                          ("use_raytracing", prof["rt"]), ("use_shadows", True),
                          ("shadow_ray_count", 1 + prof["rt"]), ("shadow_step_count", 6),
                          ("use_gtao", True)):
            try:
                setattr(ee, attr, val)
            except Exception:  # noqa: BLE001
                pass
    lib.world_color(bg, 0.78 if is_light else 0.16)

    # Subtle distant horizon floor far below the floating cutaway island
    far_floor = lib.cube((0, 0, -2.4), (90, 90, 0.1), studio.pbr("gt_far", "#DDD5C4" if is_light else "#040710", rough=0.95), name="far_floor")
    far_floor.visible_shadow = False

    # Dramatic Fern-style 3-point cinema lighting (strong contrast, glossy hidden on area lights!)
    key = lib.light("AREA", (-4.8, -5.2, 7.2), 1600 if is_light else 2100, "#FFF2DC", 3.6)
    fill = lib.light("AREA", (5.5, -3.5, 3.2), 280 if is_light else 320, "#60A5FA", 5.5)
    rim = lib.light("AREA", (1.2, 6.2, 5.8), 650 if is_light else 1550, "#FFB703", 4.5)
    for lgt in (key, fill, rim):
        lib.aim(lgt, (0, 0, 1.0))
        try:
            lgt.visible_glossy = False
        except Exception:  # noqa: BLE001
            pass
    return {"key": key, "fill": fill, "rim": rim, "far_floor": far_floor}


def build_diorama_island(mats: dict, w: float = 4.2, d: float = 3.4, h: float = 0.42):
    """Floating cutaway architectural diorama island with tiled grid top & brass perimeter trim."""
    top = lib.cube((0, 0, 0.04), (w, d, 0.08), mats["slab_top"], bevel=0.015, name="island_top")
    trim = lib.cube((0, 0, -0.02), (w + 0.06, d + 0.06, 0.045), mats["slab_trim"], bevel=0.01, name="island_trim")
    base = lib.cube((0, 0, -0.04 - h / 2), (w - 0.14, d - 0.14, h), mats["slab_side"], bevel=0.02, name="island_base")
    return {"top": top, "trim": trim, "base": base}


def build_skyline(mats: dict, seed: int = 17, count: int = 11, y_back: float = 6.4):
    """Blurred background architectural monoliths behind the floating diorama for cinema depth."""
    r = lib.rng(seed)
    objs = []
    for i in range(count):
        x = -6.8 + i * (13.6 / max(1, count - 1)) + (r.random() - 0.5) * 0.6
        y = y_back + r.random() * 4.2
        bw = 0.65 + r.random() * 0.95
        bh = 2.6 + r.random() * 4.8
        m = mats["monolith_dark"] if i % 2 == 0 else mats["monolith"]
        o = lib.cube((x, y, bh / 2 - 2.2), (bw, bw, bh), m, bevel=0.02, name=f"bg_tower_{i}")
        o.visible_shadow = False
        objs.append(o)
        if i % 3 == 1:
            w = lib.cube((x, y - bw / 2 - 0.02, bh * 0.55 - 2.2), (bw * 0.6, 0.04, 0.07), mats["gold_glow"], name=f"bg_win_{i}")
            objs.append(w)
    return objs


def add_spotlight_beam(loc, radius_bottom: float, height: float, mat, rot=(0, 0, 0), name="vol_beam"):
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=radius_bottom, radius2=0.14, depth=height, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    lib.assign(o, mat)
    o.visible_shadow = False
    return o


def _empty(name: str, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


def build_nova(mats: dict, loc=(0, 0, 0.08), rot_z: float = 0.0, *, hero: bool = True, scale: float = 1.0):
    """Build sleek, sculpted, faceless Fern / Little-Bit-Better architectural human figure."""
    coat = mats["fig_coat"] if hero else mats["fig_muted"]
    root = _empty("fig_root", loc)
    root.rotation_euler = (0, 0, rot_z)
    root.scale = (scale, scale, scale)
    hips = _empty("fig_hips", (0, 0, 0.82), parent=root)

    # Articulated sleek legs
    legs = {}
    for sx, tag in ((-0.105, "L"), (0.105, "R")):
        hip = _empty(f"hip_{tag}", (sx, 0, 0), parent=hips)
        u = studio.cylinder((0, 0, -0.21), 0.064, 0.42, mats["fig_pants"], name=f"thigh_{tag}")
        u.parent = hip
        knee = _empty(f"knee_{tag}", (0, 0, -0.41), parent=hip)
        l = studio.cylinder((0, 0, -0.19), 0.052, 0.38, mats["fig_pants"], name=f"shin_{tag}")
        l.parent = knee
        sh = lib.sphere((0, -0.04, -0.38), 0.068, mats["obsidian"], name=f"shoe_{tag}")
        sh.scale = (0.82, 1.45, 0.48)
        sh.parent = knee
        legs[tag] = {"hip": hip, "knee": knee}

    # Tapered tailored architectural blazer/coat torso (no blocky joints!)
    spine = _empty("fig_spine", (0, 0, 0.0), parent=hips)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.18, radius2=0.24, depth=0.72, location=(0, 0, 0.32))
    torso = bpy.context.active_object
    torso.name = "fig_torso"
    torso.scale = (1.04, 0.72, 1.0)
    bpy.ops.object.shade_smooth()
    lib.assign(torso, coat)
    torso.parent = spine
    shld = lib.sphere((0, 0, 0.67), 0.22, coat, name="fig_shoulders")
    shld.scale = (1.08, 0.72, 0.42)
    shld.parent = spine

    # Sleek neck + smooth sculpted porcelain mannequin head (zero uncanny cartoon eyes!)
    neck = studio.cylinder((0, 0, 0.76), 0.058, 0.16, mats["fig_head"], name="fig_neck")
    neck.parent = spine
    head = _empty("fig_head", (0, 0, 0.96), parent=spine)
    hm = lib.sphere((0, 0, 0), 0.175, mats["fig_head"], name="head_mesh")
    hm.scale = (0.88, 0.94, 1.08)
    hm.parent = head

    scarf_tail = None
    if hero:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.145, minor_radius=0.036, location=(0, 0, 0.70))
        sc = bpy.context.active_object
        sc.name = "fig_scarf"
        lib.assign(sc, mats["scarf"])
        sc.parent = spine
        scarf_tail = lib.cube((0.12, 0.13, 0.44), (0.10, 0.03, 0.54), mats["scarf"], bevel=0.01, name="scarf_tail")
        scarf_tail.rotation_euler = (0.18, 0.10, 0)
        scarf_tail.parent = spine
        # Minimalist sleek golden visor line accent
        vis = lib.cube((0, -0.15, 0.03), (0.22, 0.035, 0.024), mats["gold_glow"], bevel=0.006, name="gold_visor")
        vis.parent = head
    else:
        tie = lib.cube((0, -0.16, 0.48), (0.045, 0.025, 0.24), mats["cyan"], bevel=0.005, name="cyan_tie")
        tie.parent = spine

    # Articulated tapered arms
    arms = {}
    for sx, tag in ((-0.24, "L"), (0.24, "R")):
        sh = _empty(f"sh_{tag}", (sx, 0, 0.61), parent=spine)
        ua = studio.cylinder((0, 0, -0.17), 0.052, 0.34, coat, name=f"uarm_{tag}")
        ua.parent = sh
        el = _empty(f"el_{tag}", (0, 0, -0.34), parent=sh)
        la = studio.cylinder((0, 0, -0.15), 0.044, 0.30, coat, name=f"larm_{tag}")
        la.parent = el
        hd = lib.sphere((0, 0, -0.31), 0.048, mats["fig_head"], name=f"hand_{tag}")
        hd.parent = el
        arms[tag] = {"sh": sh, "el": el}

    return {"root": root, "hips": hips, "spine": spine, "head": head, "arms": arms, "legs": legs, "scarf_tail": scarf_tail}


def animate_nova(fig: dict, t: float, *, cue_boost: float = 0.0, mood: str = "teach"):
    """Deterministic Fern-style narrative pose choreography at time `t`."""
    if mood == "run":
        ph = t * 8.2
        fig["hips"].location.z = 0.82 + abs(math.sin(ph)) * 0.08
        fig["spine"].rotation_euler = (-0.28, 0.0, 0.0)
        fig["head"].rotation_euler = (0.18, 0.0, 0.0)
        fig["legs"]["L"]["hip"].rotation_euler = (math.sin(ph) * 0.72, 0, 0)
        fig["legs"]["R"]["hip"].rotation_euler = (-math.sin(ph) * 0.72, 0, 0)
        fig["legs"]["L"]["knee"].rotation_euler = (-max(0.0, -math.cos(ph)) * 0.85, 0, 0)
        fig["legs"]["R"]["knee"].rotation_euler = (-max(0.0, math.cos(ph)) * 0.85, 0, 0)
        fig["arms"]["L"]["sh"].rotation_euler = (-math.sin(ph) * 0.68, 0.1, 0)
        fig["arms"]["R"]["sh"].rotation_euler = (math.sin(ph) * 0.68, -0.1, 0)
        fig["arms"]["L"]["el"].rotation_euler = (1.15, 0, 0)
        fig["arms"]["R"]["el"].rotation_euler = (1.15, 0, 0)
    else:
        fig["hips"].location.z = 0.82 + 0.016 * math.sin(t * 2.2)
        fig["spine"].rotation_euler = (0.03 * math.sin(t * 1.4), 0.0, 0.08 * math.sin(t * 0.85))
        fig["head"].rotation_euler = (0.14 + 0.04 * math.sin(t * 1.6), 0.0, 0.10 * math.sin(t * 1.1))
        fig["arms"]["R"]["sh"].rotation_euler = (0.72 + 0.15 * math.sin(t * 2.4) + cue_boost * 0.18, -0.25, 0.12)
        fig["arms"]["R"]["el"].rotation_euler = (0.45, 0, 0)
        fig["arms"]["L"]["sh"].rotation_euler = (0.22 - 0.10 * math.sin(t * 2.0), 0.18, -0.08)
        fig["arms"]["L"]["el"].rotation_euler = (0.38, 0, 0)
    if fig["scarf_tail"] is not None:
        fig["scarf_tail"].rotation_euler = (0.18 + 0.12 * math.sin(t * 3.0), 0.10 + 0.06 * math.cos(t * 2.2), 0.0)


def import_bob_glb(glb_path: str | Path, loc=(0, 0, 0.08), scale: float = 1.0):
    p = Path(glb_path)
    if not p.is_file():
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(p))
    added = [o for o in bpy.data.objects if o not in before]
    holder = _empty(f"bob_{p.stem}", loc)
    holder.scale = (scale, scale, scale)
    for o in added:
        if o.parent is None:
            o.parent = holder
    return holder
