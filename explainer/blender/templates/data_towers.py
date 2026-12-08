"""data_towers — glowing 3D bars rise to values; camera sweeps; numbers count up.
params: values ([12,30,55,90]), labels (["2015",...] Latin/digits), highlight (index), unit ("%")
"""
import lib


def build(ctx):
    p, th = ctx.params, ctx.theme
    vals = [float(v) for v in p.get("values", [12, 30, 55, 90])][:8]
    labels = [str(x) for x in p.get("labels", [str(i + 1) for i in range(len(vals))])]
    hi = p.get("highlight", len(vals) - 1)
    vmax = max(vals) or 1
    n = len(vals)
    floor = lib.cube((0, 0, -0.05), (n * 1.6 + 3, 8, 0.1), lib.glossy("floor", "#0B1018", 0.5, 0.15))
    towers, texts = [], []
    for i, v in enumerate(vals):
        x = (i - (n - 1) / 2) * 1.5
        mat = lib.glossy(f"t{i}", "#1A2230", 0.3, 0.3, th["accent"] if i == hi else th["primary"], 4 if i == hi else 1.6)
        o = lib.cube((x, 0, 0), (0.9, 0.9, 1), mat, bevel=0.04)
        towers.append((o, 4.5 * v / vmax))
        lab = lib.text3d(labels[i] if i < len(labels) else "", (x, -0.75, 0.25), 0.38, 0.01, lib.emission(f"l{i}", th["text"], 2))
        lab.rotation_euler = (1.5708, 0, 0)
        val = lib.text3d("0", (x, 0, 0.3), 0.42, 0.02, lib.emission(f"v{i}", th["accent"] if i == hi else th["text"], 5))
        val.rotation_euler = (1.5708, 0, 0)
        texts.append((val, v))
    cam = lib.camera((-4, -9, 3.5), (0, 0, 1.8), 30)
    lib.light("AREA", (0, -5, 7), 700, "#FFFFFF", 8)
    ctx.state.update(towers=towers, texts=texts, cam=cam, unit=p.get("unit", ""))


def update(ctx, t):
    st, d = ctx.state, ctx.dur
    n = len(st["towers"])
    for i, ((o, h), (txt, v)) in enumerate(zip(st["towers"], st["texts"])):
        k = lib.out_cubic(lib.prog(t, 0.2 + i * 0.18, 1.2 + i * 0.18))
        hh = max(0.02, h * k)
        o.scale = (0.9, 0.9, hh)
        o.location.z = hh / 2
        txt.location.z = hh + 0.35
        txt.data.body = (f"{v * k:.0f}" if v >= 10 else f"{v * k:.1f}") + st["unit"]
    k = lib.in_out(lib.prog(t, 0, d))
    st["cam"].location = (lib.lerp(-4.5, 4.0, k), lib.lerp(-9.5, -8.0, k), lib.lerp(2.5, 4.5, k))
    lib.aim(st["cam"], (0, 0, 1.8))
