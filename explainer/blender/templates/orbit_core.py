"""orbit_core — glowing core, tilted rings, satellites orbit then collapse into the core.
params: count (6), fuse_at (0.6 of duration), label ("AI", Latin/digits)
"""
import math

import lib


def build(ctx):
    p, th = ctx.params, ctx.theme
    core_mat = lib.emission("core", th["primary"], 2.5)
    bpyobj = lib.sphere((0, 0, 0), 1.0, core_mat, 48)
    shell = lib.sphere((0, 0, 0), 1.35, lib.emission("shell", th["primary"], 0.8), 24)
    shell.modifiers.new("wire", "WIREFRAME").thickness = 0.015
    rings = [lib.torus((0, 0, 0), 2.4 + i * 0.7, 0.015, lib.emission(f"r{i}", th["accent"] if i % 2 else th["primary"], 3),
                       (0.4 + i * 0.5, 0.2 * i, 0)) for i in range(3)]
    sats = []
    n = int(p.get("count", 6))
    for i in range(n):
        m = lib.emission(f"s{i}", th["accent"] if i % 2 else th["good"], 8)
        sats.append((lib.sphere((0, 0, 0), 0.22, m, 16), i / n * math.tau, 2.4 + (i % 3) * 0.7, 0.4 + (i % 3) * 0.5))
    label = lib.text3d(p.get("label", "AI"), (0, -1.2, -2.1), 1.0, 0.08, lib.emission("lab", th["accent"], 10))
    label.rotation_euler = (math.pi / 2, 0, 0)
    cam = lib.camera((0, -11, 2.5), (0, 0, 0), 35)
    ctx.state.update(core=bpyobj, core_mat=core_mat, shell=shell, rings=rings, sats=sats, cam=cam, label=label,
                     fuse=float(p.get("fuse_at", 0.6)))


def update(ctx, t):
    st, d = ctx.state, ctx.dur
    tf = st["fuse"] * d
    pull = lib.in_out(lib.prog(t, tf - 1.0, tf))
    for o, ph, R, tilt in st["sats"]:
        a = ph + t * 1.3
        r = R * (1 - pull)
        o.location = (math.cos(a) * r, math.sin(a) * r * math.cos(tilt), math.sin(a) * r * math.sin(tilt))
        o.hide_render = t > tf + 0.05
    for i, ring in enumerate(st["rings"]):
        ring.rotation_euler.z = t * (0.4 + i * 0.25) * (-1 if i % 2 else 1)
        s = 1 - 0.5 * pull + 0.6 * lib.out_cubic(lib.prog(t, tf, tf + 1))
        ring.scale = (s, s, s)
    flash = max(0.0, 1 - abs(t - tf) / 0.4)
    lib.set_emission(st["core_mat"], strength=2.5 + 12 * flash + 1.5 * lib.prog(t, tf, d))
    st["shell"].rotation_euler = (t * 0.3, 0, t * 0.5)
    s = lib.out_back(lib.prog(t, tf, tf + 0.6))
    st["label"].scale = (s, s, s)
    st["label"].rotation_euler.z = t * 0.15
    a = t * 0.15
    st["cam"].location = (math.sin(a) * 11, -math.cos(a) * 11, 2.5 - pull * 1.0)
    lib.aim(st["cam"], (0, 0, 0))
