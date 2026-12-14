"""paged_kv — PagedAttention in one picture. GPU memory is a grid of KV slots.
Phase 1 "reserve": each request grabs one contiguous run sized for its *maximum* length; only the tokens it
has really produced are filled, the rest is reserved-but-empty (red, hatched) -> a waste counter.
Phase 2 "paged": memory is cut into fixed blocks; each request takes blocks only as it needs them, anywhere
in memory, and a small block table maps request -> blocks. Only the last block of a request can be part-empty.
Waste numbers are computed from the params (an illustration, not a benchmark).

params: {
  "requests": [{"name": "A", "len": 5, "max": 12}, {"name": "B", "len": 9, "max": 12}, {"name": "C", "len": 3, "max": 12}],
  "cols": 8, "rows": 6, "block": 4,
  "mode": "both" | "reserve" | "paged",
  "switch_at": 0.5,                      # time spec for phase 2 when mode == both
  "labels": {"reserve": "Reserve max", "paged": "Paged blocks", "waste": "waste", "table": "block table"}
}
"""
from lib import DOWN, LEFT, MX, RIGHT, UP, mix  # noqa: F401
from manim import FadeIn, FadeOut, Line, Rectangle, Transform, VGroup

PALETTE = ["#2F6BFF", "#FF7A1A", "#1FAA59", "#9B5DE5", "#E5484D"]


class Template(MX):
    def build(self):
        p, T, B = self.p, self.T, self.box
        reqs = (p.get("requests") or [{"name": "A", "len": 5, "max": 12}, {"name": "B", "len": 9, "max": 12},
                                      {"name": "C", "len": 3, "max": 12}])[:5]
        cols, rows, blk = int(p.get("cols", 8)), int(p.get("rows", 6)), int(p.get("block", 4))
        lab = {"reserve": "Reserve max", "paged": "Paged blocks", "waste": "waste", "table": "block table",
               **(p.get("labels") or {})}
        mode = p.get("mode", "both")
        cell = min((B["w"] - 0.4) / cols, (B["h"] - 3.2) / rows)
        gx0 = B["cx"] - cell * cols / 2
        gy0 = B["y1"] - 1.0
        title = self.txt(lab["reserve"] if mode != "paged" else lab["paged"], 36, T["ink"])
        title.move_to([B["cx"], B["y1"] - 0.35, 0])
        grid = VGroup()
        cells = []
        for r in range(rows):
            for c in range(cols):
                sq = Rectangle(width=cell * 0.9, height=cell * 0.9, stroke_color=mix(T["ink"], "#FFFFFF", 0.6),
                               stroke_width=2, fill_color="#F3F4F8", fill_opacity=1)
                sq.move_to([gx0 + cell * (c + 0.5), gy0 - cell * (r + 0.5), 0])
                grid.add(sq)
                cells.append(sq)
        if blk > 1 and mode != "reserve":
            pass
        frame = self.card(cell * cols + 0.3, cell * rows + 0.3, fill="#FFFFFF")
        frame.move_to(grid)
        gpu = self.txt("GPU memory", 24, T["muted"], weight="SEMIBOLD")
        gpu.next_to(frame, DOWN, buff=0.15)
        self.anim(0.0, FadeIn(VGroup(frame, grid, title, gpu), shift=UP * 0.15), rt=0.5)
        info_y = gpu.get_bottom()[1] - 0.55
        total = cols * rows

        def fill_anims(assign):
            """assign: list of (cell index, colour, kind) kind in used|waste|free"""
            an = []
            for idx, col, kind in assign:
                sq = cells[idx]
                if kind == "used":
                    an.append(sq.animate.set_fill(col, 1).set_stroke(T["ink"], 3))
                elif kind == "waste":
                    an.append(sq.animate.set_fill(mix(T.get("bad", "#E5484D"), "#FFFFFF", 0.6), 1)
                              .set_stroke(T.get("bad", "#E5484D"), 3))
                else:
                    an.append(sq.animate.set_fill("#F3F4F8", 1).set_stroke(mix(T["ink"], "#FFFFFF", 0.6), 2))
            return an

        legend = VGroup()
        for i, rq in enumerate(reqs):
            ch = self.chip(f"{rq['name']}: {rq['len']} tokens", mix(PALETTE[i % 5], "#FFFFFF", 0.75), h=0.55, size=24)
            legend.add(ch)
        legend.arrange(RIGHT, buff=0.15).move_to([B["cx"], info_y, 0])
        if legend.width > B["w"]:
            legend.scale_to_fit_width(B["w"])
        self.anim(self.now(), FadeIn(legend), rt=0.3)
        waste_t = self.txt(" ", 34, T.get("bad", "#E5484D"), mono=True).move_to([B["cx"], info_y - 0.75, 0])
        self.add(waste_t)

        wpos = {"x": B["cx"], "y": info_y - 0.75}  # paged phase moves it beside the block table

        def waste_label(w, used):
            pct = round(100 * w / max(1, w + used))
            t = self.txt(f"{lab['waste']}: {w} slots ({pct}%)", 34,
                         T.get("bad", "#E5484D") if pct > 20 else T["good"], mono=True)
            return t.move_to([wpos["x"], wpos["y"], 0])

        # ---------------- phase 1: contiguous reservation
        if mode in ("both", "reserve"):
            pos, w, u, steps = 0, 0, 0, []
            for i, rq in enumerate(reqs):
                mx = min(int(rq.get("max", rq["len"])), total - pos)
                a = []
                for k in range(mx):
                    a.append((pos + k, PALETTE[i % 5], "used" if k < rq["len"] else "waste"))
                pos += mx
                u += min(rq["len"], mx)
                w += max(0, mx - rq["len"])
                steps.append((a, w, u))
            t0 = self.now() + 0.2
            t1 = self.at(p.get("switch_at", 0.5)) - 1.2 if mode == "both" else self.dur * 0.8
            for j, (a, w, u) in enumerate(steps):
                tt = t0 + (max(t0, t1) - t0) * j / max(1, len(steps))
                self.anim(max(tt, self.now()), *fill_anims(a), Transform(waste_t, waste_label(w, u)), rt=0.5)

        # ---------------- phase 2: paged blocks
        if mode in ("both", "paged"):
            ts = self.at(p.get("switch_at", 0.5)) if mode == "both" else self.now() + 0.2
            newt = self.txt(lab["paged"], 36, T["ink"]).move_to(title)
            clear = fill_anims([(k, None, "free") for k in range(total)])
            self.anim(max(ts, self.now()), Transform(title, newt), *clear, rt=0.5)
            # block outlines
            nb = total // blk
            outlines = VGroup()
            for b in range(nb):
                first, last = cells[b * blk], cells[b * blk + blk - 1]
                box = Rectangle(width=abs(last.get_x() - first.get_x()) + cell * 0.98, height=cell * 0.98,
                                stroke_color=T["ink"], stroke_width=4, fill_opacity=0)
                box.move_to([(first.get_x() + last.get_x()) / 2, first.get_y(), 0])
                outlines.add(box)
            self.anim(self.now(), FadeIn(outlines), rt=0.4)
            # deterministic scatter: walk blocks with a fixed stride so requests interleave
            stride = 5 if nb % 5 else 7
            order = [(k * stride) % nb for k in range(nb)]
            table, bi, w, u = [], 0, 0, 0
            rows_t = VGroup()
            t2 = self.dur * 0.88
            for i, rq in enumerate(reqs):
                need = -(-int(rq["len"]) // blk)
                mine = []
                a = []
                for k in range(need):
                    if bi >= nb:
                        break
                    b = order[bi]
                    bi += 1
                    mine.append(b)
                    for s in range(blk):
                        tok = k * blk + s
                        a.append((b * blk + s, PALETTE[i % 5], "used" if tok < rq["len"] else "waste"))
                u += int(rq["len"])
                w += need * blk - int(rq["len"])
                row = self.txt(f"{rq['name']} → " + ", ".join(str(m) for m in mine), 28, PALETTE[i % 5], mono=True)
                rows_t.add(row)
                table.append((a, w, u, row))
            hdr = self.txt(lab["table"], 24, T["muted"], weight="SEMIBOLD")
            tbl = VGroup(hdr, *rows_t).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            # table takes the legend's place on the left, waste counter sits to its right: keeps clear of captions
            tbl.move_to([B["x0"] + 0.2 + tbl.width / 2, info_y + 0.3 - tbl.height / 2, 0])
            wpos.update(x=(B["x0"] + 0.2 + tbl.width + B["x1"]) / 2, y=info_y - 0.1)
            self.anim(self.now(), FadeOut(legend), FadeIn(hdr), rt=0.3)
            for j, (a, w, u, row) in enumerate(table):
                tt = ts + 1.0 + (t2 - ts - 1.0) * j / max(1, len(table))
                self.anim(max(tt, self.now()), *fill_anims(a), FadeIn(row, shift=RIGHT * 0.2),
                          Transform(waste_t, waste_label(w, u)), rt=0.5)
