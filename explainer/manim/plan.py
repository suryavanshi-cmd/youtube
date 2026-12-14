"""Pure scheduling math for the batching template (no manim import, unit-tested)."""


def static_plan(lens, slots):
    """-> list of (lane, start, length, req) and makespan. Batches of `slots`, each waits for its longest."""
    out, t = [], 0
    for b in range(0, len(lens), slots):
        batch = lens[b:b + slots]
        for j, ln in enumerate(batch):
            out.append((j, t, ln, b + j))
        t += max(batch)
    return out, t


def continuous_plan(lens, slots):
    """A finished lane takes the next waiting request at the next step (iteration-level scheduling)."""
    free = [0] * slots
    out = []
    for r, ln in enumerate(lens):
        lane = min(range(slots), key=lambda k: (free[k], k))
        out.append((lane, free[lane], ln, r))
        free[lane] += ln
    return out, max(free)
