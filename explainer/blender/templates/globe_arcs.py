"""globe_arcs — wireframe globe, glowing arcs between cities, pulses ride the arcs.
params: arcs (14), seed (5), focus ([lat, lon] point all arcs start from; optional)
"""
import math

import lib


def ll(lat, lon, r=2.0):
    la, lo = math.radians(lat), math.radians(lon)
    return (r * math.cos(la) * math.cos(lo), r * math.cos(la) * math.sin(lo), r * math.sin(la))


def build(ctx):
    p, th = ctx.params, ctx.theme
    r = lib.rng(p.get("seed", 5))
    root = lib.link(__import__("bpy").data.objects.new("globe_root", None))
    g = lib.sphere((0, 0, 0), 2.0, lib.emission("globe", th["primary"], 0.9), 48)
    g.modifiers.new("wire", "WIREFRAME").thickness = 0.01
    inner = lib.sphere((0, 0, 0), 1.97, lib.glossy("inner", "#06101C", 0.2, 0.6), 48)
    for o in (g, inner):
        o.parent = root
    focus = p.get("focus")
    arcs = []
    for i in range(int(p.get("arcs", 14))):
        a = ll(*(focus if focus else (r.uniform(-50, 60), r.uniform(-180, 180))))
        b = ll(r.uniform(-50, 60), r.uniform(-180, 180))
        pts = lib.arc_points(a, b, 0.6 + 0.4 * r.random(), 40)
        mat = lib.emission(f"arc{i}", th["accent"] if i % 3 == 0 else th["primary"], 6)
        c = lib.curve_line(pts, mat, 0.012)
        c.parent = root
        c.data.bevel_factor_mapping_end = "SPLINE"
        dot = lib.sphere(b, 0.05, lib.emission(f"d{i}", th["good"], 12), 10)
        dot.parent = root
        pulse = lib.sphere(a, 0.045, lib.emission(f"p{i}", "#FFFFFF", 20), 8)
        pulse.parent = root
        arcs.append((c, pts, dot, pulse, r.uniform(0, 0.5)))
    cam = lib.camera((0, -8.5, 1.2), (0, 0, 0), 38)
    ctx.state.update(root=root, arcs=arcs, cam=cam)


def update(ctx, t):
    st, d = ctx.state, ctx.dur
    st["root"].rotation_euler = (0.35, 0, -0.6 + t * 0.25)
    for c, pts, dot, pulse, delay in st["arcs"]:
        k = lib.out_cubic(lib.prog(t, 0.3 + delay * d * 0.6, 1.3 + delay * d * 0.6))
        c.data.bevel_factor_end = max(0.001, k)
        dot.scale = (k, k, k)
        u = (t * 0.6 + delay * 3) % 1.0
        idx = min(len(pts) - 1, int(u * (len(pts) - 1)))
        pulse.location = pts[idx]
        pulse.hide_render = k < 1
    z = lib.lerp(9.5, 7.2, lib.in_out(lib.prog(t, 0, d)))
    st["cam"].location = (0, -z, 1.2)
    lib.aim(st["cam"], (0, 0, 0))
