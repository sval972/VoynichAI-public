"""Independent Cartesian maps and direct count-table scoring; no producer imports."""
from itertools import product
from fractions import Fraction

class IndependentPrior:
    def __init__(self,model):
        self.order=model['order'];self.alphabet=set(model['alphabet']);self.size=len(self.alphabet);self.counts={tuple(r['context']):dict(r['outcomes']) for r in model['context_counts']};self.totals={tuple(r['context']):r['total'] for r in model['context_counts']};self.cache={}
    def score(self,text):
        history=['<BOS>']*self.order;n=d=1
        for raw in list(text)+['<EOS>']:
            c=raw if raw in self.alphabet else '<UNK>';context=tuple(history[-self.order:]) if self.order else ();key=(context,c)
            if key not in self.cache:self.cache[key]=Fraction(self.counts.get(context,{}).get(c,0)*10+1,self.totals.get(context,0)*10+self.size)
            f=self.cache[key];n*=f.numerator;d*=f.denominator;history.append(c)
        return Fraction(n,d)

def cartesian_maps(request):
    columns=sorted(request['domains'])
    for choices in product(*(range(len(request['domains'][u])) for u in columns)):
        mapping={u:request['domains'][u][j]['text'] for u,j in zip(columns,choices,strict=True)}
        if len(set(mapping.values()))<len(mapping):continue
        yield dict(assignment_indices=list(choices),observed_key={u:{'kind':'LITERAL','text':mapping[u]} for u in columns},projected_text=''.join(mapping[u] for u in request['units']))

def independent_injections(request):
    """Actual larger replay: Cartesian backtracking with early all-different."""
    columns=sorted(request['domains']);mapping={};choices=[]
    def visit(i,used):
        if i==len(columns):
            yield dict(assignment_indices=list(choices),observed_key={u:{'kind':'LITERAL','text':mapping[u]} for u in columns},projected_text=''.join(mapping[u] for u in request['units']));return
        u=columns[i]
        for j,a in enumerate(request['domains'][u]):
            c=a['text']
            if c in used:continue
            mapping[u]=c;choices.append(j);yield from visit(i+1,used|{c});choices.pop();del mapping[u]
    yield from visit(0,set())
