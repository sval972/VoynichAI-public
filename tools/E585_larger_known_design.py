"""Prospective sixteen-word, fixed-dictionary evidence ladder."""
import itertools
from src.statistics.known_word_structure import structure

def suffix_codebook_32():
    leaves=['']
    while len(leaves)<31:
        chosen=min(leaves,key=lambda s:(len(s),s));leaves.remove(chosen);leaves.extend([chosen+'0',chosen+'1'])
    return [p[::-1] for p in ['0']+['1'+s for s in sorted(leaves)]]

def build(rows,seed_word,expected_prefix_indices=None):
    selected=structure(rows,3,seed_word,target_words=16,active_cap=32)
    if selected['selection_status']!='READY':raise ValueError('Registered sixteen-word connected sample unavailable; no fallback')
    chosen=selected['selected_rows'];labels=selected['active_units']
    if expected_prefix_indices is not None and [r['index'] for r in chosen[:4]]!=expected_prefix_indices:raise ValueError('Frozen four-word prefix mismatch')
    if any(''.join(r['units'])!=r['literal_word'] for r in chosen):raise ValueError('Literal groups must preserve source')
    words=[[labels.index(u) for u in r['units']] for r in chosen];domain=[''.join(v) for n in range(1,9) for v in itertools.product('01',repeat=n)];ambiguous=['0','01','1']+[v for v in domain if v not in ['0','01','1']][:29];codebooks=[('SUFFIX',suffix_codebook_32()),('AMBIGUOUS',ambiguous)];models=[];truth=[]
    for level in [4,8,16]:
        for name,values in codebooks:
            key=dict(enumerate(values));images=[''.join(key[u] for u in word) for word in words];rawtypes=sorted(set(images[:level]));observations=rawtypes+rawtypes[:1];model_name=name+'_n'+str(level).zfill(2);models.append(dict(model_name=model_name,encoder=name,level=level,is_negative=False,plaintext_words=words,observed_occurrences=observations,unit_inventory=list(range(32)),atom_alphabet=['0','1'],max_codeword_length=8));truth.append(dict(model_name=model_name,actual_key=[[u,key[u]] for u in range(32)],all_word_images=images,generating_word_indices_by_raw={raw:[i for i,value in enumerate(images[:level]) if value==raw] for raw in rawtypes},actual_code_compatible_word_indices_by_raw={raw:[i for i,value in enumerate(images) if value==raw] for raw in rawtypes}))
    for original in [m for m in models if m['level']==16]:
        negative=dict(original);negative['model_name']=original['model_name']+'_ONE_ATOM_NEGATIVE';negative['is_negative']=True;raws=sorted(set(original['observed_occurrences'])|{'0'});negative['observed_occurrences']=raws+raws[:1];models.append(negative)
    queries=[]
    def add(model,kind,constraints,indices=None):queries.append(dict(query_id=len(queries),model_name=model['model_name'],kind=kind,constraints=[[list(w),raw] for w,raw in constraints],indices=indices))
    for model in models:
        if model['is_negative']:continue
        words_sorted=sorted(set(map(tuple,model['plaintext_words'])));raws=sorted(set(model['observed_occurrences']));add(model,'BASE',[])
        for ri,raw in enumerate(raws):
            for wi,w in enumerate(words_sorted):add(model,'MARGINAL',[(w,raw)],[ri,wi])
    for model in models:
        if model['is_negative']:add(model,'NEGATIVE_BASE',[])
    for model in models:
        if model['is_negative'] or model['level']!=16:continue
        words_sorted=sorted(set(map(tuple,model['plaintext_words'])));raws=sorted(set(model['observed_occurrences']))
        for kind,pair in [('DIFFERENT_TYPES',raws[:2]),('REPEATED_TYPE',[raws[0],raws[0]])]:
            if len(pair)!=2:continue
            for i,j in itertools.product(range(16),repeat=2):add(model,kind,[(words_sorted[i],pair[0]),(words_sorted[j],pair[1])],[i,j])
    return dict(models=models,queries=queries,audit_truth=truth,selection=chosen,unit_labels=labels,unit_words=words,synthetic_unused_slots=list(range(len(labels),32)),fixed_domain_size=510,maximum_registered_queries=1928,no_sentence_or_translation_claim=True)
