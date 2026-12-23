"""One exact ordinal placement test; every line inventory/length/edge held."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from src.statistics.literal_pair_allocation import checked_rows,buckets

def frame(rows,ledger,split):
    by={r['locus']:r for r in rows}
    if len(by)!=len(rows) or len({r['source_index'] for r in rows})!=len(rows):raise ValueError('Distinct original TRAIN identities')
    if len(ledger)!=len(rows) or {r['locus'] for r in ledger}!=set(by):raise ValueError('Complete original conservative ledger required')
    raw=[];extra=[];gf={}
    for r in rows:
        if split[r['group']]['split']!='train' or r['page'] not in split[r['group']]['pages']:raise ValueError('Original TRAINpage required')
        if gf.setdefault(r['group'],r['fold'])!=r['fold']:raise ValueError('Original physicalgroup crossesfolds')
        cuts=(0,*r['cuts'],len(r['stream']))
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            raw.append(dict(page=r['page'],locus_id=r['locus'],token_index=i,token=''.join(r['stream'][a:b])));extra.append(dict(source_index=r['source_index'],group=r['group'],fold=r['fold'],source_prediction_path=r['original_prediction_path'],source_evaluation_path=r['original_evaluation_path']))
    slots=[dict(**a,**b) for a,b in zip(checked_rows(raw),extra)];line=defaultdict(list)
    for i,s in enumerate(slots):line[s['locus_id']].append(i)
    pools=buckets(slots,'line');where={i:k for k,ids in pools.items() for i in ids};counts={k:Counter(slots[i]['token'] for i in ids) for k,ids in pools.items()};pairs=[];excluded=[];admitted=[]
    for edge in ledger:
        a=by[edge['locus']]
        if (edge['page'],edge['group'])!=(a['page'],a['group']):raise ValueError('Ledger identity mismatch')
        if not edge['eligible']:excluded.append(edge);continue
        if edge['next_locus'] not in by:raise ValueError('Missing admitted nextline')
        b=by[edge['next_locus']];pa,na=a['locus'].rsplit('.',1);pb,nb=b['locus'].rsplit('.',1)
        if pa!=pb or pa!=a['page'] or b['page']!=a['page'] or int(nb)!=int(na)+1 or b['group']!=a['group'] or b['fold']!=a['fold']:raise ValueError('Conservative consecutive source/group/fold geometry')
        aa=line[a['locus']];bb=line[b['locus']];admitted.append(edge)
        for j in range(1,min(len(aa),len(bb))-1):
            u,v=aa[j],bb[j];ka,kb=where[u],where[v];ca,cb=counts[ka],counts[kb];p=F(sum(n*cb[w] for w,n in ca.items()),len(pools[ka])*len(pools[kb]))
            pairs.append(dict(group=a['group'],page=a['page'],fold=a['fold'],a_slot=u,b_slot=v,a_locus=a['locus'],b_locus=b['locus'],index=j,expected_probability=str(p),variable=0<p<1))
    grouped=defaultdict(list)
    for p in pairs:grouped[p['group']].append(p)
    variable=[p for p in pairs if p['variable']];ready=len(variable)>=100 and len({p['group'] for p in variable})>=10 and len(grouped)>=10
    return dict(slots=slots,pairs=pairs,pools=[dict(key=list(k),slots=ids,word_counts=dict(sorted(counts[k].items()))) for k,ids in pools.items()],admitted_edges=admitted,excluded_edges=excluded,
        readiness=dict(ready=ready,aligned_pairs=len(pairs),groups=len(grouped),variable_pairs=len(variable),variable_groups=len({p['group'] for p in variable}),movement_is_not_power=True),
        groups=[dict(group=g,pairs=len(ps),expected_matches=str(sum((F(p['expected_probability']) for p in ps),F(0)))) for g,ps in sorted(grouped.items())])

def score(f,donors=None):
    words=[r['token'] for r in f['slots']];donors=list(range(len(words))) if donors is None else donors;matches=Counter()
    for p in f['pairs']:matches[p['group']]+=words[donors[p['a_slot']]]==words[donors[p['b_slot']]]
    counts={r['group']:matches[r['group']] for r in f['groups']};rate=sum((F(counts[r['group']],r['pairs']) for r in f['groups']),F(0))/len(f['groups'])
    return dict(group_matches=counts,rate=str(rate))
def interpret(f,observed,nulls):
    if len(nulls)!=999:raise ValueError('All frozen allocations required')
    gs=f['groups'];expected=sum((F(g['expected_matches'])/g['pairs'] for g in gs),F(0))/len(gs);actual=F(observed['rate']);residual=actual-expected;values=[F(n['rate']) for n in nulls]
    deletions=[]
    for omit in gs:
        remaining=[g for g in gs if g['group']!=omit['group']];r=sum((F(observed['group_matches'][g['group']],g['pairs'])-F(g['expected_matches'])/g['pairs'] for g in remaining),F(0))/len(remaining)
        deletions.append(dict(omitted=omit['group'],residual=str(r)))
    extreme=sum(v>=actual for v in values);tail=F(1+extreme,1000);passed=residual>=F(1,200) and tail<=F(1,100) and all(F(d['residual'])>0 for d in deletions)
    return dict(observed_rate=str(actual),expected_rate=str(expected),residual=str(residual),extreme=extreme,upper_tail=str(tail),null_mean=str(sum(values,F(0))/999),null_min=str(min(values)),null_max=str(max(values)),deletions=deletions,passed=passed)
