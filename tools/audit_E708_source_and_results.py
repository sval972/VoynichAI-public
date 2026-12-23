from pathlib import Path
from collections import Counter
from html import unescape
import sys,gzip,json,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E708_direct_placement_oracle import placements_and_maps
from tools.E707_full_key_oracle import normalize
for p in Path('data/metadata').glob('E708*.json'):
    cfgpart=load(p)
    if 'bindings' in cfgpart:verify_bindings(cfgpart['bindings'])
for tag in ['E708_PARTIAL_MAP_CONSENSUS_QUALIFICATION','E708_INDEPENDENT_QUALIFICATION_AND_PLACEMENTS','E708_CONSTRUCTED_LABEL_INPUTS','E708_CONSTRUCTED_LABEL_INFERENCE','E708_LABEL_TRANSFER_EVALUATION']:check_guard(tag)
def readgz(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
root=Path('results/E708/v1');design=load(root/'DESIGN/frozen_books.json');alphabet=design['alphabet'];assert alphabet==load('results/E702/v1/DESIGN/private_codebooks.json')['alphabet'] and len(alphabet)==36
rng=random.Random(708)
for i,b in enumerate(design['books']):
    opaque=['B'+str(i)+'_U'+str(j).zfill(2) for j in range(36)];rng.shuffle(opaque);order=list(range(4));rng.shuffle(order);assert b['letter_to_unit']==dict(zip(alphabet,opaque,strict=True)) and b['row_order_permutation']==order
truths={t['group_start']:t for t in readgz(root/'INPUT/truth_only.jsonl.gz')};assert set(truths)=={280000,300000};wanted={i for s in truths for i in range(s,s+124)};source={}
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        if i in wanted:source[i]=json.loads(line)
        if i==max(wanted):break
assert set(source)==wanted;raw=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();bybook={b['start']:b for b in design['books']};shift={c:alphabet[(i+1)%len(alphabet)] for i,c in enumerate(alphabet)}
for start,t in truths.items():
    assert t['source_records']==[source[i] for i in range(start,start+124)] and t['ready'] and not t['unseen_characters'];words=[]
    for i,r in enumerate(t['source_records']):
        p=r['projection'];assert r['accepted_sequence_index']==start+i;w=raw[p['source_start_byte']:p['source_end_byte']].decode('utf8');assert w==p['raw_text']==p['projected_word'];words.append(w)
    eligible=[]
    for i,w in enumerate(words[:100]):
        if len(w)>=4 and w not in [words[j] for j in eligible]:eligible.append(i)
    assert t['selected_offsets']==eligible[:4] and t['selected_words']==[words[i] for i in eligible[:4]] and t['probe_words']==words[100:] and t['probe_text']==''.join(words[100:])
requests=readgz(root/'INPUT/requests.jsonl.gz');outcomes=load(root/'EVALUATION/all_query_outcomes.json');assert len(requests)==len(outcomes)==24;expected_errors=[];aggregates={};pair_maps={};combinations=0;value_tests=0
for q,o in zip(requests,outcomes,strict=True):
    assert q['query_id']==o['query_id'] and q['status']=='READY';t=truths[q['group_start']];b=bybook[q['group_start']];labels=t['selected_words'];literal=b['letter_to_unit'];order=b['row_order_permutation'];inv={u:c for c,u in literal.items()}
    expected_rows=[dict(id='R'+str(j),units=[literal[c] for c in labels[i]]) for j,i in enumerate(order)];assert q['request']['rows']==expected_rows and not q['request']['distinct_rows'] and q['request']['alphabet']==alphabet
    for i,c in enumerate(q['request']['clues']):
        word=labels[i] if q['identity_arm']=='TRUE_WORDS' else ''.join(shift[x] for x in labels[i]);assert c['forms']==[word] and c['id']=='C'+str(i)
        assert c['allowed_placements']==([dict(row_id='R'+str(order.index(i)),start=0)] if q['association']=='ORACLE_ROW_START' else None)
    assert len(q['request']['clues'])==q['K'];expected_units=[literal[c] for c in t['probe_text']];assert q['probe_units']==expected_units and q['observed_scope']==sorted(set(expected_units)|{u for r in expected_rows for u in r['units']})
    with gzip.open(root/'PREDICTIONS'/(q['query_id']+'.json.gz'),'rt',encoding='utf8') as f:p=json.load(f)
    r=p['result'];expected,n=placements_and_maps(q['request']);combinations+=n
    assert r['status']=='COMPLETE' and not r['frontier'] and normalize(r)==expected and r['found_partial_maps']==len(expected)==1 and r['found_assignment_count']==sum(len(v) for v in expected.values())
    maps=[dict(k) for k in expected];pair_maps[(q['group_start'],q['K'],q['identity_arm'],q['association'])]=set(expected)
    teacher=sum(all(inv[u]==v for u,v in m.items()) for m in maps);rotated=sum(all(shift[inv[u]]==v for u,v in m.items()) for m in maps)
    assert o['teacher_compatible_maps']==teacher and o['rotated_compatible_maps']==rotated
    assert (teacher,rotated)==((1,0) if q['identity_arm']=='TRUE_WORDS' else (0,1))
    assert p['forecast_status']=='COMPLETE_EXPLICIT_CONSENSUS';positions=p['forecast']['positions'];assert len(positions)==len(t['probe_text']);correct=wrong=abstain=0;origins=[]
    for s in t['source_records'][100:]:
        z=s['projection'];offset=z['source_start_byte']
        for ch in z['projected_word']:
            end=offset+len(ch.encode('utf8'));origins.append(dict(source_span_index=s['source_span_index'],start_byte=offset,end_byte=end));assert raw[offset:end].decode('utf8')==ch;offset=end
        assert offset==z['source_end_byte']
    for i,(u,ch,position,origin) in enumerate(zip(expected_units,t['probe_text'],positions,origins,strict=True)):
        # Existence of a completion with u=c: all fixed equations hold and enough
        # alphabet values remain for the still-free observed units.
        possible=[]
        for candidate in alphabet:
            for m in maps:
                v=dict(m)
                if u in v and v[u]!=candidate:continue
                v[u]=candidate;value_tests+=1
                if len(set(v.values()))==len(v) and len(q['observed_scope'])-len(v)<=len(alphabet)-len(v):possible.append(candidate);break
        possible=sorted(set(possible));explicit=all(u in m for m in maps);emit=possible[0] if explicit and len(possible)==1 else None
        expected_position=dict(position=i,unit=u,possible_values=possible,explicit_in_every_partial_map=explicit,emitted_character=emit,status='EMIT' if emit is not None else 'ABSTAIN_MISSING_OR_CONFLICTING',conditional_unique_uncovered=len(possible)==1 and not explicit);assert position==expected_position
        result='ABSTAIN' if emit is None else ('CORRECT' if emit==ch else 'WRONG');correct+=result=='CORRECT';wrong+=result=='WRONG';abstain+=result=='ABSTAIN'
        if result!='CORRECT':expected_errors.append(dict(query_id=q['query_id'],position=i,unit=u,expected_character=ch,emitted_character=emit,outcome=result,origin=origin))
    assert (o['correct_emissions'],o['wrong_emissions'],o['abstentions'],o['total_positions'])==(correct,wrong,abstain,len(positions));assert o['fully_correct_stream']==(correct==len(positions));assert o['mapped_unit_counts']==[len(m) for m in maps]
    key=(q['K'],q['association'],q['identity_arm']);aggregates.setdefault(key,Counter()).update(dict(queries=1,correct_emissions=correct,wrong_emissions=wrong,abstentions=abstain,total_positions=len(positions)))
for s in truths:
    for K in [1,2,4]:
        for arm in ['TRUE_WORDS','COHERENT_SHIFT']:assert pair_maps[(s,K,arm,'ORACLE_ROW_START')]==pair_maps[(s,K,arm,'UNKNOWN_ROW_OFFSET')]
assert readgz(root/'EVALUATION/all_errors_and_abstentions.jsonl.gz')==expected_errors and len(expected_errors)==1892
assert load(root/'EVALUATION/per_condition_aggregates.json')==[dict(K=k[0],association=k[1],identity_arm=k[2],**dict(v)) for k,v in sorted(aggregates.items())]
summary=load(root/'EVALUATION/summary.json');assert (summary['queries'],summary['complete_searches'],summary['censored_searches'],summary['fully_correct_streams'],summary['all_queries_single_partial_map'],summary['teacher_compatible_true_queries'],summary['rotated_compatible_shift_queries'])==(24,24,0,0,24,12,12)
phase=load(root/'PREDICTIONS/phase_receipt.json');assert len(phase['completed_queries'])==24 and phase['unrun_queries']==[] and phase['compressed_prediction_bytes']==sum(p.stat().st_size for p in (root/'PREDICTIONS').glob('*.json.gz')) and not phase['truth_json_parsed'] and not phase['codebook_loaded_by_inference']
out=root/'AUDIT';out.mkdir(parents=True,exist_ok=False);dump(out/'summary.json',dict(all_complete=True,source_word_records=248,selected_label_words=8,probe_word_occurrences=48,unique_probe_positions=sum(len(t['probe_text']) for t in truths.values()),queries=24,complete_searches=24,independent_placement_combinations=combinations,completion_value_tests=value_tests,error_or_abstention_rows=1892,paired_location_map_sets_identical=12,all_raw_offsets_forecasts_metrics_and_clues_verified=True,no_native_or_semantic_claim=True));print(load(out/'summary.json'))
