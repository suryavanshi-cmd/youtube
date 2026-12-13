"""studio_switch — a transistor is a switch pressed by electricity (realistic studio look).

A battery drives a loop through a TO-92 transistor to a bulb. Until the gate button is pressed, current
pulses stop at the transistor; after the press they flow through and the bulb lights.
params:
  press_at  fraction of the scene (0-1) or a cue id when the gate is pressed (default 0.4)
  label     optional Latin silkscreen next to the button (default "GATE")
"""
import math

import lib
import studio

BLOOM = studio.BLOOM

LOOP = [(0.55, -1.55), (1.05, -1.55), (1.05, 0.05), (1.05, 1.5), (0.35, 1.5),   # + side, through transistor
        (-0.35, 1.5), (-1.05, 1.5), (-1.05, -1.55), (-0.55, -1.55)]           # return to battery
T_INDEX = 2  # LOOP point where the transistor sits


def _cum(pts):
    c = [0.0]
    for a, b in zip(pts, pts[1:]):
        c.append(c[-1] + math.dist(a, b))
    return c


def _at(pts, cum, d):
    d = d % cum[-1]
    for i in range(1, len(cum)):
        if d <= cum[i]:
            k = (d - cum[i - 1]) / max(1e-6, cum[i] - cum[i - 1])
            return lib.lerp(pts[i - 1][0], pts[i][0], k), lib.lerp(pts[i - 1][1], pts[i][1], k)
    return pts[-1]


def build(ctx):
    p = ctx.params
    studio.setup(ctx)
    m = studio.palette()
    studio.board(3.3, 4.6, m)
    # battery (cylindrical cell lying down) with chrome caps
    wrap = studio.pbr("wrap", "#1E4FD8", 0.2, 0.35, coat=0.8)
    studio.cylinder((0, -1.55, 0.3), 0.22, 1.0, wrap, rot=(0, math.radians(90), 0), name="cell")
    for sx in (-0.52, 0.52):
        studio.cylinder((sx, -1.55, 0.3), 0.2, 0.06, m["chrome"], rot=(0, math.radians(90), 0), name="cap")
    studio.label("+", (0.75, -1.95, 0.12), 0.28, m, mat=m["silk"])
    # transistor: TO-92 black half-cylinder with three legs
    tx, ty = 1.05, 0.05
    body = studio.cylinder((tx, ty, 0.42), 0.16, 0.34, m["ic"], rot=(0, 0, 0), name="to92")
    flat = lib.cube((tx - 0.1, ty, 0.42), (0.04, 0.32, 0.34), m["ic"], name="to92_flat")
    for dy in (-0.09, 0, 0.09):
        lib.cube((tx, ty + dy, 0.17), (0.025, 0.025, 0.2), m["chrome"], name="leg")
    # gate push button (cap moves down on press)
    bx, by = 0.15, 0.05
    lib.cube((bx, by, 0.15), (0.36, 0.36, 0.12), m["plastic"], bevel=0.02, name="btn_base")
    cap_mat = studio.pbr("btn_cap", "#D8382B", 0.0, 0.35, coat=0.6)
    cap = studio.cylinder((bx, by, 0.27), 0.12, 0.12, cap_mat, name="btn_cap", bevel=0.02)
    if p.get("label", "GATE"):
        studio.label(str(p.get("label", "GATE")), (bx, by - 0.42, 0.1), 0.18, m, tilt_deg=0, mat=m["silk"])
    loop_tr = studio.trace(LOOP, m, glow_hex="#7FD8FF")
    gate_tr = studio.trace([(bx + 0.2, by), (tx - 0.2, ty)], m, glow_hex="#FF5A3C")
    bl = studio.bulb((0, 1.5, 0.08), m)
    pulse = studio.pbr("pulse", "#0A1A2A", 0.0, 0.3, emit_hex="#8FE3FF", emit=14.0)
    pulses = [lib.sphere((0, 0, 0.13), 0.045, pulse, seg=16, name=f"e{i}") for i in range(14)]
    cam = studio.camera((0, -6.5, 6.8), (0, 0, 0.3), lens=38, fstop=5.6)
    press = p.get("press_at", 0.4)
    t_press = ctx.cue(press)["t"] if isinstance(press, str) and ctx.cue(press) else float(press) * ctx.dur
    cum = _cum(LOOP)
    ctx.state.update(cap=cap, loop=loop_tr, gate=gate_tr, bulb=bl, pulses=pulses, cam=cam, t_press=t_press,
                     cum=cum, d_t=cum[T_INDEX], body=body, flat=flat)


def update(ctx, t):
    st = ctx.state
    studio.orbit(st["cam"], t, ctx.dur, target=(0, 0, 0.3), radius=6.6, height=6.8, swing_deg=14)
    tp = st["t_press"]
    down = lib.prog(t, tp - 0.15, tp) - lib.prog(t, tp + 0.5, tp + 0.7)
    st["cap"].location.z = 0.27 - 0.06 * lib.clamp(down)
    on = lib.prog(t, tp, tp + 0.35)
    studio.set_flow(st["gate"], on)
    studio.set_flow(st["loop"], lib.prog(t, tp + 0.2, tp + 0.9), strength=5.0)
    studio.set_bulb(st["bulb"], lib.prog(t, tp + 0.6, tp + 1.0))
    speed, n, total = 0.9, len(st["pulses"]), st["cum"][-1]
    for i, e in enumerate(st["pulses"]):
        d = (i / n) * total + speed * t
        if t < tp + 0.2:
            # blocked: pulses bunch up on the battery side of the transistor
            d = min(d % total, st["d_t"] - 0.08 - (i % 4) * 0.12) if d % total < st["d_t"] else -1
        if d < 0:
            e.hide_render = True
            continue
        x, y = _at(LOOP, st["cum"], d)
        e.hide_render = False
        e.location = (x, y, 0.13)
