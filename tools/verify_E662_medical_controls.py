from pathlib import Path
import sys,json,gzip,collections,random,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','output_freeze']:verify_bindings(load('data/metadata/E662_'+n+'.json')['bindings'])
check_guard('E662_FRESH_MEDICAL_CONTROL_CONSTRUCTION')
def stream(path):
    with gzip.open(path,'rt',encoding='utf8') as f:
        for l in f:yield json.loads(l)
def read(path):return list(stream(path))
p=load('data/metadata/E662_preregistration.json');out=Path('results/E662/v1/CONTROLS');source=[]
for r in stream('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz'):
    x=r['projection']
    if x['status']!='ACCEPTED':continue
    i=r['accepted_sequence_index'];assert i==len(source) and x['projected_word']==x['raw_text']
    source.append(dict(sequence_index=i,word=x['projected_word'],source_span_index=r['source_span_index'],start_byte=x['source_start_byte'],end_byte=x['source_end_byte'],window='ENGINEERING_DESIGN' if i<20000 else 'DEVELOPMENT_PROBES'))
    if len(source)==40000:break
assert len(source)==40000;design=[r['word'] for r in source[:20000]];probes=[r['word'] for r in source[20000:]]
anchor_indices=[];seen=set()
for i,w in enumerate(design):
    if w in seen:continue
    seen.add(w);anchor_indices.append(i)
    if len(anchor_indices)==16:break
anchorwords={design[i] for i in anchor_indices};designset=set(design)
for r in source:r['type_role']='ANCHOR_TYPE' if r['word'] in anchorwords else 'DESIGN_OTHER_TYPE' if r['word'] in designset else 'NEW_AFTER_DESIGN'
assert read(out/'SOURCE_WINDOWS/source_words.jsonl.gz')==source
# Check every exact source byte interval and lossless-index WORD reference.
raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();wanted={r['source_span_index']:r for r in source};sourcechecks=0
for span in stream('results/E651/v1/SOURCE/all_spans.jsonl.gz'):
    if span['index'] in wanted:
        r=wanted[span['index']];assert span['kind']=='WORD' and span['text']==r['word'] and span['start_byte']==r['start_byte'] and span['end_byte']==r['end_byte'] and raw[r['start_byte']:r['end_byte']].decode('utf8')==r['word'];sourcechecks+=1
    if span['index']>=max(wanted):break
assert sourcechecks==40000
rankings={}
for length in [2,3,4]:
    counts=collections.Counter()
    for w in design:
        for i in range(0,len(w)-length+1):counts[w[i:i+length]]+=1
    rankings[length]=[dict(value=v,count=k) for v,k in sorted(counts.items(),key=lambda x:(-x[1],x[0]))]
assert load(out/'TRUTH_ONLY/design_ngram_rankings.json')=={str(k):v for k,v in rankings.items()}
teachers=load(out/'TRUTH_ONLY/teacher_codebooks.json');worker=read(out/'WORKER_INPUT/probes.jsonl.gz');answers=read(out/'TRUTH_ONLY/probe_answers.jsonl.gz');summary=load(out/'summary.json')
assert len(teachers)==3 and len(worker)==60000==len(answers);expected_summaries=[];aliasN=0
for si,(scheme,c) in enumerate(zip(p['schemes'],teachers,strict=True)):
    cid=scheme['id'];chars=sorted({ch for w in design for ch in w});selected=[x['value'] for length in scheme['lengths'] for x in rankings[length][:8]]
    values=sorted(set(chars+selected));labels=list(range(len(values)));random.Random(scheme['seed']).shuffle(labels);bindings=sorted([[u,v] for u,v in zip(labels,values)]);key=dict(bindings);reverse={v:u for u,v in key.items()}
    expectedbook=dict(bindings=bindings,unit_inventory=list(range(len(values))),design_characters=chars,selected_composites=selected,pre_permutation_sorted_values=values,permuted_unit_labels=labels,seed=scheme['seed'],top_per_length=8,rankings={str(length):rankings[length] for length in scheme['lengths']})
    assert c['control_id']==cid and c['max_expansion']==scheme['max_expansion'] and c['codebook']==expectedbook and len(values)<=64 and c['not_recovered_or_historical']
    aliases=[dict(composite_units=[u],single_units=[reverse[ch] for ch in v],plaintext=v,distinct_native_sequences=True) for u,v in sorted(key.items()) if len(v)>1]
    assert c['alias_certificates']==aliases and c['UD']==('FALSE_EXPLICIT_ALIAS_CERTIFICATES' if aliases else 'TRUE_BY_DISTINCT_FIXED_LENGTH1')
    for a in aliases:
        assert a['composite_units']!=a['single_units'] and ''.join(key[u] for u in a['composite_units'])==a['plaintext']==''.join(key[u] for u in a['single_units'])
    aliasN+=len(aliases)
    # Independent longest-prefix match; no producer imports.
    def encode(w):
        outside=sorted({ch for ch in w if ch not in reverse})
        if outside:return None,None,outside
        units=[];offset=0
        while offset<len(w):
            possible=[v for v in reverse if w.startswith(v,offset)];longest=max(map(len,possible));best=next(v for v in possible if len(v)==longest)
            units.append(reverse[best]);offset+=len(best)
        return units,[reverse[ch] for ch in w],[]
    anchors=[dict(source_sequence_index=i,encoded_units=encode(design[i])[0],plaintext=design[i]) for i in anchor_indices]
    assert load(out/'WORKER_INPUT'/f'{cid}_anchors.json')==dict(control_id=cid,unit_inventory=list(range(len(values))),max_expansion=scheme['max_expansion'],anchors=anchors,teacher_key_omitted=True,labeled_words_are_supplied_oracle_clues=True)
    designunits=set()
    for w in design:
        units,singles,unknown=encode(w);assert not unknown and ''.join(key[u] for u in units)==w;designunits.update(units)
    statuses=collections.Counter();statustypes=collections.defaultdict(set);roles=collections.Counter();roletypes=collections.defaultdict(set);probeunits=set();nativeN=0;plainN=0;alias_tokens=0
    for offset,r in enumerate(source[20000:]):
        units,singles,unknown=encode(r['word']);status='TEACHER_UNDEFINED' if unknown else 'DEFINED';i=si*20000+offset
        assert worker[i]==dict(control_id=cid,source_sequence_index=r['sequence_index'],status=status,canonical_units=units,single_units=singles)
        assert answers[i]==dict(control_id=cid,source_sequence_index=r['sequence_index'],word=r['word'],source_span_index=r['source_span_index'],start_byte=r['start_byte'],end_byte=r['end_byte'],type_role=r['type_role'],unknown_characters=unknown,teacher_status=status)
        statuses[status]+=1;statustypes[status].add(r['word']);roles[r['type_role']]+=1;roletypes[r['type_role']].add(r['word'])
        if units is not None:
            assert ''.join(key[u] for u in units)==r['word']==''.join(key[u] for u in singles);probeunits.update(units);nativeN+=len(units);plainN+=len(r['word']);alias_tokens+=units!=singles
    expected_summaries.append(dict(control_id=cid,units=len(values),single_codes=len(chars),composite_codes=len(aliases),anchor_words=16,anchor_units=sorted({u for a in anchors for u in a['encoded_units']}),design_canonical_units=sorted(designunits),probe_canonical_units=sorted(probeunits),probe_status_tokens=dict(statuses),probe_status_types={k:len(v) for k,v in statustypes.items()},probe_type_role_tokens=dict(roles),probe_type_role_types={k:len(v) for k,v in roletypes.items()},defined_probe_native_units=nativeN,defined_probe_plain_characters=plainN,canonical_to_plain_length_ratio=None if not plainN else nativeN/plainN,different_single_surface_alias_tokens=alias_tokens,all_teacher_decodings_exact=True))
assert summary['status']=='COMPLETE' and summary['source_word_occurrences']==40000 and summary['design_occurrences']==20000 and summary['probe_occurrences']==20000 and summary['design_types']==len(designset) and summary['probe_types']==len(set(probes)) and summary['new_probe_types']==len(set(probes)-designset) and summary['anchor_indices']==anchor_indices and summary['control_summaries']==expected_summaries and summary['no_recovery_run'] and summary['whole_work_exposed_development']
dump(out/'independent_control_construction_audit.json',dict(all_complete=True,status='pass_all_source_bytes_codebooks_canonical_and_alias_controls',source_byte_intervals_verified=40000,controls=3,probe_records=60000,alias_certificates=aliasN,all_design_only_chunk_ranks_verified=True,all_worker_inputs_answer_separated=True,not_double_blind_or_hidden_holdout=True,no_producer_import=True));print(dict(controls=3,probes=60000,aliases=aliasN))

