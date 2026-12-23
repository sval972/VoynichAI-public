"""Exact question deduplication within a named, unchanged original model.

No alphabet equivalence, source merging, key transport, or status inference.
"""
import json

def canonical_queries(queries):
    if not isinstance(queries,(list,tuple)):raise ValueError('Literal query sequence required')
    pairs={}
    for q in queries:
        if not isinstance(q,(list,tuple)) or len(q)!=2 or not isinstance(q[0],(list,tuple)) or not q[0] or any(type(u) is not int or u<0 for u in q[0]) or type(q[1]) is not str or not q[1]:raise ValueError('Nonempty unit word and raw required')
        value=[list(q[0]),q[1]];pairs[json.dumps(value,ensure_ascii=False,separators=(',',':'))]=value
    return [pairs[k] for k in sorted(pairs)]

def pack_original_questions(cases):
    models={};pending={};refs=set()
    for c in cases:
        ref=(c['origin_experiment'],c['target_id'])
        if ref in refs:raise ValueError('Duplicate origin reference')
        refs.add(ref);mid=c['model_id'];spec=c['original_spec']
        if mid in models and models[mid]!=spec:raise ValueError('Original model changed')
        models[mid]=spec;q=canonical_queries(c['positive_queries']);key=(mid,json.dumps(q,ensure_ascii=False,separators=(',',':')))
        pending.setdefault(key,dict(model_id=mid,positive_queries=q,origin_refs=[]))['origin_refs'].append(dict(experiment=ref[0],target_id=ref[1],kind=c['kind'],proposal_id=c.get('proposal_id')))
    result=[]
    for mid in sorted(models):
        rows=[r for k,r in pending.items() if k[0]==mid]
        if not any(not r['positive_queries'] for r in rows):raise ValueError('Original base/blind question missing')
        rows.sort(key=lambda r:(bool(r['positive_queries']),json.dumps(r['positive_queries'],ensure_ascii=False,separators=(',',':'))))
        for row in rows:row['question_id']='Q'+str(len(result)).zfill(4);result.append(row)
    return dict(models=[dict(model_id=mid,spec=models[mid]) for mid in sorted(models)],questions=result,origin_references=len(refs),no_alphabet_class_sharing=True)
