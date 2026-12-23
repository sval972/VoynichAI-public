"""Column-interval policy. Expected spelling is never an input."""
from functools import lru_cache
from tools.E374_template_shapes import normalize,scores,decide
from tools.E386_sequence_graph import solve

def canonical(points):
    normalize(points,1)  # Exact input validation; does not alter the source list.
    if not points:return (),[0,0],[0,0]
    x=min(p[0] for p in points);y=min(p[1] for p in points)
    pts=tuple(sorted((a-x,b-y) for a,b in points))
    return pts,[x,y],[max(a for a,b in pts)+1,max(b for a,b in pts)+1]

def compose(parts,gap):
    if type(gap) is not int or gap<0:raise ValueError('Nonnegative integer gap')
    out=[];placements=[];offset=0
    for i,p in enumerate(parts):
        pts,origin,size=canonical(p)
        if not pts:raise ValueError('Nonempty supplied source letter')
        placed=[(x+offset,y) for x,y in pts];out.extend(placed)
        placements.append(dict(part_index=i,span=[offset,offset+size[0]],source_origin=origin,source_size=size,points=[list(p) for p in placed]))
        offset+=size[0]+gap
    canonical(out)
    return out,placements

class Evaluator:
    def __init__(self,templates,grid=32):
        self.templates=dict(templates);self.grid=grid;self.patterns=[];self.ids={}
        # Cache is per immutable supplied key, never shared across different keys.
        self.evaluate=lru_cache(maxsize=4096)(self._evaluate)
    def _evaluate(self,pts):
        mask=normalize(list(pts),self.grid);bits=sum(1<<b for b in mask)
        if bits not in self.ids:
            ss=scores(mask,self.templates);d=decide(ss,bool(mask));index=len(self.patterns);self.ids[bits]=index
            self.patterns.append(dict(id=index,bits_hex=hex(bits),foreground_grid_cells=len(mask),scores={k:[v.numerator,v.denominator] for k,v in ss.items()},decision=d))
        return self.ids[bits]
    def read(self,points,cap=10000):
        pts,origin,size=canonical(points);w,h=size;columns=[[] for x in range(w)]
        for x,y in pts:columns[x].append((x,y))
        edges=[];intervals=[]
        for a in range(w):
            if not columns[a]:edges.append((a,a+1,None));continue
            selected=[]
            for b in range(a+1,w+1):
                selected.extend(columns[b-1])
                if not columns[b-1]:continue
                ymin=min(y for x,y in selected);local=tuple((x-a,y-ymin) for x,y in selected)
                sid=self.evaluate(local);intervals.append([a,b,sid]);label=self.patterns[sid]['decision']['accepted_label']
                if label is not None:edges.append((a,b,label))
        return dict(origin=origin,size=size,intervals=intervals,graph=solve(w,edges,cap))
