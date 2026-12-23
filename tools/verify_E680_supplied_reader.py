"""Independent source/arc/projection/path audit; no producer reader imports."""
from pathlib import Path
from datetime import datetime,timezone
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.E680_independent_supplied import oracle,projected,independent_match
from tools.run_positional_inventory import load,dump,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','bridge_code_freeze','bridge_output_freeze','runtime_adapter_v2','source_code_freeze','source_output_freeze','evaluation_output_freeze','baseline_output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E680_'+n+'.json')['bindings'])
for tag in ['E678_SUPPLIED_READER_QUALIFICATION','E680_ALIAS_EXTENSION_QUALIFICATION','E680_SOURCE_ONLY_LATTICES','E680_FROZEN_LITERAL_ANSWER_COMPARISON','E680_BASELINE_PAIRED_COMPARISON']:check_guard(tag)
def summary(lattice):
    if any(a['output'] is None for layer in lattice['layers'] for a in layer['arcs']):return 'ABSTAIN_PARTIAL',None,None,None
    counts={'__UNKNOWN__':1};mem='__UNKNOWN__';baseline=''
    for layer in lattice['layers']:
        candidates=[a for a in layer['arcs'] if a['before']==mem];assert candidates;chosen=candidates[0];baseline+=projected(chosen['output']);mem=chosen['after'];nextc=collections.Counter()
        for arc in layer['arcs']:nextc[arc['after']]+=counts[arc['before']]
        counts=dict(nextc)
    total=sum(counts.values());same,_=independent_match(lattice,baseline);assert 0<same<=total
    return 'ALL_REACHABLE_ARCS_LITERAL','SINGLETON' if same==total else 'MULTIPLE',total,baseline
q=read('results/E678/v1/QUALIFICATION/all_cases.jsonl.gz');assert len(q)==2048;paths=0
for c in q:
    b=oracle(c['codes'],c['key']);paths+=len(b['paths']);assert len(b['paths'])==c['independent_path_count'];assert b['partial']==c['lattice']['any_reachable_unknown']
    for i,layer in enumerate(c['lattice']['layers']):assert {(a['before'],a['after'],a['output'],a['unknown_reason']) for a in layer['arcs']}=={p[i] for p in b['paths']}
    st,unique,total,baseline=summary(c['lattice']);ss=c['source_summary'];assert st==ss['status'] and unique==ss['projected_uniqueness'] and total==ss['literal_arc_paths']
    for check in c['checks']:
        n,_=independent_match(c['lattice'],check['target']);assert n==check['independent_count']==check['result']['matching_literal_paths']
key=load('results/E680/v1/BRIDGE/supplied_code_relation.json');assert key==load('results/E680/v1/SOURCE/supplied_code_relation.json') and len(key)==77
sources=read('results/E680/v1/SOURCE/all_body_line_lattices.jsonl.gz');answers=read('results/E680/v1/EVALUATION/all_target_comparisons.jsonl.gz');pairs=[p for p in read('results/E674/v1/SOURCE/source_alignment.jsonl.gz')[0]['candidate_pairs'] if p['pair_role']=='BODY_FORMAT_CORRESPONDENCE_CANDIDATE'];cipher=read('results/E673/v1/SOURCE/cipher_transcription_index.jsonl.gz')[0]['index'];answer=read('results/E673/v1/SOURCE/german_deciphered_index.jsonl.gz')[0]['index'];rawc=Path('data/raw/authentic_ciphers/LR080_delivery_v2/cipher_transcription/hop_0.body').read_bytes();rawa=Path('data/raw/authentic_ciphers/LR080_delivery_v2/german_deciphered/hop_0.body').read_bytes();assert len(sources)==len(answers)==len(pairs)==1769
counts=collections.Counter();singletons=collections.Counter();unknown=collections.Counter();fieldcount=0;arccount=0;contextfields=0;single_mismatches=[];fullyliteral_mismatches=[]
for source,evaluation,pair in zip(sources,answers,pairs,strict=True):
    line=cipher['lines'][pair['cipher_v1_line_index']];assert source['parent_pair']==evaluation['parent_pair']==pair and source['source_fields']==line['candidate_fields'];assert rawc[line['start_byte']:line['end_byte']].decode()==source['cipher_raw_utf8_text'];assert source['cipher_source_bytes']==[line['start_byte'],line['end_byte']];assert source['cipher_line_index']==line['line_index'];memories={'__UNKNOWN__'}
    for i,(field,layer) in enumerate(zip(source['source_fields'],source['lattice']['layers'],strict=True)):
        assert rawc[field['start_byte']:field['end_byte']].decode()==field['text'] and layer['position']==i and layer['code']==field['text'];fieldcount+=1;code=field['text'];expected={}
        if code not in key:unknown[code]+=1
        for state in sorted(memories):
            for vi,value in enumerate(key.get(code,[]) or [None]):
                reason=None
                if value is None:out=None;reason='UNKNOWN_CODE'
                elif value['kind']=='SPACE_OUTPUT':assert value['value']=='SPACE';out=' '
                elif value['kind']=='LETTER_OR_CHUNK':out=value['value']
                else:
                    assert value['kind']=='CONTEXT_OPERATOR' and value['value']=='REPEAT_PREVIOUS_CONSONANT'
                    if state in set('BCDFGHJKLMNPQRSTVWXYZ'):out=state
                    else:out=None;reason='UNKNOWN_OR_NONCONSONANT_CONTEXT'
                after='__UNKNOWN__' if out is None else out[-1];ek=(state,after,out,reason);expected.setdefault(ek,[])
                if value is not None:expected[ek].append(vi)
        actual={(a['before'],a['after'],a['output'],a['unknown_reason']):a['supplied_value_indices'] for a in layer['arcs']};assert expected==actual and len(actual)==len(layer['arcs']);memories={x[1] for x in expected};assert sorted(memories)==layer['states_after'];arccount+=len(actual);contextfields+=int(any(v['kind']=='CONTEXT_OPERATOR' for v in key.get(code,[])))
    assert sorted(memories)==source['lattice']['final_states'];partial=any(a['output'] is None for l in source['lattice']['layers'] for a in l['arcs']);assert partial==source['lattice']['any_reachable_unknown'];st,unique,total,baseline=summary(source['lattice']);ss=source['source_projected_summary'];assert ss['status']==st and ss['projected_uniqueness']==unique and ss['literal_arc_paths']==total
    if unique=='SINGLETON':assert ss['witness_projected_strings']==[baseline]
    elif unique=='MULTIPLE':
        assert len(ss['witness_projected_strings'])==len(set(ss['witness_projected_strings']))==2
        for candidate in ss['witness_projected_strings']:assert independent_match(source['lattice'],candidate)[0]>0
    else:assert ss['witness_projected_strings']==[]
    targetline=answer['lines'][pair['answer_v1_line_index']];assert rawa[targetline['start_byte']:targetline['end_byte']].decode()==targetline['raw_utf8_text'];target=projected(targetline['raw_utf8_text']);assert evaluation['projected_target']==target and evaluation['answer_view']=='LETTER_LITERAL_FOLD_V1';n,_=independent_match(source['lattice'],target);result=evaluation['result'];assert result['matching_literal_paths']==n
    expected_status='ABSTAIN_PARTIAL' if n is None else 'SUPPLIED_LITERAL_RELATION_COMPATIBLE' if n else 'SUPPLIED_LITERAL_RELATION_MISMATCH';assert result['status']==expected_status;counts[expected_status]+=1
    if n:
        cert=result['certificate'];assert len(cert)==len(source['lattice']['layers']);state='__UNKNOWN__';offset=0
        for layer,step in zip(source['lattice']['layers'],cert,strict=True):
            arc=layer['arcs'][step['arc_index']];assert arc['before']==state and step['position']==layer['position'];out=projected(arc['output']);assert step['projected_output']==out and step['target_interval']==[offset,offset+len(out)] and target[offset:offset+len(out)]==out;offset+=len(out);state=arc['after']
        assert offset==len(target)
    else:assert result['certificate'] is None
    if n==0:fullyliteral_mismatches.append(dict(row_index=source['row_index'],parent_pair=pair,source_projected_summary=ss,projected_target=target))
    direct=None if unique!='SINGLETON' else baseline==target;assert evaluation['source_only_singleton_equals_target']==direct and evaluation['source_projected_uniqueness']==unique
    if direct is not None:
        singletons['EXACT' if direct else 'MISMATCH']+=1
        if not direct:single_mismatches.append(dict(row_index=source['row_index'],parent_pair=pair,prediction=baseline,target=target))
saved=load('results/E680/v1/EVALUATION/summary.json');ssum=load('results/E680/v1/SOURCE/summary.json');assert saved['status_counts']==dict(counts) and saved['singleton_counts']==dict(singletons);assert ssum['unknown_source_code_counts']==dict(sorted(unknown.items())) and ssum['source_code_occurrences']==fieldcount
dump(Path('results/E680/v1/independent_audit.json'),dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),qualification_cases=2048,qualification_exhaustive_paths=paths,body_rows=1769,source_fields=fieldcount,arcs=arccount,context_source_fields=contextfields,status_counts=dict(counts),singleton_counts=dict(singletons),singletons_checked_by_all_path_count_vs_baseline_match=True,all_source_and_target_bytes_replayed=True,no_producer_reader_or_matcher_imported=True,no_rules_changed=True));dump(Path('results/E680/v1/singleton_mismatch_ledger.json'),single_mismatches);dump(Path('results/E680/v1/all_literal_mismatch_ledger.json'),fullyliteral_mismatches);print(dict(all_complete=True,statuses=dict(counts),singleton=dict(singletons),arcs=arccount))
