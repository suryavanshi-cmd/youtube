"""batching — static vs continuous (iteration-level) batching as two GPU timelines.
Each lane is one batch slot on the GPU, each column one decode step (one token for every request in the
batch). Static: a batch starts together and every lane waits for the longest request (grey = idle GPU
slot). Continuous: when a request finishes, the next waiting request joins at the very next step.
A cursor sweeps both timelines in sync; counters show when all requests are done.

params: {
  "requests": [3, 8, 4, 6, 2, 5, 7, 3],   # output length (steps) of each request, served in order
  "slots": 4,
  "top": "Static batching", "bottom": "Continuous batching",
  "start": 0.1, "end": 0.85,
  "done_label": "all done at step"
}
"""
from lib import DOWN, LEFT, MX, RIGHT, UP, mix  # noqa: F401
from manim import FadeIn, Line, Rectangle, VGroup
from plan import continuous_plan, static_plan

PALETTE = ["#2F6BFF", "#FF7A1A", "#1FAA59", "#9B5DE5", "#E5484D", "#00A3A3", "#D9A400", "#E0569B"]


class Template(MX):
    def build(self):
        p, T, B = self.p, self.T, self.box
        lens = [max(1, int(x)) for x in (p.get("requests") or [3, 8, 4, 6, 2, 5, 7, 3])][:12]
        slots = max(1, min(6, int(p.get("slots", 4))))
        plans = [("static", p.get("top", "Static batching"), *static_plan(lens, slots)),
                 ("cont", p.get("bottom", "Continuous batching"), *continuous_plan(lens, slots))]
        span = max(pl[3] for pl in plans)
        gap = 0.35
        ph = (B["h"] - gap) / 2
        lane_h = min(0.62, (ph - 1.5) / slots)
        step_w = (B["w"] - 0.9) / span
        x0 = B["x0"] + 0.6
        panels = []
        for k, (kind, label, plan, mk) in enumerate(plans):
            cy = B["y1"] - ph / 2 - k * (ph + gap)
            card = self.card(B["w"], ph, fill="#FBFBFD")
            card.move_to([B["cx"], cy, 0])
            ttl = self.txt(label, 34, T["ink"])
            ttl.move_to([B["x0"] + 0.35 + ttl.width / 2, cy + ph / 2 - 0.45, 0])
            ytop = cy + ph / 2 - 1.05
            lanes = VGroup()
            for j in range(slots):
                y = ytop - j * lane_h - lane_h / 2
                lane = Rectangle(width=step_w * span, height=lane_h * 0.86, stroke_width=0, fill_color="#ECEDF2",
                                 fill_opacity=1).move_to([x0 + step_w * span / 2, y, 0])
                tag = self.txt(f"GPU{j + 1}" if False else str(j + 1), 22, T["muted"], mono=True)
                tag.move_to([B["x0"] + 0.3, y, 0])
                lanes.add(lane, tag)
            self.anim(self.now(), FadeIn(VGroup(card, ttl, lanes), shift=UP * 0.15), rt=0.35)
            bars = []
            for lane, st, ln, r in plan:
                y = ytop - lane * lane_h - lane_h / 2
                col = PALETTE[r % len(PALETTE)]
                bar = Rectangle(width=step_w * ln - 0.04, height=lane_h * 0.78, stroke_color=T["ink"], stroke_width=2,
                                fill_color=col, fill_opacity=1)
                bar.move_to([x0 + step_w * (st + ln / 2), y, 0])
                bars.append((st, ln, bar))
            # idle slots of static batching (lane waits for the batch's longest request)
            idle = []
            if kind == "static":
                for b in range(0, len(lens), slots):
                    batch = lens[b:b + slots]
                    bst = sum(max(lens[i:i + slots]) for i in range(0, b, slots))
                    for j, ln in enumerate(batch):
                        if ln < max(batch):
                            y = ytop - j * lane_h - lane_h / 2
                            w = max(batch) - ln
                            r_ = Rectangle(width=step_w * w - 0.04, height=lane_h * 0.78,
                                           stroke_color=T.get("bad", "#E5484D"), stroke_width=2,
                                           fill_color=mix(T.get("bad", "#E5484D"), "#FFFFFF", 0.75), fill_opacity=1)
                            r_.move_to([x0 + step_w * (bst + ln + w / 2), y, 0])
                            idle.append((bst + ln, r_))
            best = min(pl[3] for pl in plans)
            done = self.txt(f"{p.get('done_label', 'all done at step')} {mk}", 30,
                            T["good"] if mk == best else T.get("bad", "#E5484D"), mono=True)
            done.move_to([B["cx"], cy - ph / 2 + 0.42, 0]).set_opacity(0)
            self.add(done)
            panels.append({"bars": bars, "idle": idle, "mk": mk, "done": done, "cy": cy, "ytop": ytop, "kind": kind})

        t0, t1 = self.at(p.get("start", 0.1)) + 0.0, self.at(p.get("end", 0.85))
        t0 = max(t0, self.now())
        cursors = VGroup()
        for pn in panels:
            c = Line([x0, pn["ytop"] + 0.1, 0], [x0, pn["ytop"] - slots * lane_h - 0.1, 0], color=T["ink"],
                     stroke_width=5)
            cursors.add(c)
        self.add(cursors)
        shown = [set() for _ in panels]
        for s in range(span + 1):
            t = t0 + (t1 - t0) * s / span
            anims = [cursors.animate.set_x(x0 + step_w * s)]
            for k, pn in enumerate(panels):
                for i, (st, ln, bar) in enumerate(pn["bars"]):
                    if st == s and ("b", i) not in shown[k]:
                        shown[k].add(("b", i))
                        anims.append(FadeIn(bar, shift=RIGHT * 0.1))
                for i, (st, r_) in enumerate(pn["idle"]):
                    if st == s and ("i", i) not in shown[k]:
                        shown[k].add(("i", i))
                        anims.append(FadeIn(r_))
                if s == pn["mk"]:
                    anims.append(pn["done"].animate.set_opacity(1))
            self.anim(max(t, self.now()), *anims, rt=max(0.15, min(0.5, (t1 - t0) / span * 0.8)))
