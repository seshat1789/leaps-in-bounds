"""Independently replay the twenty-seven-disk certificate using exact arithmetic.

python verify.py [certificate.jsonl.xz]

The normalized triangle has nonnegative coordinates of sum k. Its upper cells
have labels summing to k-1 and points label+mass. Lower labels sum to k-2
and points are label+1-mass. Each mass is a nonnegative vector of sum one.
In this normalization a counterexample requires squared distance >2 for every pair.
"""
import lzma
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations
from math import gcd
from pathlib import Path


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


AXES = range(3)
STATS = Counter()


def reduced(constant, entries, i, j):
    """Eliminate the last barycentric weight of each cell. Return affine row."""
    row = [constant, 0, 0, 0, 0]
    for cell, t, scale in entries:
        require(cell in (i, j), "constraint involves a third center")
        offset = 1 if cell == i else 3
        if t < 2:
            row[offset+t] += scale
        else:
            row[0] += scale
            row[offset] -= scale
            row[offset+1] -= scale
    return tuple(row)


def vertex(rows):
    """Unique intersection of four affine hyperplanes, in homogeneous integers."""
    matrix = [list(row[1:]) + [-row[0]] for row in rows]
    for col in range(4):
        pivot = next((k for k in range(col, 4) if matrix[k][col]), None)
        if pivot is None:
            return None
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        lead = matrix[col]
        for k, row in enumerate(matrix):
            if k != col and row[col]:
                a, b = lead[col], row[col]
                result = [a*x-b*y for x, y in zip(row, lead)]
                divisor = gcd(*result) or 1
                matrix[k] = [x//divisor for x in result]
    # A common positive denominator keeps comparisons exact without fractions.
    den = 1
    for i, row in enumerate(matrix):
        den *= abs(row[i])
    return (den,) + tuple((den//row[i])*row[-1] for i, row in enumerate(matrix))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


@lru_cache(maxsize=None)
def certify_geometry(denied, deltas):
    """If all candidate strict comparisons fail, verify squared distance ≤ 2."""
    simplex = [(0,-1,0,0,0), (0,0,-1,0,0), (-1,1,1,0,0),
               (0,0,0,-1,0), (0,0,0,0,-1), (-1,0,0,1,1)]
    constraints = tuple(simplex) + denied
    # The polytope is bounded. Every nonempty polytope has vertices, including
    # lower-dimensional ones. Each has four independent tight constraints.
    # A convex quadratic attains its maximum at one of these vertices.
    for active in combinations(constraints, 4):
        v = vertex(active)
        if v is None or any(dot(row, v) > 0 for row in constraints):
            continue
        require(sum(dot(row, v)**2 for row in deltas) <= 2*v[0]**2,
                ("invalid geometric implication", denied, deltas, v))
    STATS["geometry_polytopes"] += 1


def comparison_edges(lower, upper):
    """If A+B>1 and A+C≤1, then C<B whenever the participating cells occur."""
    upper_by_mass = defaultdict(set)
    for a,b in upper:
        upper_by_mass[a].add(b)
        upper_by_mass[b].add(a)
    edges = set()
    for u,v in lower:
        for a,b in ((u,v),(v,u)):
            for c in upper_by_mass[a]:
                mask = (1 << a[0]) | (1 << b[0]) | (1 << c[0])
                edges.add((mask,3*c[0]+c[1],3*b[0]+b[1]))
    return sorted(edges)


def has_cycle(support, edges, vertex_count):
    successors = [[] for _ in range(vertex_count)]
    indegree = [0]*vertex_count
    for needed,i,j in edges:
        if needed & support == needed:
            successors[i].append(j)
            indegree[j] += 1
    stack = [i for i in range(vertex_count) if not indegree[i]]
    removed = 0
    while stack:
        i = stack.pop()
        removed += 1
        for j in successors[i]:
            indegree[j] -= 1
            if not indegree[j]:
                stack.append(j)
    return removed != vertex_count


class Board:
    def __init__(self, k):
        self.k = k
        self.labels = [(a,b,level-a-b) for level in (k-1,k-2)
                       for a in range(level+1) for b in range(level+1-a)]
        self.cells = range(len(self.labels))
        self.up = [sum(label) == k-1 for label in self.labels]
        self.index = {label:i for i,label in enumerate(self.labels)}
        require(len(self.index) == k*k, "wrong cell count")
        self.ordinary, lower, upper = self.rules()
        self.edges = comparison_edges(lower, upper)

    @lru_cache(maxsize=None)
    def expression(self, term):
        """Return a constant and a sparse list of (cell, mass-index, coefficient)."""
        kind, i, j, *axes = term
        t = axes[0]
        if kind == "turn":
            return 1, [(i, t, -1), (j, axes[1], -1)]
        if kind == "axis":
            weights = [(t, 1)]
        elif kind == "cut":
            weights = [(t, 4), (axes[1], 1)]
        else:
            require(kind == "sharp", kind)
            weights = [(t, 15), (axes[1], 4)]
        constant = -weights[0][1]
        entries = []
        for axis, scale in weights:
            constant += scale * (self.labels[i][axis] - self.labels[j][axis]
                                 + int(not self.up[i]) - int(not self.up[j]))
            entries.extend([(i, axis, scale if self.up[i] else -scale),
                            (j, axis, -scale if self.up[j] else scale)])
        return constant, entries

    @lru_cache(maxsize=None)
    def verify_disjunction(self, i, j, alternatives):
        denied = tuple(sorted(reduced(*self.expression(term), i, j) for term in alternatives))
        deltas = []
        for t in AXES:
            c, entries = self.expression(("axis", i, j, t))
            deltas.append(reduced(c+1, entries, i, j))
        certify_geometry(denied, tuple(deltas))

    def rules(self):
        ordinary = set()
        lower, upper = [], []
        # An upper pair of masses from a single simplex sums to at most one.
        for i in self.cells:
            for a,b in combinations(AXES, 2):
                upper.append(((i,a),(i,b)))
        for i in self.cells:
            for j in self.cells:
                if i == j:
                    continue
                delta = [x-y for x,y in zip(self.labels[i],self.labels[j])]
                for t in AXES:
                    if self.up[i] and not self.up[j] and delta == [int(a == t) for a in AXES]:
                        term = ("axis",i,j,t)
                        ordinary.add(term)
                        lower.append(((i,t),(j,t)))
                for a,b in permutations(AXES,2):
                    if self.up[i] == self.up[j] and delta == [int(t == a)-int(t == b) for t in AXES]:
                        u,v = (b,a) if self.up[i] else (a,b)
                        ordinary.add(("turn",i,j,u,v))
                    c = 3-a-b
                    if self.up[i] and not self.up[j] and delta == [(-1 if t == c else 1) for t in AXES]:
                        ordinary.add(("turn",i,j,c,c))
        for term in sorted(ordinary):
            self.verify_disjunction(term[1],term[2],(term,))
            if term[0] == "turn":
                _,i,j,a,b = term
                upper.append(((i,a),(j,b)))
        return ordinary, lower, upper

    def parse(self, raw):
        require(isinstance(raw,list) and len(raw) in (4,5), "malformed comparison")
        # Reject booleans and numeric lookalikes before cached tuple comparisons.
        require(type(raw[0]) is str and all(type(x) is int for x in raw[1:]), raw)
        return self.typed_term(tuple(raw))

    @lru_cache(maxsize=None)
    def typed_term(self, term):
        kind,i,j,*axes = term
        require(kind in ("axis","cut","sharp","turn") and
                len(axes) == (1 if kind == "axis" else 2), term)
        require(i in self.cells and j in self.cells and i != j and
                all(t in AXES for t in axes), term)
        return term

    @lru_cache(maxsize=None)
    def validate_split(self, split):
        _,i,j,*_ = split[0]
        require(len(split) == len(set(split)), "repeated branch")
        # All alternatives must involve that same pair. Exact verification
        # below works for any collection of the allowed affine tests.
        for term in split:
            require(term[0] in ("axis","cut","sharp") and {term[1],term[2]} == {i,j},
                    ("mixed pair or invalid branch",term))
        self.verify_disjunction(i,j,split)

    def check_tree(self, tree, active, terms, splits, leaves):
        # All indices refer to explicit JSON tables. The meaning of an index is
        # validated on the current board, even if it appeared earlier.
        def item(table, i):
            require(type(i) is int and 0 <= i < len(table), "bad table reference")
            return table[i]

        cache = {}

        def leaf(index):
            if index in cache:
                return cache[index]
            row = item(leaves, index)
            require(isinstance(row, list) and row and len(row) % 2 == 0, "bad leaf")
            n = len(row) // 2
            required = set()
            coeff = {}
            total = 0
            for j in range(n):
                term = self.typed_term(item(terms, row[j]))
                weight = row[n+j]
                require(type(weight) is int and weight > 0, "nonpositive integer weight")
                require(term[1] in active and term[2] in active, "term outside support")
                if term not in self.ordinary:
                    required.add(term)
                c, entries = self.expression(term)
                total += weight*c
                for i, t, a in entries:
                    if i not in coeff:
                        coeff[i] = [0,0,0]
                    coeff[i][t] += weight*a
            require(total + sum(max(v) for v in coeff.values()) <= 0, "positive leaf maximum")
            cache[index] = required
            STATS["distinct_leaves_in_trees"] += 1
            return required

        def visit(node, path):
            if type(node) is int:
                require(leaf(node) <= path, "branch term missing on this path")
                STATS["leaves"] += 1
                return
            require(isinstance(node,list) and len(node)>1, "bad branch")
            split = item(splits, node[0])
            require(len(split) == len(node)-1, "wrong branch count")
            for t in split:
                self.typed_term(t)
            self.validate_split(split)
            require(split[0][1] in active and split[0][2] in active, "split beyond support")
            STATS["splits"] += 1
            for term, child in zip(split, node[1:]):
                visit(child, path | {term})

        visit(tree, set())

    @lru_cache(maxsize=None)
    def transforms(self, anchor, target):
        """All cell maps hitting target at the chosen anchor, each at most once."""
        maps = set()
        for perm in permutations(AXES):
            coords = [tuple(x[t] for t in perm) for x in self.labels]
            for z in target.labels:
                # The orientation of the image of the anchor fixes the sign.
                sign = 1 if self.up[anchor] == (sum(z)==target.k-1) else -1
                shift = tuple(t-sign*s for s,t in zip(coords[anchor],z))
                require(sum(shift) == (target.k-self.k if sign==1 else target.k+self.k-3),
                        "wrong shift level")
                image = tuple(target.index.get(tuple(sign*a+b for a,b in zip(u,shift)), -1)
                              for u in coords)
                maps.add(image)
        # Plane map is X -> perm(X)+shift for translations, and
        # X -> shift+1-perm(X) for reflections; the latter swaps the two cell
        # orientations. Both preserve differences up to a signed permutation.
        return [(sum(1<<i for i,j in enumerate(image) if j>=0),
                 tuple(1<<j if j>=0 else 0 for j in image)) for image in maps]

    def copies(self, support, target):
        require(support, "empty support")
        mask = sum(1<<i for i in support)
        for domain, image in self.transforms(support[0],target):
            if domain & mask == mask:
                yield sum(image[i] for i in support)


def verified_masks(paths):
    STATS.clear()
    # Squared distance in a single cell is convex in both simplex masses.
    # It is at most 2 at every pair of their vertices, hence on the entire cell.
    require(all(sum((int(t==a)-int(t==b))**2 for t in AXES) <= 2
                for a in AXES for b in AXES), "same-label diameter")
    boards = {k:Board(k) for k in (5,6)}
    target = boards[6]
    # Attainment at the non-strict threshold: remove one corner of the
    # 28-point side-six triangular lattice and check every remaining pair.
    witness = [(a,b,6-a-b) for a in range(7) for b in range(7-a)][1:]
    require(len(witness) == 27 and all(min(p) >= 0 and sum(p) == 6 for p in witness),
            "invalid side-six witness")
    require(min(sum((a-b)**2 for a,b in zip(p,q)) for p,q in combinations(witness,2)) == 2,
            "side-six witness separation")
    STATS["witness_centers"] = len(witness)
    masks = set()
    for path in paths:
        consume(path, masks, boards, target)
        print(path.name, json.dumps(STATS,sort_keys=True), flush=True)
    STATS["forbidden_masks"] = len(masks)
    return masks


def consume(path, masks, boards, target):
    terms, splits = [], []
    with lzma.open(path,"rt",encoding="utf-8") as handle:
        cycles = json.loads(next(handle))
        require(isinstance(cycles,list) and len(cycles) == 1402, "expected 1402 cycles")
        for mask in cycles:
            require(type(mask) is int and 0 < mask < (1<<36), "invalid cycle support")
            require(has_cycle(mask,target.edges,108), ("no strict cycle",mask))
            support = tuple(i for i in target.cells if mask & (1<<i))
            masks.update(target.copies(support,target))
        STATS["cycle_records"] = len(cycles)
        for line_num, line in enumerate(handle,2):
            record = json.loads(line)
            require(isinstance(record,list) and len(record)==6, ("bad record",line_num))
            k,support,new_terms,new_splits,leaves,tree = record
            require(type(k) is int and k in boards, ("invalid board",line_num))
            board = boards[k]
            require(isinstance(support,list) and support and
                    all(type(i) is int and i in board.cells for i in support)
                    and sorted(set(support)) == support, ("invalid support",line_num))
            for table in (new_terms,new_splits,leaves):
                require(isinstance(table,list), "expected table")
            terms.extend(board.parse(t) for t in new_terms)
            for s in new_splits:
                require(isinstance(s,list) and s and
                        all(type(j) is int and 0 <= j < len(terms) for j in s), "invalid split")
                splits.append(tuple(terms[j] for j in s))
            board.check_tree(tree,set(support),terms,splits,leaves)
            masks.update(board.copies(tuple(support),target))
            STATS[f"tree_records_k{k}"] += 1
            del tree, record, leaves, line


def main():
    from hitting import uncovered
    paths = ([Path(x) for x in sys.argv[1:]] if len(sys.argv)>1 else
             sorted(Path(__file__).parent.glob("certificate-*.jsonl.xz")))
    require(paths, "no certificate files found")
    masks = verified_masks(paths)
    print(json.dumps(STATS,sort_keys=True), flush=True)
    result = uncovered(masks)
    print("Uncovered",result,flush=True)
    require(result == (0,None), ("uncovered pattern",result))
    print("All 27-cell selections excluded.")


if __name__ == "__main__":
    main()
