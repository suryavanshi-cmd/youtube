"""studio_gate — realistic circuit board: toggle switches feed a logic chip that lights a real bulb.

Walks through the gate's truth table, one row at a time, across the scene.
params:
  gate   NOT | AND | OR | XOR | adder (adder = XOR chip -> SUM bulb, AND chip -> CARRY bulb)
  rows   optional list of input rows, e.g. [[0,0],[1,1]] (default: full truth table)
  hold   optional seconds of the scene before the first row starts (default 12% of the scene)
Latin/digit text only (Marathi goes in the ost headline and captions).
"""
import lib
import studio

BLOOM = studio.BLOOM

GATES = {
    "NOT": lambda a, b: (1 - a,),
    "AND": lambda a, b: (a & b,),
    "OR": lambda a, b: (a | b,),
    "XOR": lambda a, b: (a ^ b,),
    "ADDER": lambda a, b: (a ^ b, a & b),
}


def _rows(gate, params):
    if params.get("rows"):
        return [tuple(int(v) for v in r) + (0,) * (2 - len(r)) for r in params["rows"]]
    if gate == "NOT":
        return [(0, 0), (1, 0)]
    return [(0, 0), (0, 1), (1, 0), (1, 1)]


def build(ctx):
    p = ctx.params
    gate = str(p.get("gate", "AND")).upper()
    if gate not in GATES:
        raise ValueError(f"studio_gate: unknown gate {gate!r}")
    studio.setup(ctx)
    m = studio.palette()
    studio.board(3.3, 4.6, m)
    single = gate == "NOT"
    in_x = [0.0] if single else [-0.9, 0.9]
    switches = [studio.toggle((x, -1.45, 0.08), m, name=f"sw{i}") for i, x in enumerate(in_x)]
    digits_in = [studio.label("0", (x, -2.08, 0.12), 0.34, m, mat=m["silk"]) for x in in_x]
    chips, bulbs, out_tr, in_tr, digits_out = [], [], [], [], []
    if gate == "ADDER":
        for cx, name, cap in ((-0.8, "XOR", "SUM"), (0.8, "AND", "CARRY")):
            chips.append(studio.ic((cx, 0.15, 0.08), (0.9, 0.55, 0.14), m, name, name="ic_" + name))
            bulbs.append(studio.bulb((cx, 1.45, 0.08), m, name="b_" + name))
            out_tr.append(studio.trace([(cx, 0.48), (cx, 1.25)], m))
            studio.label(cap, (cx, 0.95, 0.1), 0.15, m, tilt_deg=0, mat=m["silk"])
            digits_out.append(studio.label("0", (cx + 0.55, 1.45, 0.55), 0.3, m))
        for n, x in enumerate(in_x):  # each input feeds one pin of both chips, on its own lane
            lane = -0.5 if n == 0 else -0.8
            pins = (-1.05, 0.55) if n == 0 else (-0.55, 1.05)
            in_tr.append([studio.trace([(x, -1.2), (x, lane), (px, lane), (px, -0.15)], m) for px in pins])
    else:
        chips.append(studio.ic((0, 0.15, 0.08), (1.1, 0.62, 0.15), m, gate, name="ic"))
        bulbs.append(studio.bulb((0, 1.5, 0.08), m, name="bulb"))
        out_tr.append(studio.trace([(0, 0.5), (0, 1.3)], m))
        digits_out.append(studio.label("0", (0.7, 1.5, 0.55), 0.34, m))
        for x in in_x:
            px = 0.0 if single else (-0.3 if x < 0 else 0.3)
            in_tr.append([studio.trace([(x, -1.2), (x, -0.6), (px, -0.6), (px, -0.17)], m)])
    cam = studio.camera((0, -6.5, 6.8), (0, 0.15, 0.3), lens=38, fstop=5.6)
    rows = _rows(gate, p)
    hold = float(p.get("hold", 0.12 * ctx.dur))
    ctx.state.update(gate=gate, sw=switches, d_in=digits_in, d_out=digits_out, bulbs=bulbs, out_tr=out_tr,
                     in_tr=in_tr, cam=cam, rows=rows, hold=hold, step=(ctx.dur * 0.94 - hold) / len(rows))


def _row_at(st, t):
    if t < st["hold"]:
        return -1, 0.0
    i = min(len(st["rows"]) - 1, int((t - st["hold"]) / st["step"]))
    return i, t - st["hold"] - i * st["step"]


def update(ctx, t):
    st = ctx.state
    studio.orbit(st["cam"], t, ctx.dur, target=(0, 0.15, 0.3), radius=6.6, height=6.8, swing_deg=14)
    i, local = _row_at(st, t)
    cur = st["rows"][i] if i >= 0 else (0, 0)
    prev = st["rows"][i - 1] if i > 0 else (0, 0)
    flip = lib.in_out(lib.prog(local, 0.0, 0.3))
    for n, sw in enumerate(st["sw"]):
        a, b = prev[n], cur[n]
        studio.set_toggle(sw, lib.lerp(a, b, flip) if i >= 0 else 0)
        st["d_in"][n].data.body = str(b if i >= 0 and flip > 0.5 else a if i >= 0 else 0)
        for tr in st["in_tr"][n]:
            studio.set_flow(tr, lib.prog(local, 0.25, 0.75) if (i >= 0 and b) else 0.0)
    outs = GATES[st["gate"]](*cur) if i >= 0 else (0,) * len(st["bulbs"])
    ready = lib.prog(local, 0.75, 1.05) if i >= 0 else 0.0
    for n, bl in enumerate(st["bulbs"]):
        on = outs[n]
        if st["gate"] == "NOT" and i >= 0:
            # NOT output is driven from the moment the row starts (inverter, no input flow needed)
            ready = lib.prog(local, 0.25, 0.6)
        studio.set_flow(st["out_tr"][n], ready if on else 0.0)
        studio.set_bulb(bl, ready if on else 0.0)
        st["d_out"][n].data.body = str(on if ready > 0.5 else 0)
