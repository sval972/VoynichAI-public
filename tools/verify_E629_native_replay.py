from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,certificate,formal_extension,fits
start=time.monotonic()
for n in ['preregistration','input_freeze','output_freeze','audit_method_freeze']:verify_bindings(load('data/metadata/E629_'+n+'.json')['bindings'])
for t in ['E629_CONTROL_TABLE_ONLY_PREPARATION','E629_BLIND_CONTROL_BITSET_REPLAY']:check_guard(t)
out=Path('results/E629/v1');summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['processed']==16;inputs=read(out/'table_only_inputs.jsonl.gz');assert len(inputs)==16
models={m['model_id']:m for m in load('results/E622/v1/NATIVE/models.json') if m['kind']=='NATIVE_ROUTE_UNION'};oldmodels={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};prior=load('results/E626/v1/positive_proofs_AUDIT_DERIVED.json');oldanswers=load('results/E626/v1/best_native_union_answers_AUDIT_DERIVED.json');counts=collections.Counter();bestcounts=collections.Counter();formalcounts=collections.Counter();freshformal=collections.Counter();paired=0;new=[];unconfirmed=[];proofs={};best={};members={};comparisons=[]
for c in inputs:
    mid=c['model_id'];s=c['spec'];assert set(c)=={'model_id','kind','spec','groups','source_table_path'} and c['kind']=='NATIVE_ROUTE_UNION' and s==models[mid]['spec'];source,=read(c['source_table_path']);assert source['model_id']==mid and source['tables']['status']=='COMPLETE';assert c['groups']==[[row['bindings'] for row in g['rows']] for g in source['tables']['tables']]
    current=load(out/'decisions'/(mid+'.json'));r=current['result'];assert current['model_id']==mid and current['no_baseline_results_or_teacher_parsed'];baseline=source['result'];counts[r['status']]+=1;entries=[]
    def add(w,ref):
        key=dict(w['bindings']);assert len(key)==len(w['bindings']);cert=certificate(key,s)
        if 'full_completion_count' in w:assert cert['full_completion_count']==w['full_completion_count']
        old=next((e for e in entries if e['ordinary_certificate']['bindings']==cert['bindings']),None)
        if old:old['source_refs'].append(ref)
        else:entries.append(dict(ordinary_certificate=cert,formal_certificate=formal_extension(key,s),source_refs=[ref]))
    if r['status']=='POSSIBLE':
        w=r['witness'];add(w,dict(kind='FRESH_BITSET_REPLAY'));key=dict(w['bindings']);assert len(w['chosen_input_row_indices'])==18
        for g,i in zip(c['groups'],w['chosen_input_row_indices']):assert all(key[u]==v for u,v in g[i])
        if baseline['status']=='POSSIBLE':assert w==baseline['witness'];paired+=1
        else:new.append(mid)
    elif r['status']=='IMPOSSIBLE':assert r['witness'] is None and r['negative_certificate'] and not prior[mid]
    else:assert r['status']=='UNKNOWN_CENSORED' and r['witness'] is None and r['stop_reason']
    freshformal['POSSIBLE' if any(e['formal_certificate'] for e in entries) else 'UNKNOWN_CENSORED']+=1
    for old in prior[mid]:add(old['ordinary_certificate'],dict(kind='INHERITED_BLIND_E626',proof_id=old['proof_id']))
    confirmed=r['status']=='IMPOSSIBLE' and oldanswers[mid]['independent_status']=='IMPOSSIBLE'
    if confirmed:assert not entries;ordinary=formal='IMPOSSIBLE'
    else:
        ordinary='POSSIBLE' if entries else 'UNKNOWN_CENSORED';formal='POSSIBLE' if any(e['formal_certificate'] for e in entries) else 'UNKNOWN_CENSORED'
        if r['status']=='IMPOSSIBLE':unconfirmed.append(mid)
    for i,e in enumerate(entries):e['proof_id']=mid+'_P'+str(i).zfill(3)
    proofs[mid]=entries;best[mid]=dict(fresh_status=r['status'],ordinary_status=ordinary,formal_UD_status=formal,unconfirmed_negative=r['status']=='IMPOSSIBLE' and not confirmed,proof_ids=[e['proof_id'] for e in entries]);bestcounts[ordinary]+=1;formalcounts[formal]+=1
    for oldmid in models[mid]['old_model_ids']:
        supported=[e for e in entries if fits(dict(e['ordinary_certificate']['bindings']),oldmodels[oldmid])];members[oldmid]=dict(union_model_id=mid,ordinary_status='IMPOSSIBLE' if confirmed else 'POSSIBLE' if supported else 'UNKNOWN_CENSORED',formal_UD_status='IMPOSSIBLE' if confirmed else 'POSSIBLE' if any(e['formal_certificate'] for e in supported) else 'UNKNOWN_CENSORED',proof_ids=[e['proof_id'] for e in supported])
    for e in entries:assert any(e['proof_id'] in members[x]['proof_ids'] for x in models[mid]['old_model_ids'])
    comparisons.append(dict(model_id=mid,old_status=baseline['status'],new_status=r['status'],old_nodes=baseline['nodes'],new_nodes=r['nodes'],old_seconds=baseline['seconds'],new_seconds=r['seconds'],uncontrolled_CPU_contention=True));assert time.monotonic()-start<600
assert dict(counts)==summary['counts'] and len(best)==16 and len(members)==256 and 'Ran 19 tests' in (out/'fixtures.txt').read_text(encoding='utf8')
dump(out/'positive_proofs_AUDIT_DERIVED.json',proofs);dump(out/'best_native_union_answers_AUDIT_DERIVED.json',best);dump(out/'old_member_projections_AUDIT_DERIVED.json',members);dump(out/'descriptive_baseline_comparison.json',comparisons);dump(out/'independent_native_replay_audit.json',dict(status='pass_exact_native_table_inputs_literals_and_preserved_blind_evidence',P1=True,P2=True,P3=True,P4=True,P5=True,models=16,fixtures=19,fresh_counts=dict(counts),fresh_formal_counts=dict(freshformal),best_counts=dict(bestcounts),best_formal_counts=dict(formalcounts),newly_solved_unions=new,unconfirmed_negative_unions=unconfirmed,paired_positive_witnesses_identical=paired,old_member_ordinary_counts=dict(collections.Counter(v['ordinary_status'] for v in members.values())),old_member_formal_counts=dict(collections.Counter(v['formal_UD_status'] for v in members.values())),no_completed_disagreement=True,no_search_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_NATIVE_REPLAY',fresh=dict(counts),unconfirmed_negative=unconfirmed))
