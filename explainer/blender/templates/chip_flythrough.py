"""chip_flythrough — camera dives over a glowing circuit board to a central chip.
params: label ("CPU"), seed (7), color (theme primary), accent (theme accent)
"""
import math

import lib


def _path_point(pts, cum, u):
    d = u * cum[-1]
    for i in range(1, len(cum)):
        if d <= cum[i]:
            k = (d - cum[i - 1]) / max(1e-6, cum[i] - cum[i - 1])
            a, b = pts[i - 1], pts[i]
            return (lib.lerp(a[0], b[0], k), lib.lerp(a[1], b[1], k), lib.lerp(a[2], b[2], k))
    return pts[-1]


def build(ctx):
    p, th = ctx.params, ctx.theme
    col, acc = p.get("color", th["primary"]), p.get("accent", th["accent"])
    r = lib.rng(p.get("seed", 7))
    base = lib.cube((0, 0, -0.05), (16, 26, 0.1), lib.glossy("board", "#0A1420", 0.3, 0.35))
    trace_mat = lib.emission("trace", col, 1.2)
    pulse_mat = lib.emission("pulse", acc, 30)
    traces = []
    for i in range(46):
        x, y = r.uniform(-7, 7), r.uniform(-12, 12)
        if abs(x) < 1.6 and abs(y) < 1.6:
            continue
        pts = [(x, y, 0.02)]
        for _ in range(r.randint(3, 6)):
            if r.random() < 0.5:
                x = max(-7.5, min(7.5, x + r.choice([-1, 1]) * r.uniform(0.6, 2.5)))
            else:
                y = max(-12.5, min(12.5, y + r.choice([-1, 1]) * r.uniform(0.6, 3)))
            pts.append((x, y, 0.02))
        # route the last segment toward the chip
        if r.random() < 0.45:
            pts.append((max(-1.3, min(1.3, x)), y, 0.02))
            pts.append((max(-1.3, min(1.3, x)), max(-1.3, min(1.3, y)), 0.02))
        lib.curve_line(pts, trace_mat, 0.025, f"trace{i}")
        cum = [0.0]
        for a, b in zip(pts, pts[1:]):
            cum.append(cum[-1] + math.dist(a, b))
        pads = [lib.cube(pts[0], (0.18, 0.18, 0.04), trace_mat), lib.cube(pts[-1], (0.14, 0.14, 0.04), trace_mat)]
        pulse = lib.sphere(pts[0], 0.07, pulse_mat, 12)
        traces.append({"pts": pts, "cum": cum, "pulse": pulse, "speed": r.uniform(0.25, 0.7), "ph": r.random(), "pads": pads})
    chip = lib.cube((0, 0, 0.18), (2.6, 2.6, 0.36), lib.glossy("chip", "#11151C", 0.7, 0.2), bevel=0.06)
    core_mat = lib.emission("core", col, 0.8)
    core = lib.cube((0, 0, 0.37), (1.7, 1.7, 0.02), core_mat)
    for k in range(10):
        for side in range(4):
            u = -1.1 + k * 0.245
            loc = [(u, 1.42, 0.05), (u, -1.42, 0.05), (1.42, u, 0.05), (-1.42, u, 0.05)][side]
            lib.cube(loc, (0.08, 0.2, 0.05) if side < 2 else (0.2, 0.08, 0.05), lib.glossy("pin", "#B8C2CC", 1.0, 0.2))
    label = lib.text3d(p.get("label", "CPU"), (0, 0, 0.45), 0.62, 0.05, lib.emission("lbl", acc, 5))
    cam = lib.camera((0, -15, 12), (0, 0, 0), 30)
    lib.light("AREA", (0, -4, 8), 900, "#9FDFFF", 10)
    ctx.state.update(traces=traces, cam=cam, core_mat=core_mat, label=label, chip=chip)


def update(ctx, t):
    st, d = ctx.state, ctx.dur
    k = lib.in_out(lib.prog(t, 0, d * 0.9))
    cam = st["cam"]
    cam.location = (lib.lerp(0, 0.6, k), lib.lerp(-15, -3.4, k), lib.lerp(12, 3.6, k))
    lib.aim(cam, (0, lib.lerp(0, 0.2, k), 0))
    cam.rotation_euler.z += math.sin(t * 0.7) * 0.02
    for tr in st["traces"]:
        u = (t * tr["speed"] + tr["ph"]) % 1.0
        tr["pulse"].location = _path_point(tr["pts"], tr["cum"], u)
    lib.set_emission(st["core_mat"], strength=0.8 + 1.6 * lib.out_cubic(lib.prog(t, d * 0.55, d * 0.85)) + math.sin(t * 6) * 0.5)
    s = lib.out_back(lib.prog(t, d * 0.45, d * 0.7))
    st["label"].scale = (s, s, s)
