"""Explicit original-count conditioning, separate from free-generation records."""
from tools.E1131_inputs import load,gz,sha,verify as prior_verify,records,inputs,named,VIEWS
def verify(packet):
    for p,h in packet['bindings'].items():
        if p.startswith('results/E1132/'):
            assert '..' not in p.split('/') and ':' not in p and sha(p)==h,p
        else:prior_verify(dict(bindings={p:h}))
def provided_groups(groups,rows):
    by={r['source_index']:r for r in rows}
    if len(by)!=len(rows):raise ValueError('Duplicate original identity')
    result={}
    for g,rs in groups.items():
        result[g]=[]
        for r in rs:
            original=by[r['source_index']]
            if any(original[k]!=v for k,v in r.items()):raise ValueError('Original identity disagreement')
            k=len(original['cuts'])+1
            if k<3:raise ValueError('Original eligible >=3 word count required')
            result[g].append(dict(**r,provided_word_count=k))
    return result
def fixed_denominators(observed,generated):
    a={r['group']:r for r in observed['groups']};b={r['group']:r for r in generated['groups']}
    if a.keys()!=b.keys():raise ValueError('Same original groups required')
    if any(a[g][k]!=b[g][k] for g in a for k in ('lines','words','all_pairs')):raise ValueError('Every original count/opportunity denominator must remain fixed')
def seed(vi,fold,rep):return 1132000+1000000*vi+1000*fold+rep
