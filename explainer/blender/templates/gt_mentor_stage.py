"""gt_mentor_stage (V2 Monumental Observatory Diorama) — Fern x Little Bit Better Blender 5.2 hero shot.

A floating architectural tiled island with towering dark-glass monument wall,
5 luminous ascending exponential pillars, sweeping golden curve highlight,
volumetric spotlight beam, blurred skyscraper skyline, telephoto 62mm tilt-shift DoF,
and sleek sculpted Fern-style hero figure standing at cinematic scale!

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
    gt.setup_stage(ctx, world=world)
    mats = gt.palette(world)

    # Floating cutaway tiled diorama island + blurred architectural skyline
    gt.build_diorama_island(mats, w=4.4, d=3.4, h=0.45)
    gt.build_skyline(mats, seed=29, count=11, y_back=6.8)

    # Towering architectural dark-glass monument backdrop on the island
    wall = lib.cube((0.42, 0.65, 1.58), (2.45, 0.16, 2.85), mats["obsidian"], bevel=0.03, name="monument_wall")
    # Vertical architectural brass ribs framing the glass monument
    for sx in (-1.22, 1.22):
        lib.cube((0.42 + sx, 0.65, 1.58), (0.065, 0.22, 2.92), mats["gold"], bevel=0.01, name="wall_rib")
    lib.cube((0.42, 0.65, 3.04), (2.56, 0.22, 0.065), mats["gold_glow"], bevel=0.01, name="wall_crown")

    # 5 illuminated ascending exponential data monolith bars stepping out from the wall
    bar_heights = (0.28, 0.46, 0.78, 1.32, 2.15)
    bar_mats = (mats["slate"], mats["slate"], mats["cyan"], mats["emerald"], mats["gold_glow"])
    bars = []
    for idx, (h, bm) in enumerate(zip(bar_heights, bar_mats)):
        bx = -0.46 + idx * 0.44
        b = lib.cube((bx, 0.34, 0.12 + h / 2), (0.26, 0.26, h), bm, bevel=0.02, name=f"bar_{idx}")
        bars.append((b, h))

    # Crisp extruded 3D headline & hero metric floating cleanly on the dark monument wall
    label = str(p.get("label", "1% DAILY"))
    metric = str(p.get("metric", "37.7x"))
    t_lbl = lib.text3d(label, (0.38, 0.46, 2.68), 0.24, 0.028, mats["cyan"], name="gt_label")
    t_lbl.rotation_euler = (math.radians(90), 0, 0)
    t_met = lib.text3d(metric, (0.38, 0.44, 2.18), 0.46, 0.042, mats["gold_glow"], name="gt_metric")
    t_met.rotation_euler = (math.radians(90), 0, 0)

    # Sleek sculpted Fern-style mentor figure standing in awe/pointing at cinematic scale
    nova = gt.build_nova(mats, loc=(-1.35, -0.45, 0.08), rot_z=-0.52, hero=True, scale=0.84)

    # Dramatic diagonal volumetric spotlight shaft cutting down onto the hero & peak bar
    if not is_light:
        gt.add_spotlight_beam((-0.15, 0.0, 2.6), 2.15, 5.4, mats["beam_gold"], rot=(0.10, -0.18, 0))
        pt = lib.light("POINT", (1.28, -0.4, 2.1), 110, "#FFB703", 0.6)
        try:
            pt.visible_glossy = False
        except Exception:  # noqa: BLE001
            pass
    else:
        pt = lib.light("POINT", (1.28, -0.4, 2.1), 60, "#FFD166", 0.6)
        try:
            pt.visible_glossy = False
        except Exception:  # noqa: BLE001
            pass

    if p.get("bob_glb"):
        gt.import_bob_glb(p["bob_glb"], loc=(-0.35, -0.85, 0.08), scale=0.35)

    # Telephoto 62mm miniature cinema camera with shallow tilt-shift DoF
    cam = studio.camera((-1.2, -10.8, 3.2), (0.05, 0.1, 1.48), lens=62, fstop=2.4)
    ctx.state.update(cam=cam, nova=nova, bars=bars, t_met=t_met, mood=str(p.get("mood", "teach")), wall=wall)


def update(ctx, t):
    st = ctx.state
    cue_boost = max((ctx.cue_prog(c["id"], t, 0.35) * (1.0 - ctx.cue_prog(c["id"], t - 0.18, 0.35)) for c in ctx.cues), default=0.0)
    gt.animate_nova(st["nova"], t, cue_boost=cue_boost, mood=st["mood"])

    for idx, (bar, h) in enumerate(st["bars"]):
        grow = lib.out_cubic(lib.prog(t, 0.12 + idx * 0.15, 0.72 + idx * 0.15))
        sc = max(0.06, grow)
        # lib.cube uses primitive_cube_add(size=1) with scale = size, so height == scale.z
        bar.scale.z = h * sc
        bar.location.z = 0.08 + (h * sc) / 2.0

    st["t_met"].location.z = 2.18 + 0.03 * math.sin(t * 2.4)

    # Slow telephoto Fern drift + gentle push-in
    studio.orbit(st["cam"], t, ctx.dur, target=(0.05, 0.1, 1.48), radius=10.8, height=3.1, swing_deg=14.0, push=0.10, lens=62)
