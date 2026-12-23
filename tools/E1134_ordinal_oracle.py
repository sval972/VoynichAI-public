"""Independent word reconstruction, donor-pair enumeration and ordinal frame."""
from collections import defaultdict,Counter
from fractions import Fraction as F
def rebuild(rows,ledger,split):
    by={r['locus']:r for r in rows};assert len(by)==len(rows)==len({r['source_index'] for r in rows})==len(ledger);assert set(by)=={r['locus'] for r in ledger};slots=[];line={};population={};gf={}
    for r in rows:
        assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages'];assert gf.setdefault(r['group'],r['fold'])==r['fold'];ws=[];current=[];cs=set(r['cuts'])
        for i,u in enumerate(r['stream']):
            if i in cs:ws.append(''.join(current));current=[]
            current.append(u)
        ws.append(''.join(current));assert len(ws)>=3 and all(ws);line[r['locus']]=[]
        for j,w in enumerate(ws):
            role='first' if j==0 else ('last' if j==len(ws)-1 else 'interior');p=dict(page=r['page'],locus_id=r['locus'],token_index=j,token=w,length=len(w),role=role,source_index=r['source_index'],group=r['group'],fold=r['fold'],source_prediction_path=r['original_prediction_path'],source_evaluation_path=r['original_evaluation_path']);index=len(slots);line[r['locus']].append(index);slots.append(p);key=(r['locus'],len(w),role);population.setdefault(key,[]).append(index)
    where={i:k for k,ids in population.items() for i in ids};pairs=[];admitted=[];excluded=[];memo={}
    for e in ledger:
        a=by[e['locus']];assert e['page']==a['page'] and e['group']==a['group']
        if not e['eligible']:excluded.append(e);continue
        b=by[e['next_locus']];assert a['page']==b['page'] and a['group']==b['group'] and a['fold']==b['fold'];assert a['locus'].rsplit('.',1)[0]==b['locus'].rsplit('.',1)[0]==a['page'];assert int(b['locus'].rsplit('.',1)[1])-int(a['locus'].rsplit('.',1)[1])==1;admitted.append(e)
        for j in range(1,min(len(line[a['locus']]),len(line[b['locus']]))-1):
            u,v=line[a['locus']][j],line[b['locus']][j];key=(where[u],where[v])
            if key not in memo:
                aa,bb=(population[k] for k in key);memo[key]=F(sum(slots[i]['token']==slots[k]['token'] for i in aa for k in bb),len(aa)*len(bb))
            p=memo[key];pairs.append(dict(group=a['group'],page=a['page'],fold=a['fold'],a_slot=u,b_slot=v,a_locus=a['locus'],b_locus=b['locus'],index=j,expected_probability=str(p),variable=0<p<1))
    gs={}
    for p in pairs:gs.setdefault(p['group'],[]).append(p)
    variable=[p for p in pairs if p['variable']];vg={p['group'] for p in variable};ready=len(variable)>=100 and len(vg)>=10 and len(gs)>=10
    return dict(slots=slots,pairs=pairs,pools=[dict(key=list(k),slots=ids,word_counts=dict(sorted(Counter(slots[i]['token'] for i in ids).items()))) for k,ids in population.items()],admitted_edges=admitted,excluded_edges=excluded,readiness=dict(ready=ready,aligned_pairs=len(pairs),groups=len(gs),variable_pairs=len(variable),variable_groups=len(vg),movement_is_not_power=True),groups=[dict(group=g,pairs=len(ps),expected_matches=str(sum((F(p['expected_probability']) for p in ps),F(0)))) for g,ps in sorted(gs.items())])
def independent_score(f,ids):
    counts={g['group']:0 for g in f['groups']}
    for p in f['pairs']:
        if f['slots'][ids[p['a_slot']]]['token']==f['slots'][ids[p['b_slot']]]['token']:counts[p['group']]+=1
    value=sum((F(counts[g['group']],g['pairs']) for g in f['groups']),F(0))/len(f['groups']);return dict(group_matches=counts,rate=str(value))
