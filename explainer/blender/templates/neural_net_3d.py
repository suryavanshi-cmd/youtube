"""neural_net_3d — layers of glowing spheres, edges, travelling pulses, orbiting camera.
params: layers ([4,6,6,3]), seed (3)
"""
import math

import lib


def build(ctx):
    p, th = ctx.params, ctx.theme
    L = [max(1, min(9, int(v))) for v in p.get("layers", [4, 6, 6, 3])][:6]
    r = lib.rng(p.get("seed", 3))
    node_mat = lib.emission("node", th["primary"], 3)
    edge_mat = lib.emission("edge", th["primary"], 0.35)
    pulse_mat = lib.emission("pulse", th["accent"], 25)
    pos = []
    for li, n in enumerate(L):
        x = (li - (len(L) - 1) / 2) * 2.2
        col = []
        for i in range(n):
            z = (i - (n - 1) / 2) * 1.05
            y = r.uniform(-0.4, 0.4)
            col.append((x, y, z))
        pos.append(col)
    nodes = [[lib.sphere(pt, 0.22, node_mat, 20) for pt in col] for col in pos]
    edges = []
    for li in range(len(L) - 1):
        for a in pos[li]:
            for b in pos[li + 1]:
                lib.curve_line([a, b], edge_mat, 0.012)
                if r.random() < 0.35:
                    edges.append((a, b, lib.sphere(a, 0.07, pulse_mat, 10), r.random(), li))
    cam = lib.camera((0, -11, 1.5), (0, 0, 0), 32)
    ctx.state.update(nodes=nodes, edges=edges, cam=cam, L=L)


def update(ctx, t):
    st, d = ctx.state, ctx.dur
    a = -0.5 + 0.9 * lib.in_out(lib.prog(t, 0, d))
    rad = lib.lerp(13, 9.5, lib.out_cubic(lib.prog(t, 0, d)))
    st["cam"].location = (math.sin(a) * rad, -math.cos(a) * rad, 1.5 + math.sin(t * 0.5) * 0.6)
    lib.aim(st["cam"], (0, 0, 0))
    nL = len(st["L"])
    wave = (t * 1.2) % (nL + 1)
    for li, col in enumerate(st["nodes"]):
        for o in col:
            s = lib.out_back(lib.prog(t, li * 0.15, 0.5 + li * 0.15)) * (1 + 0.35 * max(0, 1 - abs(wave - li)))
            o.scale = (s, s, s)
    for a, b, o, ph, li in st["edges"]:
        u = (wave - li)
        if 0 <= u <= 1:
            o.location = (lib.lerp(a[0], b[0], u), lib.lerp(a[1], b[1], u), lib.lerp(a[2], b[2], u))
            o.hide_render = False
        else:
            o.hide_render = True
