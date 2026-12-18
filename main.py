import os

T = bytes.maketrans(b".SE#\n", b"\x00\x01\x02\x03\x03")
BT = bytes.maketrans(b".SE#\n", b"11100")


def expand(g, f, own, other, s):
    nf = []
    ap = nf.append
    for p in f:
        q = p - 1
        v = g[q]
        if not v:
            g[q] = own
            ap(q)
        elif v == other:
            return None
        q = p + 1
        v = g[q]
        if not v:
            g[q] = own
            ap(q)
        elif v == other:
            return None
        q = p - s
        v = g[q]
        if not v:
            g[q] = own
            ap(q)
        elif v == other:
            return None
        q = p + s
        v = g[q]
        if not v:
            g[q] = own
            ap(q)
        elif v == other:
            return None
    return nf


def walk(g, p, own, other, s):
    # Frontier of one cell: follow a forced corridor. Returns
    # (kind, cell, steps): kind 0 touch, 1 dead end, 2 branch/cap at cell.
    for steps in range(1024):
        cand = -1
        q = p - 1
        v = g[q]
        if not v:
            cand = q
        elif v == other:
            return 0, p, steps
        q = p + 1
        v = g[q]
        if not v:
            if cand >= 0:
                return 2, p, steps
            cand = q
        elif v == other:
            return 0, p, steps
        q = p - s
        v = g[q]
        if not v:
            if cand >= 0:
                return 2, p, steps
            cand = q
        elif v == other:
            return 0, p, steps
        q = p + s
        v = g[q]
        if not v:
            if cand >= 0:
                return 2, p, steps
            cand = q
        elif v == other:
            return 0, p, steps
        if cand < 0:
            return 1, p, steps
        g[cand] = own
        p = cand
    return 2, p, 1024


def bfs(chunk, s):
    pad = b"#" * s
    g = bytearray(pad + chunk + pad).translate(T)
    F = [[g.find(1)], [g.find(2)]]
    D = [0, 0]
    while True:
        i = 0 if (len(F[0]) < len(F[1]) or
                  (len(F[0]) == len(F[1]) and D[0] <= D[1])) else 1
        f = F[i]
        if len(f) == 1:
            kind, p, steps = walk(g, f[0], i + 1, 2 - i, s)
            D[i] += steps
            if kind == 0:
                return D[0] + D[1] + 1
            if kind == 1:
                return -1
            f = [p]
        f = expand(g, f, i + 1, 2 - i, s)
        if f is None:
            return D[0] + D[1] + 1
        if not f:
            return -1
        F[i] = f
        D[i] += 1


def bitset(chunk, s, si, ei, budget):
    pad = b"#" * s
    full = pad + chunk + pad
    n = len(full)
    openm = int(full.translate(BT), 2)
    fa = 1 << (n - 1 - si - s)
    fb = 1 << (n - 1 - ei - s)
    sa, sb = fa, fb
    da = db = 0
    while True:
        if fa.bit_count() <= fb.bit_count():
            fa = ((fa << 1) | (fa >> 1) | (fa << s) | (fa >> s)) & openm & ~sa
            if fa & sb:
                return da + 1 + db
            if not fa:
                return -1
            sa |= fa
            da += 1
        else:
            fb = ((fb << 1) | (fb >> 1) | (fb << s) | (fb >> s)) & openm & ~sb
            if fb & sa:
                return da + db + 1
            if not fb:
                return -1
            sb |= fb
            db += 1
        if da + db > budget:
            return None


def solve(chunk):
    w = chunk.find(b"\n")
    if w < 0:
        w = len(chunk)
    if not chunk.endswith(b"\n"):
        chunk += b"\n"
    s = w + 1
    rows = len(chunk) // s
    si = chunk.find(b"S")
    ei = chunk.find(b"E")
    d0 = abs(si // s - ei // s) + abs(si % s - ei % s)
    if d0 == 1:
        return 1
    if rows == 1 or w == 1:
        lo, hi = (si, ei) if si < ei else (ei, si)
        return -1 if b"#" in chunk[lo:hi] else d0
    walls = chunk.count(b"#")
    if not walls:
        return d0
    cells = rows * w
    # Bitset BFS wins when the path is near-Manhattan and the grid is not
    # huge relative to it; the level budget caps the loss (then BFS runs)
    # on forced-detour mazes such as serpentines.
    if walls * 20 <= cells * 7:
        pred = cells - walls
        if d0 * d0 // 2 < pred:
            pred = d0 * d0 // 2
        if d0 * cells < 750 * pred:
            r = bitset(chunk, s, si, ei, d0 + d0 // 4 + 32)
            if r is not None:
                return r
    return bfs(chunk, s)


def main():
    idir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    odir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(idir)[0]
    with open(os.path.join(idir, name), "rb") as fh:
        data = fh.read()
    ans = [str(solve(c)) for c in data.split(b"\n\n") if c]
    os.makedirs(odir, exist_ok=True)
    out = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(odir, out), "w") as fh:
        fh.write("\n".join(ans) + "\n")


main()
