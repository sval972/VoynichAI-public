from pathlib import Path
import sys,json,gzip,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.composite_sign_controls import make_codebook,ngram_rankings,encode_literal,alias_certificates,first_distinct_indices,novelty_role
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E662_'+n+'.json')['bindings'])
check_guard('E662_INDEPENDENT_COMPOSITE_QUALIFICATION_AUDIT');assert load('results/E662/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete']
p=load('data/metadata/E662_preregistration.json');out=Path('results/E662/v1/CONTROLS');out.mkdir(exist_ok=False)
for name in ['WORKER_INPUT','TRUTH_ONLY','SOURCE_WINDOWS']:(out/name).mkdir()
start=time.monotonic();source=[]
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        r=json.loads(line);x=r['projection']
        if x['status']!='ACCEPTED':continue
        i=r['accepted_sequence_index'];assert i==len(source) and x['projected_word']==x['raw_text']
        source.append(dict(sequence_index=i,word=x['projected_word'],source_span_index=r['source_span_index'],start_byte=x['source_start_byte'],end_byte=x['source_end_byte'],window='ENGINEERING_DESIGN' if i<20000 else 'DEVELOPMENT_PROBES'))
        if len(source)==40000:break
assert len(source)==40000
design=[r['word'] for r in source[:20000]];probes=[r['word'] for r in source[20000:]];anchor_indices=first_distinct_indices(design,p['anchor_distinct_count']);anchorwords={design[i] for i in anchor_indices};designset=set(design)
for r in source:r['type_role']=novelty_role(r['word'],anchorwords,designset)
savegz(out/'SOURCE_WINDOWS/source_words.jsonl.gz',source)
dump(out/'TRUTH_ONLY/design_ngram_rankings.json',ngram_rankings(design,[2,3,4]))
truth=[];worker=[];answers=[];summaries=[]
for scheme in p['schemes']:
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:raise RuntimeError('CENSORED generation;no complete claim')
    cid=scheme['id'];book=make_codebook(design,scheme['lengths'],scheme['seed'],p['chunks_per_length'],p['max_units']);key=dict(book['bindings']);aliases=alias_certificates(book['bindings'])
    truth.append(dict(control_id=cid,max_expansion=scheme['max_expansion'],codebook=book,alias_certificates=aliases,UD='TRUE_BY_DISTINCT_FIXED_LENGTH1' if not aliases else 'FALSE_EXPLICIT_ALIAS_CERTIFICATES',not_recovered_or_historical=True))
    anchors=[dict(source_sequence_index=i,encoded_units=encode_literal(design[i],book['bindings'])['canonical_units'],plaintext=design[i]) for i in anchor_indices]
    dump(out/'WORKER_INPUT'/f'{cid}_anchors.json',dict(control_id=cid,unit_inventory=book['unit_inventory'],max_expansion=scheme['max_expansion'],anchors=anchors,teacher_key_omitted=True,labeled_words_are_supplied_oracle_clues=True))
    anchor_units=sorted({u for r in anchors for u in r['encoded_units']});design_units=set();probe_units=set();statuses=collections.Counter();role_tokens=collections.Counter();types_by_status=collections.defaultdict(set);roletypes=collections.defaultdict(set);canonical_total=0;char_total=0;aliases_different=0
    for word in design:
        e=encode_literal(word,book['bindings']);assert e['status']=='DEFINED';design_units.update(e['canonical_units']);assert ''.join(key[u] for u in e['canonical_units'])==word
    for r in source[20000:]:
        e=encode_literal(r['word'],book['bindings']);statuses[e['status']]+=1;types_by_status[e['status']].add(r['word']);role_tokens[r['type_role']]+=1;roletypes[r['type_role']].add(r['word'])
        worker.append(dict(control_id=cid,source_sequence_index=r['sequence_index'],status=e['status'],canonical_units=e['canonical_units'],single_units=e['single_units']))
        answers.append(dict(control_id=cid,source_sequence_index=r['sequence_index'],word=r['word'],source_span_index=r['source_span_index'],start_byte=r['start_byte'],end_byte=r['end_byte'],type_role=r['type_role'],unknown_characters=e['unknown_characters'],teacher_status=e['status']))
        if e['status']=='DEFINED':
            assert ''.join(key[u] for u in e['canonical_units'])==r['word']==''.join(key[u] for u in e['single_units'])
            probe_units.update(e['canonical_units']);canonical_total+=len(e['canonical_units']);char_total+=len(r['word']);aliases_different+=e['canonical_units']!=e['single_units']
    summaries.append(dict(control_id=cid,units=len(key),single_codes=sum(len(v)==1 for v in key.values()),composite_codes=len(aliases),anchor_words=len(anchors),anchor_units=anchor_units,design_canonical_units=sorted(design_units),probe_canonical_units=sorted(probe_units),probe_status_tokens=dict(statuses),probe_status_types={k:len(v) for k,v in types_by_status.items()},probe_type_role_tokens=dict(role_tokens),probe_type_role_types={k:len(v) for k,v in roletypes.items()},defined_probe_native_units=canonical_total,defined_probe_plain_characters=char_total,canonical_to_plain_length_ratio=None if not char_total else canonical_total/char_total,different_single_surface_alias_tokens=aliases_different,all_teacher_decodings_exact=True))
dump(out/'TRUTH_ONLY/teacher_codebooks.json',truth);savegz(out/'WORKER_INPUT/probes.jsonl.gz',worker);savegz(out/'TRUTH_ONLY/probe_answers.jsonl.gz',answers)
dump(out/'summary.json',dict(status='COMPLETE',source_word_occurrences=40000,design_occurrences=20000,probe_occurrences=20000,design_types=len(designset),probe_types=len(set(probes)),new_probe_types=len(set(probes)-designset),anchor_indices=anchor_indices,control_summaries=summaries,no_recovery_run=True,whole_work_exposed_development=True,seconds=time.monotonic()-start))
assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
print(dict(controls=3,source_words=40000,new_probe_types=len(set(probes)-designset)))

