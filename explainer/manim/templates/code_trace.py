"""code_trace — real code on screen, executed step by step: the current line lights up, a variables panel
updates, and printed output appears. Teaches *what the code does* instead of only showing it.

params: {
  "title": "generate.py", "language": "python",
  "code": ["cache = []", "for step in range(4):", "    k, v = model(token)", "    cache.append((k, v))"],
  "steps": [ {"line": 1, "at": 0.10},
             {"line": 3, "at": {"word": "cache"}, "vars": {"step": "0", "cache": "1 KV"}, "out": "token 1"} ],
  "vars_title": "variables", "out_title": "output"
}
`line` is 1-based. `at` is a time spec (fraction of the scene, "2.1s", {"word": ...} or {"cue": id}).
Code stays Latin (Pygments colours it); `vars` values and `out` may be Marathi.
"""
from lib import DOWN, LEFT, MX, PX, RIGHT, UP, mix  # noqa: F401
from manim import Code, FadeIn, FadeOut, RoundedRectangle, Transform, VGroup


class Template(MX):
    def build(self):
        p, T, B = self.p, self.T, self.box
        lines = [str(x) for x in (p.get("code") or ["print('hello')"])][:14]
        steps = p.get("steps") or []
        has_vars = any(s.get("vars") for s in steps)
        has_out = any(s.get("out") for s in steps)

        # ---- code card
        code = Code(code_string="\n".join(lines), language=p.get("language", "python"),
                    formatter_style="friendly", background="rectangle", add_line_numbers=True,
                    paragraph_config={"font": "IBM Plex Mono", "line_spacing": 0.9},
                    background_config={"fill_color": "#FFFFFF", "stroke_width": 0, "fill_opacity": 0})
        rows = code.code_lines
        maxw = B["w"] - 0.6
        code.scale(min(1.35, maxw / code.width))
        title = self.txt(p.get("title", "main.py"), 26, T["muted"], weight="SEMIBOLD", mono=True)
        dots = VGroup(*[self._dot(c) for c in ("#FF5F57", "#FEBC2E", "#28C840")]).arrange(RIGHT, buff=0.12)
        ch = code.height + 1.0
        panel = self.card(B["w"], ch, fill="#FBFBFD")
        top = B["y1"] - 0.1
        panel.move_to([B["cx"], top - ch / 2, 0])
        dots.move_to(panel.get_corner(UP + LEFT) + RIGHT * 0.45 + DOWN * 0.32)
        title.move_to([B["cx"], panel.get_top()[1] - 0.32, 0])
        code.next_to(panel.get_top(), DOWN, buff=0.7).set_x(B["cx"])
        hl = RoundedRectangle(width=B["w"] - 0.25, height=rows[0].height + 0.2, corner_radius=0.08,
                              stroke_width=0, fill_color=mix(T["primary"], "#FFFFFF", 0.78), fill_opacity=0)
        hl.move_to([B["cx"], rows[0].get_y(), 0])
        bar = RoundedRectangle(width=0.08, height=rows[0].height + 0.2, corner_radius=0.03, stroke_width=0,
                               fill_color=T["primary"], fill_opacity=0).move_to([B["x0"] + 0.18, rows[0].get_y(), 0])
        self.anim(0.0, FadeIn(VGroup(panel, dots, title), shift=UP * 0.2), rt=0.4)
        self.add(hl, bar)  # above the card, below the code rows
        self.anim(self.now(), *[FadeIn(r, shift=RIGHT * 0.15) for r in rows], rt=min(1.2, 0.12 * len(rows) + 0.3))

        # ---- variables + output panels below the code
        y = panel.get_bottom()[1] - 0.35
        var_rows = {}
        if has_vars:
            names = []
            for s in steps:
                for k in (s.get("vars") or {}):
                    if k not in names:
                        names.append(k)
            vh = 0.62 * len(names) + 0.75
            vcard = self.card(B["w"], vh, fill=mix(T["accent"], "#FFFFFF", 0.9))
            vcard.move_to([B["cx"], y - vh / 2, 0])
            vt = self.txt(p.get("vars_title", "variables"), 24, T["muted"], weight="SEMIBOLD")
            vt.move_to(vcard.get_corner(UP + LEFT) + RIGHT * (vt.width / 2 + 0.3) + DOWN * 0.3)
            self.anim(self.now(), FadeIn(VGroup(vcard, vt)), rt=0.3)
            for j, k in enumerate(names):
                ky = vcard.get_top()[1] - 0.85 - j * 0.62
                kl = self.txt(k, 30, T["ink"], mono=True)
                kl.move_to([B["x0"] + 0.35 + kl.width / 2, ky, 0])
                val = self.txt("—", 30, T["muted"], mono=True).move_to([B["cx"] + 0.6, ky, 0])
                self.add(kl, val)
                var_rows[k] = (val, ky)
            y = vcard.get_bottom()[1] - 0.35
        out_lines, out_card = [], None
        if has_out:
            oh = max(1.7, min(3.2, y - B["y0"]))
            out_card = self.card(B["w"], oh, fill="#1D1D24", stroke=T["ink"])
            out_card.move_to([B["cx"], y - oh / 2, 0])
            ot = self.txt("▶ " + p.get("out_title", "output"), 22, "#9AA0B4", weight="SEMIBOLD")
            ot.move_to(out_card.get_corner(UP + LEFT) + RIGHT * (ot.width / 2 + 0.3) + DOWN * 0.3)
            self.anim(self.now(), FadeIn(VGroup(out_card, ot)), rt=0.3)

        # ---- execute
        for s in steps:
            t = max(self.now(), self.at(s.get("at"), self.now()))
            ln = max(1, min(len(rows), int(s.get("line", 1)))) - 1
            ry = rows[ln].get_y()
            anims = [hl.animate.set_fill(opacity=1).move_to([B["cx"], ry, 0]),
                     bar.animate.set_fill(opacity=1).move_to([B["x0"] + 0.18, ry, 0])]
            for k, v in (s.get("vars") or {}).items():
                old, ky = var_rows[k]
                new = self.txt(str(v), 30, T["accent"] if not self.dark else T["accent"], mono=True)
                new.move_to([B["cx"] + 0.6 + new.width / 2 - old.width / 2, ky, 0]).set_x(B["cx"] + 0.6 + new.width / 2 - 0.4)
                anims.append(Transform(old, new))
            if s.get("out") and out_card is not None:
                o = self.txt(str(s["out"]), 30, "#7CF0A9", mono=True)
                oy = out_card.get_top()[1] - 0.9 - len(out_lines) * 0.55
                if oy < out_card.get_bottom()[1] + 0.3:  # scroll
                    anims.append(FadeOut(out_lines.pop(0)))
                    for ol in out_lines:
                        anims.append(ol.animate.shift(UP * 0.55))
                    oy += 0.55
                o.move_to([B["x0"] + 0.4 + o.width / 2, oy, 0])
                out_lines.append(o)
                anims.append(FadeIn(o, shift=UP * 0.1))
            self.anim(t, *anims, rt=0.35)

    def _dot(self, c):
        from manim import Circle
        return Circle(radius=10 / PX, fill_color=c, fill_opacity=1, stroke_width=0)
