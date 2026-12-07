"""title_3d — extruded chrome title with light sweep and drifting sparks.
params: text ("AI", Latin/digits only), sub (optional Latin line)
"""
import math

import lib


def build(ctx):
    p, th = ctx.params, ctx.theme
    mat = lib.glossy("chrome", "#C9D6E3", 1.0, 0.12, th["primary"], 0.6)
    txt = lib.text3d(str(p.get("text", "AI")), (0, 0, 0.6), 2.4 if len(str(p.get("text", "AI"))) <= 4 else 1.3, 0.35, mat)
    txt.rotation_euler = (math.pi / 2, 0, 0)
    sub = None
    if p.get("sub"):
        sub = lib.text3d(str(p["sub"]), (0, 0, -1.2), 0.5, 0.04, lib.emission("sub", th["accent"], 6))
        sub.rotation_euler = (math.pi / 2, 0, 0)
    floor = lib.cube((0, 0, -2.2), (30, 30, 0.1), lib.glossy("floor", "#05080E", 0.8, 0.08))
    r = lib.rng(11)
    sparks = [(lib.sphere((r.uniform(-4, 4), r.uniform(-2, 3), r.uniform(-2, 5)), r.uniform(0.02, 0.05),
                          lib.emission(f"sp{i}", th["primary"] if i % 2 else th["accent"], 15), 8), r.random()) for i in range(40)]
    key = lib.light("AREA", (-6, -4, 3), 2500, "#FFFFFF", 2)
    rim = lib.light("AREA", (4, 3, 4), 1500, th["primary"], 3)
    cam = lib.camera((0, -12, 0.6), (0, 0, 0.3), 40)
    ctx.state.update(txt=txt, sub=sub, sparks=sparks, key=key, cam=cam)


def update(ctx, t):
    st, d = ctx.state, ctx.dur
    k = lib.out_back(lib.prog(t, 0.0, 0.8))
    st["txt"].scale = (k, k, k)
    st["txt"].rotation_euler.z = (1 - lib.out_cubic(lib.prog(t, 0, 1.2))) * -0.8 + math.sin(t * 0.8) * 0.05
    if st["sub"]:
        s = lib.out_cubic(lib.prog(t, 0.6, 1.2))
        st["sub"].scale = (s, s, s)
    st["key"].location.x = lib.lerp(-7, 7, lib.in_out(lib.prog(t, 0.2, d)))
    lib.aim(st["key"], (0, 0, 0))
    for o, ph in st["sparks"]:
        o.location.z = -2 + ((ph * 7 + t * 0.6) % 7)
    z = lib.lerp(12, 9, lib.in_out(lib.prog(t, 0, d)))
    st["cam"].location = (math.sin(t * 0.2) * 1.2, -z, 0.6)
    lib.aim(st["cam"], (0, 0, 0.3))
