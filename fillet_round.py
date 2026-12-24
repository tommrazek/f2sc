"""A constant-radius fillet that consumes a narrow face, built as a joined extrude.

Fusion rounds two concave edges that bound one narrow face with a single blend tangent to the
faces beyond them when the radius is too large for the face between: the narrow face goes
away, and the blend is one cylinder tangent to the two outer planes. SolidCraft 0.57 refuses
this ("one blend runs inside the band another takes off a face they share"). Where the edges
are straight and parallel, the outer faces planar and parallel to them, and the shared face a
plane or a convex cylinder along them, the result is the body joined with the prism whose
section is bounded by the two edges, the outer planes and the blend's arc: this module finds
that section in the body as it stands before the fillet (SolidCraft's STEP of it).
"""
import math
import re

TOL = 1e-6


class Step:
    """The faces, edges and surfaces of a STEP file that SolidCraft writes."""

    def __init__(self, text):
        self.e = {int(m.group(1)): m.group(2).replace("\n", "")
                  for m in re.finditer(r"#(\d+)\s*=\s*(.*?);\s*\n", text, re.S)}
        self.faces = {i: s for i, s in self.e.items() if s.startswith("ADVANCED_FACE")}
        self.edge_faces = {}
        for fi in self.faces:
            for ec in self.face_edges(fi):
                self.edge_faces.setdefault(ec, []).append(fi)

    @staticmethod
    def refs(s):
        return [int(x) for x in re.findall(r"#(\d+)", s)]

    @staticmethod
    def nums(s):
        return [float(x) for x in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", s)]

    def point(self, i):
        s = self.e[i]
        return self.nums(s[s.index("(", s.index("(") + 1):])[:3]

    def vec(self, i):
        s = self.e[i]
        return self.nums(s[s.index("(", s.index("(") + 1):])[:3]

    def axis(self, i):
        r = self.refs(self.e[i])
        return self.point(r[0]), (self.vec(r[1]) if len(r) > 1 else [0.0, 0.0, 1.0])

    def face_edges(self, fi):
        out = []
        for b in self.refs(self.faces[fi])[:-1]:
            for oe in self.refs(self.e[self.refs(self.e[b])[0]]):
                out.append(self.refs(self.e[oe])[-1])
        return out

    def surface(self, fi):
        """(kind, origin, axis, radius or None, sense) of a face's surface."""
        s = self.faces[fi]
        sense = s.rstrip(")").rstrip().endswith(".T.")
        sf = self.e[self.refs(s)[-1]]
        kind = sf.split("(")[0].strip()
        o, n = self.axis(self.refs(sf)[0])
        rad = self.nums(sf.rsplit(",", 1)[1])[0] if kind == "CYLINDRICAL_SURFACE" else None
        return kind, o, n, rad, sense

    def line_edge(self, ec):
        """The end points of a straight edge, else None."""
        s = self.e[ec]
        r = self.refs(s)
        c = self.e[r[2]]
        if c.startswith("SURFACE_CURVE"):
            c = self.e[self.refs(c)[0]]
        if not c.startswith("LINE"):
            return None
        return self.point(self.refs(self.e[r[0]])[0]), self.point(self.refs(self.e[r[1]])[0])


def sub(a, b):
    return [x - y for x, y in zip(a, b)]


def add(a, b):
    return [x + y for x, y in zip(a, b)]


def mul(a, k):
    return [x * k for x in a]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def unit(a):
    n = math.sqrt(dot(a, a))
    return [x / n for x in a]


class NoRound(Exception):
    pass


def full_rounds(step_text, picks, radius):
    """For edge picks (points on the edges) and a radius: the prisms to join, each as
    {origin, x_dir, y_dir, length, loop: [(u, v) of tA, v1, v2, tB], arc_through: (u, v)},
    the section in the plane through the edges' start, extruded `length` along x_dir x y_dir.
    Raises NoRound when the picks are not pairs of such edges."""
    st = Step(step_text)
    found = []
    for p in picks:
        best = None
        for ec in st.edge_faces:
            ends = st.line_edge(ec)
            if ends is None or len(st.edge_faces[ec]) != 2:
                continue
            m = mul(add(*ends), 0.5)
            d_ = math.dist(m, p)
            if best is None or d_ < best[0]:
                best = (d_, ec, ends)
        if best is None or best[0] > 1e-4:
            raise NoRound(f"no straight edge at {p}")
        found.append(best[1:])
    # pair the edges by the face they share
    pairs, left = [], list(range(len(found)))
    while left:
        i = left.pop(0)
        fi = set(st.edge_faces[found[i][0]])
        mate = [j for j in left if len(fi & set(st.edge_faces[found[j][0]])) == 1]
        if len(mate) != 1:
            raise NoRound("an edge that does not share one face with exactly one other picked edge")
        left.remove(mate[0])
        pairs.append((i, mate[0]))
    out = []
    for i, j in pairs:
        (e1, ends1), (e2, ends2) = found[i], found[j]
        S = (set(st.edge_faces[e1]) & set(st.edge_faces[e2])).pop()
        A = next(f for f in st.edge_faces[e1] if f != S)
        B = next(f for f in st.edge_faces[e2] if f != S)
        d = unit(sub(ends1[1], ends1[0]))
        if abs(abs(dot(d, unit(sub(ends2[1], ends2[0])))) - 1) > TOL:
            raise NoRound("edges not parallel")
        # both edges must span the same stretch along d
        lo1, hi1 = sorted(dot(q, d) for q in ends1)
        lo2, hi2 = sorted(dot(q, d) for q in ends2)
        if abs(lo1 - lo2) > 1e-6 or abs(hi1 - hi2) > 1e-6:
            raise NoRound("edges of different extents")
        planes = []
        for F in (A, B):
            kind, o, n, _, sense = st.surface(F)
            if kind != "PLANE":
                raise NoRound("a face beside the edges is not planar")
            n = unit(n if sense else mul(n, -1))
            if abs(dot(n, d)) > TOL:
                raise NoRound("a face beside the edges is not parallel to them")
            planes.append((o, n))
        (oA, nA), (oB, nB) = planes
        # the section's frame: x across, y across, the extrude along d
        x = unit(sub(nA, mul(d, dot(nA, d))))
        y = cross(d, x)
        O = mul(d, lo1)  # plane through the edges' start (O is on it; the frame origin)
        uv = lambda q: (dot(sub(q, O), x), dot(sub(q, O), y))
        nA2 = (dot(nA, x), dot(nA, y))
        nB2 = (dot(nB, x), dot(nB, y))
        cA, cB = dot(nA, oA) - dot(nA, O), dot(nB, oB) - dot(nB, O)
        # n . C = c + r (centre outside both planes: a concave corner filled)
        det = nA2[0] * nB2[1] - nA2[1] * nB2[0]
        if abs(det) < 1e-9:
            raise NoRound("parallel outer faces")
        rA, rB = cA + radius, cB + radius
        C = ((rA * nB2[1] - nA2[1] * rB) / det, (nA2[0] * rB - rA * nB2[0]) / det)
        X = ((cA * nB2[1] - nA2[1] * cB) / det, (nA2[0] * cB - cA * nB2[0]) / det)
        v1, v2 = uv(min(ends1, key=lambda q: dot(q, d))), uv(min(ends2, key=lambda q: dot(q, d)))
        mS = ((v1[0] + v2[0]) / 2, (v1[1] + v2[1]) / 2)
        kind, so, sn, srad, ssense = st.surface(S)
        if kind == "PLANE":
            n_ = unit(sn if ssense else mul(sn, -1))
            nS = (dot(n_, x), dot(n_, y))
            clear = nS[0] * C[0] + nS[1] * C[1] - (dot(n_, so) - dot(n_, O))
        elif kind == "CYLINDRICAL_SURFACE" and abs(abs(dot(unit(sn), d)) - 1) < TOL and ssense:
            # a convex cylinder (material inside) along the edges
            c0 = uv(so)
            nS = unit2((mS[0] - c0[0], mS[1] - c0[1]))
            clear = math.dist(C, c0) - srad
        else:
            raise NoRound("the shared face is neither a plane nor a convex cylinder along the edges")
        if nS[0] * (X[0] - mS[0]) + nS[1] * (X[1] - mS[1]) >= 0:
            raise NoRound("a convex corner (only concave ones are built)")
        if clear < radius - 1e-6:
            raise NoRound("the blend does not clear the shared face")
        tA = (C[0] - radius * nA2[0], C[1] - radius * nA2[1])
        tB = (C[0] - radius * nB2[0], C[1] - radius * nB2[1])
        # tA must lie on the far side of v1 from v2 along plane A (the blend lands on face A)
        if math.dist(tA, v2) <= math.dist(v1, v2) or math.dist(tB, v1) <= math.dist(v1, v2):
            raise NoRound("the blend's tangent lines fall between the edges")
        mid = unit2((nA2[0] + nB2[0], nA2[1] + nB2[1]))
        through = (C[0] - radius * mid[0], C[1] - radius * mid[1])
        inside = ((mS[0] + through[0]) / 2, (mS[1] + through[1]) / 2)
        out.append({"origin": O, "x_dir": x, "y_dir": y, "length": hi1 - lo1,
                    "loop": [tA, v1, v2, tB], "arc_through": through, "inside": inside})
    return out


def unit2(a):
    n = math.hypot(*a)
    return (a[0] / n, a[1] / n)
