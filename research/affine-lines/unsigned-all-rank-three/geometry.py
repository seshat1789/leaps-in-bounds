"""Identify unoriented incidence patterns by exact point and line isomorphism."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations

@lru_cache(maxsize=None)
def triples(n):
    return tuple(sorted(combinations(range(n),3),key=lambda t:t[::-1]))

@lru_cache(maxsize=40000)
def pattern(n, zero_positions):
    zero = {triples(n)[i] for i in zero_positions}
    pairs = defaultdict(set)
    for t in zero:
        for pair in combinations(t,2):
            pairs[pair].update(t)
    lines = sorted(set(tuple(sorted(line)) for line in pairs.values()))
    return Geometry(n, lines)

def from_word(word,n):
    assert len(word) == len(triples(n))
    return pattern(n,tuple(i for i,s in enumerate(word) if s=='0'))

class Geometry:
    def __init__(self,n,lines):
        self.n = n
        self.lines = tuple(sorted(tuple(sorted(line)) for line in lines if len(line)>=3))
        self.zeros = {triple for line in self.lines for triple in combinations(line,3)}
        at = [[line for line in self.lines if i in line] for i in range(n)]
        colors = [0]*n
        while True:
            data = [(colors[i],tuple(sorted(tuple(sorted(colors[j] for j in line if j!=i)) for line in at[i])))
                    for i in range(n)]
            colors_by_data = {q:i for i,q in enumerate(sorted(set(data)))}
            new = [colors_by_data[q] for q in data]
            if len(set(colors)) == len(colors_by_data):
                break
            colors = new
        self.colors = new
        self.signature = (n,tuple(sorted(new)),tuple(sorted(tuple(sorted(new[j] for j in line)) for line in self.lines)))

    def delete(self,pivot):
        return Geometry(self.n-1,[tuple(i-(i>pivot) for i in line if i!=pivot) for line in self.lines])

    def isomorphic(self,other):
        if self.signature != other.signature:
            return False
        if self.lines == other.lines:
            return True
        domains = [[j for j in range(self.n) if self.colors[i]==other.colors[j]] for i in range(self.n)]
        order = sorted(range(self.n),key=lambda i:(len(domains[i]),-sum(i in line for line in self.lines),i))
        preimages = [[(i,j,tuple(sorted((i,j,point))) in self.zeros) for i,j in combinations(order[:k],2)]
                     for k,point in enumerate(order)]
        used = set()
        mapping = {}
        def place(k):
            if k == self.n:
                return True
            point=order[k]
            for candidate in domains[point]:
                if candidate in used:
                    continue
                if any((tuple(sorted((candidate,mapping[i],mapping[j]))) in other.zeros)!=dependent
                       for i,j,dependent in preimages[k]):
                    continue
                used.add(candidate)
                mapping[point] = candidate
                if place(k+1):
                    return True
                used.remove(candidate)
                del mapping[point]
            return False
        return place(0)

class Index:
    def __init__(self):
        self.buckets = defaultdict(list)
        self.cache = {}

    def add(self,key,geometry):
        assert self.find(geometry, False) is None
        self.buckets[geometry.signature].append((geometry,key))
        self.cache[geometry.lines] = key

    def find(self,geometry,required=True):
        if geometry.lines not in self.cache:
            values = [key for candidate,key in self.buckets[geometry.signature]
                      if geometry.isomorphic(candidate)]
            if not values and not required:
                return None
            assert len(values)==1, (geometry.n,geometry.lines,values)
            self.cache[geometry.lines]=values[0]
        return self.cache[geometry.lines]
