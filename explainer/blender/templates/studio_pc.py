"""studio_pc — one realistic PC motherboard that serves many shots (reusable, one model, many `focus` values).

A green PCB with a CPU package (chrome heat spreader, no cooler), two RAM sticks, an M.2 SSD and a GPU card,
joined by copper buses. The camera frames the focused part; that part gets a soft emissive rim and a small lift.
params:
  focus  "all" | "cpu" | "ram" | "ssd" | "gpu" | "flow"   (default "all")
         all  = wide hero view, parts drop in one after another
         flow = wide view, a data pulse runs SSD -> RAM -> CPU -> GPU, each part lights as the pulse arrives
  label  optional Latin text that replaces the focused part's silkscreen (e.g. "RTX 5090" on gpu)
  seed   unused, kept for determinism parity with other templates
"""
import math

import bpy
from mathutils import Vector

import lib
import studio

BLOOM = studio.BLOOM

# part footprints on the board: (cx, cy, w, h)
PARTS = {
    "cpu": (-1.3, 1.5, 1.5, 1.5),
    "ram": (1.3, 1.75, 2.7, 1.1),
    "ssd": (1.1, -0.4, 2.2, 0.62),
    "gpu": (-0.2, -2.5, 4.4, 1.4),
}
ORDER = ["ssd", "ram", "cpu", "gpu"]          # data path for focus="flow"
RIM = {"cpu": "#FFB347", "ram": "#5BC8FF", "ssd": "#7CFFB2", "gpu": "#FF8AD8"}
# camera per focus: target, radius, height, lens, swing
CAMS = {
    "all": ((0.0, 0.1, 0.2), 7.2, 11.6, 40, 14),
    "flow": ((0.0, 0.1, 0.2), 7.2, 11.6, 40, 10),
    "cpu": ((-1.3, 1.4, 0.3), 3.8, 5.4, 40, 16),
    "ram": ((1.3, 1.8, 0.3), 5.4, 7.4, 40, 12),
    "ssd": ((1.1, -0.4, 0.2), 4.0, 5.6, 40, 16),
    "gpu": ((-0.2, -2.4, 0.4), 6.0, 8.2, 40, 12),
}
# data buses (SSD->RAM, RAM->CPU, CPU->GPU), in flow direction
BUSES = [
    [(1.1, -0.1), (1.1, 0.7), (1.3, 1.1)],
    [(0.2, 1.75), (-0.2, 1.75), (-0.55, 1.75)],
    [(-1.3, 0.75), (-1.3, -0.4), (-1.3, -1.8)],
]


def _cum(pts):
    c = [0.0]
    for a, b in zip(pts, pts[1:]):
        c.append(c[-1] + math.dist(a, b))
    return c


def _at(pts, cum, k):
    d = lib.clamp(k) * cum[-1]
    for i in range(1, len(cum)):
        if d <= cum[i]:
            u = (d - cum[i - 1]) / max(1e-6, cum[i] - cum[i - 1])
            return lib.lerp(pts[i - 1][0], pts[i][0], u), lib.lerp(pts[i - 1][1], pts[i][1], u)
    return pts[-1]


def _group(root, before):
    for o in bpy.data.objects:
        if o.name not in before and o.parent is None and o is not root and o.type in {"MESH", "FONT", "EMPTY"}:
            o.parent = root


def _part(name, builder):
    """Build one part; every object it creates is parented to an origin empty so it can drop/lift as a unit."""
    root = bpy.data.objects.new(name + "_root", None)
    lib.link(root)
    before = {o.name for o in bpy.data.objects}
    builder()
    _group(root, before)
    return root


def _cpu(m, p):
    cx, cy, _, _ = PARTS["cpu"]
    lib.cube((cx, cy, 0.1), (1.78, 1.78, 0.08), m["plastic"], bevel=0.02, name="socket")
    sub = studio.textured("cpu_sub", "#1D3B2A", 0.0, 0.42, bump=0.04, scale=120, coat=0.4)
    lib.cube((cx, cy, 0.2), (1.5, 1.5, 0.12), sub, bevel=0.02, name="cpu_pkg")
    ihs = studio.pbr("ihs", "#C9CDD3", 1.0, 0.3)
    lib.cube((cx, cy, 0.33), (1.1, 1.1, 0.14), ihs, bevel=0.035, name="ihs")
    for sx in (-1, 1):                                   # tiny SMD caps visible on the substrate edge
        for k in range(3):
            lib.cube((cx + sx * 0.66, cy - 0.45 + k * 0.45, 0.27), (0.07, 0.14, 0.06), m["gold"], name="smd")
    studio.label(str(p.get("label") if p.get("focus") == "cpu" and p.get("label") else "CPU"),
                 (cx, cy, 0.405), 0.34, m, tilt_deg=0, mat=m["plastic"])
    for k in range(5):                                   # VRM capacitors along the board edge
        cap = studio.cylinder((-2.35, 0.7 + k * 0.4, 0.2), 0.13, 0.22, m["plastic"], name="vrm")
        studio.cylinder((-2.35, 0.7 + k * 0.4, 0.315), 0.125, 0.02, m["chrome"], name="vrm_top")


def _ram(m, p):
    cx, cy, w, _ = PARTS["ram"]
    stick = studio.textured("ram_pcb", "#14543A", 0.0, 0.4, bump=0.04, scale=130, coat=0.3)
    for y in (1.4, 2.1):
        lib.cube((cx, y, 0.13), (w, 0.2, 0.12), m["plastic"], bevel=0.02, name="slot")
        lib.cube((cx, y - 0.02, 0.43), (w - 0.1, 0.05, 0.52), stick, bevel=0.008, name="stick")
        lib.cube((cx, y - 0.04, 0.2), (w - 0.14, 0.012, 0.1), m["gold"], name="fingers")
        for i in range(4):
            lib.cube((cx - 0.9 + i * 0.6, y - 0.05, 0.47), (0.42, 0.02, 0.2), m["ic"], bevel=0.004, name="dram")
    lib.cube((cx - 0.05, 2.1 - 0.03, 0.67), (w - 0.1, 0.06, 0.05), m["chrome"], name="stick_edge")
    studio.label(str(p.get("label") if p.get("focus") == "ram" and p.get("label") else "RAM"),
                 (cx, 2.95, 0.09), 0.32, m, tilt_deg=0, mat=m["silk"])


def _ssd(m, p):
    cx, cy, w, h = PARTS["ssd"]
    pcb = studio.textured("m2_pcb", "#1B2F4A", 0.0, 0.42, bump=0.03, scale=120, coat=0.35)
    lib.cube((cx, cy, 0.17), (w, h, 0.04), pcb, bevel=0.01, name="m2")
    lib.cube((cx - w / 2 - 0.02, cy, 0.12), (0.34, 0.5, 0.08), m["plastic"], name="m2_slot")
    for x, wx in ((cx - 0.5, 0.5), (cx + 0.2, 0.8), (cx + 0.78, 0.26)):
        lib.cube((x, cy, 0.215), (wx, 0.42, 0.05), m["ic"], bevel=0.008, name="nand")
    lib.cube((cx + 0.2, cy, 0.2425), (0.7, 0.34, 0.005), m["silk"], name="sticker")  # sticker patch for the label
    lib.cube((cx - w / 2 + 0.07, cy, 0.195), (0.14, 0.5, 0.01), m["gold"], name="m2_fingers")
    studio.cylinder((cx + w / 2 - 0.1, cy, 0.215), 0.07, 0.05, m["chrome"], name="m2_screw")
    studio.label(str(p.get("label") if p.get("focus") == "ssd" and p.get("label") else "SSD"),
                 (cx + 0.2, cy, 0.25), 0.2, m, tilt_deg=0, mat=m["plastic"])


def _gpu(m, p, ctx):
    cx, cy, w, h = PARTS["gpu"]
    lib.cube((cx, cy, 0.13), (3.9, 0.26, 0.1), m["plastic"], bevel=0.02, name="pcie")
    lib.cube((cx, cy, 0.46), (w, h, 0.34), studio.pbr("shroud", "#202227", 0.2, 0.38, coat=0.5), bevel=0.05, name="shroud")
    lib.cube((cx, cy + h / 2 - 0.05, 0.64), (w - 0.1, 0.07, 0.03), m["chrome"], name="trim")
    lib.cube((cx - w / 2 - 0.04, cy, 0.46), (0.06, h + 0.1, 0.5), m["chrome"], name="bracket")
    blade_mat = studio.pbr("blade", "#2E3138", 0.0, 0.35)
    fans = []
    for fx in (cx - 1.0, cx + 1.0):
        studio.cylinder((fx, cy - 0.02, 0.635), 0.56, 0.02, m["plastic"], name="fan_well")
        lib.torus((fx, cy - 0.02, 0.65), 0.56, 0.025, m["chrome"], name="fan_ring")
        pivot = bpy.data.objects.new("fan_pivot", None)
        lib.link(pivot)
        pivot.location = (fx, cy - 0.02, 0.665)
        for b in range(7):
            ang = b * 2 * math.pi / 7
            bl = lib.cube((0.25 * math.cos(ang), 0.25 * math.sin(ang), 0), (0.34, 0.12, 0.012), blade_mat, name="blade")
            bl.rotation_euler = (0, 0, ang + 0.5)
            bl.parent = pivot
        hub = studio.cylinder((0, 0, 0.01), 0.1, 0.04, m["chrome"], name="hub")
        hub.parent = pivot
        fans.append(pivot)
    ctx.state["fans"] = fans
    studio.label(str(p.get("label") if p.get("focus") == "gpu" and p.get("label") else "GPU"),
                 (cx, cy - 0.58, 0.645), 0.28 if len(str(p.get("label") or "")) < 5 else 0.2, m, tilt_deg=0, mat=m["silk"])


def build(ctx):
    p = dict(ctx.params)
    focus = str(p.get("focus", "all")).lower()
    if focus not in CAMS:
        focus = "all"
    p["focus"] = focus
    studio.setup(ctx)
    m = studio.palette()
    studio.board(5.4, 7.0, m, name="mobo")
    lib.cube((0, -3.47, 0.095), (5.0, 0.02, 0.012), m["gold"], name="edge_trim")
    roots = {
        "cpu": _part("cpu", lambda: _cpu(m, p)),
        "ram": _part("ram", lambda: _ram(m, p)),
        "ssd": _part("ssd", lambda: _ssd(m, p)),
        "gpu": _part("gpu", lambda: _gpu(m, p, ctx)),
    }
    traces = [studio.trace(pts, m, glow_hex="#FFB347", z=0.09, width=0.03) for pts in BUSES]
    pulse_mat = studio.pbr("pulse", "#3A2A1A", 0.0, 0.3, emit_hex="#FFD27A", emit=0.0)
    pulses = [lib.sphere((0, 0, 0.14), 0.1, pulse_mat, name="pulse") for _ in BUSES]
    # emissive rim plates under each part (thin, a little bigger than the footprint)
    rims = {}
    for name, (cx, cy, w, h) in PARTS.items():
        mat = studio.pbr("rim_" + name, "#1A1A1A", 0.0, 0.4, emit_hex=RIM[name], emit=0.0)
        plate = lib.cube((cx, cy, 0.092), (w + 0.22, h + 0.22, 0.012), mat, bevel=0.01, name="rim_" + name)
        plate.hide_render = True
        rims[name] = (plate, mat)
    tgt, r, hgt, lens, swing = CAMS[focus]
    cam = studio.camera((tgt[0], tgt[1] - r, hgt), tgt, lens=lens)
    ctx.state.update(cam=cam, focus=focus, roots=roots, traces=traces, pulses=pulses, pulse_mat=pulse_mat,
                     rims=rims, cums=[_cum(b) for b in BUSES], p=p)


def _rim(st, name, k):
    plate, mat = st["rims"][name]
    k = lib.clamp(k)
    plate.hide_render = k <= 0.01
    studio.set_emit(mat, 1.2 * k)


def update(ctx, t):
    st = ctx.state
    focus = st["focus"]
    tgt, r, hgt, lens, swing = CAMS[focus]
    studio.orbit(st["cam"], t, ctx.dur, target=tgt, radius=r, height=hgt, swing_deg=swing, push=0.1, lens=lens)

    # parts: on "all" they drop in one after another; otherwise they are already there
    for i, name in enumerate(["gpu", "ssd", "ram", "cpu"]):
        root = st["roots"][name]
        base = Vector((0, 0, 0))
        if focus == "all":
            k = lib.prog(t, 0.0 + i * 0.28, 0.5 + i * 0.28)
            base = Vector((0, 0, 3.0 * (1 - lib.out_back(k)) if k < 1 else 0.0))
        lift = 0.07 * lib.out_cubic(lib.prog(t, 0.3, 1.1)) if focus == name else 0.0
        root.location = base + Vector((0, 0, lift))

    # fans spin (pure function of t)
    for f in st.get("fans", []):
        f.rotation_euler = (0, 0, -t * 5.0)

    pulse_vis = [False] * 3
    if focus == "flow":
        C = 3.4
        ph = (t % C) / C
        seg = 0.26
        lit = {"ssd": lib.out_cubic(lib.prog(ph, 0.0, 0.08))}
        for i in range(3):
            a = 0.1 + i * 0.27
            k = lib.prog(ph, a, a + seg)
            studio.set_flow(st["traces"][i], k, 9.0)
            pulse_vis[i] = 0.0 < k < 1.0
            if pulse_vis[i]:
                x, y = _at(BUSES[i], st["cums"][i], k)
                st["pulses"][i].location = (x, y, 0.15)
            lit[ORDER[i + 1]] = lib.out_cubic(lib.prog(ph, a + seg, a + seg + 0.08))
        fade = 1.0 - lib.prog(ph, 0.93, 1.0)
        for i in range(3):
            if ph >= 0.93:
                studio.set_flow(st["traces"][i], 1.0, 9.0 * fade)
        for name in ORDER:
            _rim(st, name, lit[name] * (fade if ph >= 0.93 else 1.0))
    else:
        # idle: dim pulses keep drifting along the buses so the board never looks frozen
        for i in range(3):
            k = (t * 0.45 + i * 0.33) % 1.0
            studio.set_flow(st["traces"][i], k, 4.0)
            x, y = _at(BUSES[i], st["cums"][i], k)
            st["pulses"][i].location = (x, y, 0.15)
            pulse_vis[i] = focus == "all" or k > 0.02
        for name in PARTS:
            _rim(st, name, lib.out_cubic(lib.prog(t, 0.35, 1.2)) if focus == name else 0.0)
    for i, pu in enumerate(st["pulses"]):
        pu.hide_render = not pulse_vis[i]
    studio.set_emit(st["pulse_mat"], 7.0)
