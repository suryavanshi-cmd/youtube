"""kv_cache — why a KV cache makes generation fast. Two stacked panels generate the same tokens:
top recomputes Key/Value for every earlier token at each step (orange flashes, work grows 1+2+3...),
bottom keeps old K/V in a cache (grey = reused) and computes only the new token (green). Work counters
show the triangle sum vs a straight line.

params: {
  "tokens": ["मी", "शाळेत", "गेलो", "आणि", "तिथे"],
  "top": "Without cache", "bottom": "With KV cache",
  "start": 0.12, "end": 0.86,          # fraction of the scene over which the steps run
  "steps_at": [ {"word": "..."}, ... ] # optional: one time spec per token instead of even spacing
}
"""
from lib import DOWN, LEFT, MX, RIGHT, UP, mix  # noqa: F401
from manim import FadeIn, Indicate, Rectangle, Transform, VGroup


class Template(MX):
    def build(self):
        p, T, B = self.p, self.T, self.box
        toks = [str(t) for t in (p.get("tokens") or ["A", "B", "C", "D", "E"])][:7]
        n = len(toks)
        hot, cold, new = T["accent"], "#C9CCD6", T["good"]
        gap = 0.35
        ph = (B["h"] - gap) / 2
        cw = min(1.25, (B["w"] - 0.5) / n)
        panels = []
        for k, (label, kind) in enumerate(((p.get("top", "Without cache"), "nocache"),
                                            (p.get("bottom", "With KV cache"), "cache"))):
            cy = B["y1"] - ph / 2 - k * (ph + gap)
            card = self.card(B["w"], ph, fill=mix(hot if kind == "nocache" else new, "#FFFFFF", 0.92))
            card.move_to([B["cx"], cy, 0])
            title = self.txt(label, 34, T["ink"])
            title.move_to([B["x0"] + 0.35 + title.width / 2, cy + ph / 2 - 0.45, 0])
            work = self.txt("work: 0", 30, hot if kind == "nocache" else new, mono=True)
            work.move_to([B["x1"] - 0.35 - work.width / 2, cy + ph / 2 - 0.45, 0])
            self.anim(self.now(), FadeIn(VGroup(card, title, work), shift=UP * 0.15), rt=0.35)
            cols = []
            x_start = B["cx"] - cw * (n - 1) / 2
            for i, tok in enumerate(toks):
                x = x_start + i * cw
                chip = self.chip(tok, mix(T["primary"], "#FFFFFF", 0.82), w=cw - 0.12, h=0.62, size=28)
                chip.move_to([x, cy + 0.35, 0])
                kbox = Rectangle(width=(cw - 0.25) / 2, height=0.5, stroke_color=T["ink"], stroke_width=3,
                                 fill_color=cold, fill_opacity=1)
                vbox = kbox.copy()
                kl = self.txt("K", 24, T["ink"], mono=True)
                vl = self.txt("V", 24, T["ink"], mono=True)
                kv = VGroup(VGroup(kbox, kl), VGroup(vbox, vl)).arrange(RIGHT, buff=0.06)
                kv.move_to([x, cy - 0.55, 0])
                kl.move_to(kbox)
                vl.move_to(vbox)
                cols.append((chip, kbox, vbox, kv))
            sumt = self.txt(" ", 28, T["muted"], mono=True).move_to([B["cx"], cy - ph / 2 + 0.5, 0])
            self.add(sumt)
            panels.append({"kind": kind, "cols": cols, "work": work, "total": 0, "sum": sumt, "terms": [], "cy": cy,
                           "ph": ph})

        t0, t1 = self.at(p.get("start", 0.12)), self.at(p.get("end", 0.86))
        specs = p.get("steps_at") or []
        for s in range(n):
            t = self.at(specs[s], t0) if s < len(specs) else t0 + (t1 - t0) * s / max(1, n - 1)
            anims = []
            for pn in panels:
                chip, kb, vb, kv = pn["cols"][s]
                anims.append(FadeIn(VGroup(chip, kv), shift=DOWN * 0.15))
                if pn["kind"] == "nocache":
                    pn["total"] += s + 1
                    for j in range(s + 1):  # recompute everything so far
                        _, kbj, vbj, _ = pn["cols"][j]
                        anims += [kbj.animate.set_fill(hot), vbj.animate.set_fill(hot)]
                else:
                    pn["total"] += 1
                    for j in range(s):
                        _, kbj, vbj, _ = pn["cols"][j]
                        anims += [kbj.animate.set_fill(cold), vbj.animate.set_fill(cold)]
                    anims += [kb.animate.set_fill(new), vb.animate.set_fill(new)]
                pn["terms"].append(str(s + 1 if pn["kind"] == "nocache" else 1))
                ns = self.txt(" + ".join(pn["terms"]), 28, T["muted"], mono=True)
                ns.move_to([B["cx"], pn["cy"] - pn["ph"] / 2 + 0.5, 0])
                anims.append(Transform(pn["sum"], ns))
                w = pn["work"]
                nw = self.txt(f"work: {pn['total']}", 30, hot if pn["kind"] == "nocache" else new, mono=True)
                nw.move_to(w.get_right() - [nw.width / 2, 0, 0])
                anims.append(Transform(w, nw))
            self.anim(max(t, self.now()), *anims, rt=0.4)
            # the recompute panel cools down again so the next flash reads clearly
            cool = []
            for j in range(s + 1):
                _, kbj, vbj, _ = panels[0]["cols"][j]
                cool += [kbj.animate.set_fill(mix(hot, "#FFFFFF", 0.55)), vbj.animate.set_fill(mix(hot, "#FFFFFF", 0.55))]
            self.anim(self.now(), *cool, rt=0.2)
        self.anim(self.now() + 0.2, Indicate(panels[1]["work"], color=new, scale_factor=1.25), rt=0.6)
