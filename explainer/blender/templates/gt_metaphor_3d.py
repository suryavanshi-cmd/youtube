"""gt_metaphor_3d (V2 Fern x Hoog Architectural Cutaway Dioramas) — Blender 5.2+ (`bpy`).

Modes (params.mode):
  treadmill  Floating cutaway studio island with recessed neon-crimson treadmill, full
             articulated sprinting Fern figure, dark-glass telemetry console (`0% ESCAPE`),
             overhead spotlight cone, and blurred city monoliths!
  iceberg    True architectural cutaway glass-ocean cross-section tank: frosted snow peak
             with tiny figure above water (`10% RESULTS`) + backlit submerged crystal
             monolith & structural foundation pillars below (`90% SYSTEMS`) + rising bubbles!
  scale      Floating gallery slab with brushed-brass fulcrum lifting heavy stone block
             with radiant cyan/gold leverage cube!
  stairs     Monument-Valley stepped compounding terraces rising into a warm golden doorway!

Latin/digits only in params (Marathi/Hindi captions are rendered by libass).
"""
from __future__ import annotations

import math

import bpy

import good_teacher_npr as gt
import lib
import studio

BLOOM = gt.BLOOM


def build(ctx):
    p = ctx.params
    world = str(p.get("world", "obsidian"))
    is_light = world == "editorial"
    mode = str(p.get("mode", "scale"))
    gt.setup_stage(ctx, world=world)
    mats = gt.palette(world)
    st = {"mode": mode}

    gt.build_skyline(mats, seed=41 if mode == "treadmill" else 73, count=11, y_back=7.0)

    if mode == "treadmill":
        gt.build_diorama_island(mats, w=4.2, d=4.2, h=0.45)
        # Industrial dark-slate treadmill chassis & recessed track rails
        lib.cube((0, 0, 0.24), (1.72, 2.95, 0.30), mats["obsidian"], bevel=0.04, name="tm_deck")
        for sx in (-0.82, 0.82):
            lib.cube((sx, 0, 0.39), (0.08, 2.98, 0.06), mats["slab_trim"], bevel=0.01, name="tm_rail")
        # Animated recessed neon-crimson speed slats
        slats = []
        for idx in range(10):
            y = -1.2 + idx * 0.26
            sl = lib.cube((0, y, 0.40), (1.42, 0.13, 0.035), mats["crimson"] if idx % 2 == 0 else mats["slate"], bevel=0.008, name=f"slat_{idx}")
            slats.append(sl)
        # Sleek angled architectural handrails + elevated dark-glass telemetry console (clears runner head!)
        for sx in (-0.72, 0.72):
            studio.cylinder((sx, 1.15, 1.24), 0.048, 1.88, mats["slab_trim"], name=f"post_{sx}")
            studio.cylinder((sx, 0.45, 1.22), 0.038, 1.42, mats["slab_trim"], rot=(math.radians(90), 0, 0), name=f"bar_{sx}")
        lib.cube((0, 1.18, 2.24), (1.72, 0.16, 0.56), mats["obsidian"], bevel=0.03, name="tm_console")
        lib.cube((0, 1.18, 2.54), (1.76, 0.18, 0.055), mats["crimson"], name="tm_bar_top")
        lbl = lib.text3d(str(p.get("label", "0% ESCAPE")), (0, 1.06, 2.18), 0.24, 0.028, mats["gold_glow"], name="tm_lbl")
        lbl.rotation_euler = (math.radians(90), 0, 0)

        # FULL articulated sculpted Fern-style human sprinting on the treadmill!
        runner = gt.build_nova(mats, loc=(0, -0.08, 0.42), rot_z=math.pi, hero=False, scale=0.84)
        gt.add_spotlight_beam((0, 0.0, 2.9), 2.1, 5.4, mats["beam_crimson"], name="tm_beam")
        pt = lib.light("POINT", (0, -0.9, 0.72), 90, "#FF4D5A", 0.6)
        try:
            pt.visible_glossy = False
        except Exception:  # noqa: BLE001
            pass

        st.update(slats=slats, runner=runner)
        target = (0.0, 0.08, 1.38)
        radius, height, lens = 10.4, 3.2, 60
    elif mode == "iceberg":
        # True Architectural Cutaway Ocean Cross-Section Diorama Tank!
        gt.build_diorama_island(mats, w=4.6, d=3.6, h=0.38)
        # Cutaway rectangular ocean block (translucent deep teal glass walls!)
        lib.cube((0, 0, 1.08), (3.85, 2.65, 1.98), mats["water_block"], bevel=0.02, name="ocean_tank")
        # Thin brass/cyan waterline corner frame framing the cutaway tank
        for sz in (0.10, 2.08):
            lib.cube((0, -1.33, sz), (3.92, 0.05, 0.045), mats["cyan"], name=f"tank_rim_{sz}")
        # Sculpted faceted snowy iceberg peak above water (10% visible results)
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.64, radius2=0.05, depth=0.92, location=(0, 0, 2.52))
        tip = bpy.context.active_object
        tip.name = "ice_tip"
        lib.assign(tip, mats["ceramic"])
        # Secondary side ridge for organic glacier silhouette
        bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.38, radius2=0.06, depth=0.62, location=(0.38, 0.12, 2.34))
        tip2 = bpy.context.active_object
        tip2.name = "ice_tip2"
        lib.assign(tip2, mats["ceramic"])
        # Tiny sculpted figure standing near the peak for monumental scale!
        climber = gt.build_nova(mats, loc=(-0.38, -0.35, 2.08), rot_z=-0.35, hero=True, scale=0.34)
        # Massive backlit crystalline monolith submerged inside cutaway tank (90% hidden systems)
        bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=1.42, radius2=0.18, depth=1.88, location=(0, 0, 1.12), rotation=(math.pi, 0, 0.25))
        sub = bpy.context.active_object
        sub.name = "ice_submerged"
        lib.assign(sub, mats["ice"])
        # Glowing submerged structural foundation pillars flanking the crystal core
        for sx in (-1.15, 1.15):
            lib.cube((sx, 0.15, 0.92), (0.28, 0.28, 1.45), mats["slate"], bevel=0.02, name=f"sub_pil_{sx}")
        # Rising glowing underwater air bubbles
        r = lib.rng(91)
        bubbles = []
        for i in range(14):
            bx = (r.random() - 0.5) * 3.0
            by = -1.1 + r.random() * 1.4
            bz = 0.25 + r.random() * 1.55
            b = lib.sphere((bx, by, bz), 0.045 + r.random() * 0.04, mats["cyan"], name=f"bub_{i}")
            bubbles.append((b, bz, 0.25 + r.random() * 0.35))
        pt = lib.light("POINT", (0, -1.6, 1.1), 160, "#38BDF8", 0.8)
        try:
            pt.visible_glossy = False
        except Exception:  # noqa: BLE001
            pass

        top_mat = mats["ink_text"] if is_light else mats["gold_glow"]
        bot_mat = mats["gold_glow"] if not is_light else mats["ink_text"]
        t_top = lib.text3d(str(p.get("top_label", "10% RESULTS")), (0, -1.42, 3.16), 0.26, 0.032, top_mat, name="ice_top_lbl")
        t_top.rotation_euler = (math.radians(90), 0, 0)
        t_bot = lib.text3d(str(p.get("bot_label", "90% SYSTEMS")), (0, -1.52, 0.76), 0.30, 0.036, bot_mat, name="ice_bot_lbl")
        t_bot.rotation_euler = (math.radians(90), 0, 0)
        st.update(tip=tip, tip2=tip2, sub=sub, climber=climber, bubbles=bubbles)
        target = (0.0, 0.0, 1.55)
        radius, height, lens = 11.4, 2.55, 62
    elif mode == "stairs":
        gt.build_diorama_island(mats, w=4.8, d=3.2, h=0.45)
        heights = (0.24, 0.42, 0.74, 1.24, 1.92, 2.86)
        bmats = (mats["monolith_dark"], mats["slate"], mats["cyan"], mats["emerald"], mats["gold"], mats["gold_glow"])
        pillars = []
        for idx, (h, bm) in enumerate(zip(heights, bmats)):
            x = -1.55 + idx * 0.62
            o = lib.cube((x, 0.0, 0.08 + h / 2), (0.50, 1.15, h), bm, bevel=0.025, name=f"stair_{idx}")
            pillars.append((o, x, h))
        # Radiant golden doorway at summit
        top_x, top_h = pillars[-1][1], pillars[-1][2]
        lib.cube((top_x + 0.1, 0.35, top_h + 0.68), (0.55, 0.08, 1.18), mats["gold_glow"], name="summit_portal")
        gt.add_spotlight_beam((top_x, 0.2, top_h + 1.4), 1.2, 3.6, mats["beam_gold"])
        seeker = gt.build_nova(mats, loc=(pillars[0][1], -0.1, 0.32), rot_z=-math.pi / 2, hero=False, scale=0.62)
        st.update(pillars=pillars, seeker=seeker)
        target = (0.05, 0.0, 1.52)
        radius, height, lens = 11.6, 3.4, 62
    else:
        # Architectural Brass Leverage Fulcrum Diorama
        gt.build_diorama_island(mats, w=4.8, d=3.4, h=0.45)
        lib.cube((0, 0, 0.14), (3.4, 1.5, 0.12), mats["obsidian"], bevel=0.02, name="scale_tray")
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.42, radius2=0.04, depth=1.08, location=(0, 0, 0.74), rotation=(0, 0, math.pi / 4))
        fulc = bpy.context.active_object
        fulc.name = "fulcrum"
        lib.assign(fulc, mats["gold"])

        pivot = bpy.data.objects.new("beam_pivot", None)
        bpy.context.collection.objects.link(pivot)
        pivot.location = (0, 0, 1.32)

        beam = lib.cube((0, 0, 0), (3.5, 0.32, 0.14), mats["gold"], bevel=0.02, name="beam")
        beam.parent = pivot
        effort = lib.cube((-1.36, 0, 0.46), (0.76, 0.76, 0.76), mats["slate"], bevel=0.04, name="effort_block")
        effort.parent = pivot
        lib.cube((-1.36, 0, 0.46), (0.80, 0.80, 0.08), mats["crimson"], name="effort_band").parent = pivot
        lev_orb = lib.sphere((1.36, 0, 0.48), 0.38, mats["cyan"], name="leverage_orb")
        lev_orb.parent = pivot
        bpy.ops.mesh.primitive_torus_add(major_radius=0.56, minor_radius=0.026, location=(1.36, 0, 0.48))
        halo = bpy.context.active_object
        halo.name = "orb_halo"
        lib.assign(halo, mats["gold_glow"])
        halo.parent = pivot

        lbl_mat = mats["ink_text"] if is_light else mats["gold_glow"]
        t_lbl = lib.text3d(str(p.get("label", "LEVERAGE")), (0, -0.35, 2.52), 0.32, 0.036, lbl_mat, name="scale_lbl")
        t_lbl.rotation_euler = (math.radians(90), 0, 0)
        st.update(pivot=pivot, halo=halo, lev_orb=lev_orb)
        target = (0.0, 0.0, 1.38)
        radius, height, lens = 10.8, 3.2, 62

    cam = studio.camera((0.0, -radius, height), target, lens=lens, fstop=2.4)
    st.update(cam=cam, target=target, radius=radius, height=height, lens=lens)
    ctx.state.update(st)


def update(ctx, t):
    st = ctx.state
    mode = st["mode"]
    u = lib.clamp(t / max(0.01, ctx.dur))

    if mode == "treadmill":
        for idx, sl in enumerate(st["slats"]):
            sl.location.y = ((idx * 0.26 - t * 2.4) % 2.60) - 1.30
        gt.animate_nova(st["runner"], t, mood="run")
    elif mode == "iceberg":
        bob = 0.04 * math.sin(t * 1.6)
        st["tip"].location.z = 2.52 + bob
        st["tip2"].location.z = 2.34 + bob
        st["sub"].location.z = 1.12 + bob
        st["sub"].rotation_euler.z = 0.25 + 0.08 * math.sin(t * 0.7)
        gt.animate_nova(st["climber"], t, mood="teach")
        for b, z0, spd in st["bubbles"]:
            b.location.z = 0.22 + ((z0 + t * spd) % 1.65)
    elif mode == "stairs":
        pillars = st["pillars"]
        for idx, (obj, _x, h) in enumerate(pillars):
            g = lib.out_cubic(lib.prog(t, idx * 0.18, 0.62 + idx * 0.18))
            sc = max(0.06, g)
            obj.scale.z = h * sc
            obj.location.z = 0.08 + (h * sc) / 2.0
        pos_f = lib.out_cubic(u) * (len(pillars) - 1)
        i0 = min(len(pillars) - 1, int(pos_f))
        i1 = min(len(pillars) - 1, i0 + 1)
        fr = pos_f - i0
        sx = lib.lerp(pillars[i0][1], pillars[i1][1], fr)
        sz = lib.lerp(pillars[i0][2], pillars[i1][2], fr) + 0.08
        st["seeker"]["root"].location = (sx, -0.1, sz)
        gt.animate_nova(st["seeker"], t, mood="run")
    else:
        tilt = lib.lerp(0.24, -0.22, lib.out_cubic(lib.prog(t, 0.2, ctx.dur * 0.65))) + 0.015 * math.sin(t * 2.1)
        st["pivot"].rotation_euler = (0, tilt, 0)
        st["halo"].rotation_euler = (t * 1.4, t * 2.0, 0)
        pulse = 1.0 + 0.07 * math.sin(t * 4.2)
        st["lev_orb"].scale = (pulse, pulse, pulse)

    studio.orbit(st["cam"], t, ctx.dur, target=st["target"], radius=st["radius"], height=st["height"], swing_deg=16.0, push=0.10, lens=st["lens"])
