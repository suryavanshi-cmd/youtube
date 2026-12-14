"""studio_chip — hero macro of a real-looking GPU package: substrate, metal die, gold capacitors.

Slow push-in from a wide view to the die; an optional number counts up above it.
params:
  count_to  optional integer to count up to (Latin digits with commas), e.g. 92200000000
  label     silkscreen text on the substrate (Latin, default "GPU")
  suffix    optional Latin suffix after the number (e.g. " +")
"""
import math

import lib
import studio

BLOOM = studio.BLOOM


def _die_mat():
    """Metal die with a fine circuit grid that catches the light (brick texture drives roughness/colour)."""
    m = studio.pbr("die", "#9AA3AF", 1.0, 0.22)
    nt = m.node_tree
    p = studio._principled(m)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 38.0
    brick.inputs["Mortar Size"].default_value = 0.012
    brick.inputs["Color1"].default_value = lib.hex_rgb("#8C95A3")
    brick.inputs["Color2"].default_value = lib.hex_rgb("#B6A7D6")
    brick.inputs["Mortar"].default_value = lib.hex_rgb("#2A2F38")
    nt.links.new(brick.outputs["Color"], p.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.12
    rr.inputs["To Max"].default_value = 0.45
    nt.links.new(brick.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], p.inputs["Roughness"])
    return m


def build(ctx):
    p = ctx.params
    studio.setup(ctx)
    m = studio.palette()
    sub = studio.textured("substrate", "#1D2B24", 0.0, 0.4, bump=0.05, scale=90, coat=0.5)
    pkg = lib.cube((0, 0, 0.08), (3.0, 3.0, 0.16), sub, bevel=0.03, name="substrate")
    die = lib.cube((0, 0, 0.21), (1.5, 1.5, 0.1), _die_mat(), bevel=0.01, name="die")
    r = lib.rng(int(p.get("seed", 11)))
    caps = []
    for i in range(28):  # gold-ended SMD capacitors around the die, seeded layout
        side = i % 4
        u = -1.15 + 2.3 * ((i // 4) + 0.5) / 7
        x, y = [(u, -1.25), (1.25, u), (-u, 1.25), (-1.25, -u)][side]
        rot = 0 if side in (0, 2) else math.radians(90)
        c = lib.cube((x, y, 0.2), (0.14, 0.07, 0.07), m["ic"] if r.random() < 0.5 else studio.pbr("cer", "#B79A6A", 0.0, 0.5), name="cap")
        c.rotation_euler = (0, 0, rot)
        for s in (-1, 1):
            g = lib.cube((x + s * 0.075 * math.cos(rot), y + s * 0.075 * math.sin(rot), 0.2), (0.025, 0.075, 0.075), m["gold"], name="term")
            g.rotation_euler = (0, 0, rot)
        caps.append(c)
    if p.get("label", "GPU"):
        studio.label(str(p.get("label", "GPU")), (0, -1.42, 0.17), 0.2, m, tilt_deg=0, mat=m["silk"])
    num = None
    if p.get("count_to"):
        num = lib.text3d("0", (0, 0.2, 1.35), 0.42, 0.05, studio.pbr("num", "#16171A", 0.0, 0.35, coat=0.6))
        num.rotation_euler = (math.radians(70), 0, 0)
    cam = studio.camera((0, -6.0, 5.6), (0, 0, 0.3), lens=40, fstop=4.0)
    ctx.state.update(cam=cam, num=num, to=int(p.get("count_to") or 0), suffix=str(p.get("suffix", "")), pkg=pkg)


def update(ctx, t):
    st = ctx.state
    u = lib.out_cubic(lib.prog(t, 0, ctx.dur))
    studio.orbit(st["cam"], t, ctx.dur, target=(0, 0, 0.45), radius=lib.lerp(6.6, 4.2, u) / (1 - 0.12 * u),
                 height=lib.lerp(6.0, 3.8, u) / (1 - 0.12 * u), swing_deg=24, push=0.12)
    if st["num"] is not None:
        k = lib.out_cubic(lib.prog(t, 0.3, ctx.dur * 0.65))
        st["num"].data.body = f"{int(round(st['to'] * k)):,}{st['suffix']}"
