"""Independent selected-result and prose audit; no corpus or solver helper."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ('preregistration','build_code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E750_'+name+'.json')['bindings'])
verify_bindings(load('data/metadata/E750_audit_code_freeze_v2.json')['bindings']);check_guard('E750_INTERNAL_V016_BUILD');reg=load('data/metadata/E750_preregistration.json');paper=Path('papers/component_cipher_controls/v0.16');oldpaper=Path('papers/component_cipher_controls/v0.15');old=load('results/E742/v1/claims.json');claims=load('results/E750/v1/claims.json');new=load('results/E750/v1/new_claims.json')
assert len(old)==1251 and len(new)==28 and len(claims)==1279 and claims[:1251]==old and claims[1251:]==new
assert len({c['id'] for c in claims})==1279 and [c['id'] for c in new]==['C'+str(i) for i in range(1252,1280)]
for c,s in zip(new,reg['claims']):
    assert {key:c[key] for key in s}==s and sha(c['source'])==c['source_sha256'];value=json.loads(Path(c['source']).read_text(encoding='utf8'))
    for part in c['path']:value=value[part]
    if c['operation']=='integer_string':assert isinstance(value,str) and value.isdecimal();value=int(value)
    assert type(value) is int and value==c['value']==c['expected']
preserved=0
for p in oldpaper.iterdir():
    if not p.is_file():continue
    if p.name in ('manuscript.md','claim_table.md','readiness_audited.md'):continue
    assert p.read_bytes()==(paper/p.name).read_bytes();preserved+=1
assert (oldpaper/'manuscript.md').read_bytes()==(paper/'earlier_addendum_v015.md').read_bytes() and Path('results/E742/v1/claims.json').read_bytes()==(paper/'inherited_claims_v015.json').read_bytes()
assert (paper/'claim_table.md').read_bytes().startswith((oldpaper/'claim_table.md').read_bytes())
text=(paper/'manuscript.md').read_text(encoding='utf8');displays=re.findall(r'([0-9][0-9,]*) \((C[0-9]+)\)',text);byid={c['id']:c for c in new};assert {cid for value,cid in displays}==set(byid)
for value,cid in displays:assert value==format(byid[cid]['value'],',')
assert '{{' not in text
# Scope checks against frozen source contexts, not just matching numerals.
sym=load('results/E743/v1/independent_audit.json');assert sym['whole_vocabulary_container_decoded_unused_metadata'] and sym['minimal_math_input_saved'] and sym['exact_full_presentation_group_order']=='1' and 'DEVIATION' in sym['P0']
tiny=load('results/E746/v1/independent_audit.json');assert tiny['P0']==tiny['P1']==tiny['P2']=='PASS' and tiny['cases'][-1]['keys']==0 and tiny['cases'][-1]['viable_relaxed_root']
prune=load('results/E745/v1/independent_audit.json');assert prune['status']=='SEARCH_INSUFFICIENT' and prune['P1']=='PASS' and all(v['status']=='CENSORED' and v['accepted_keys']==0 for k,v in prune['arms'].items() if k!='known')
failed=load('results/E747/v1/qualification_gate.json');assert failed['P0']=='FAIL' and failed['worker_returncode']==3221226505 and failed['root_cause_unknown']
backend=load('results/E748/v1/backend_gate.json');assert backend['unchecked_UNSAT_never_impossibility'] and backend['checked_SAT_model_and_original_word_rule_path_required'] and backend['proof_logging_on_still_blocked'] and backend['E747_runtime_gate_unchanged']
fresh=load('results/E749/v1/independent_audit.json');assert fresh['P0']==fresh['P1']=='PASS' and fresh['P2']=='FAIL' and not fresh['candidate_is_reference'] and fresh['distinct_key_count_lower_bound']==2 and fresh['exact_key_count'] is None and fresh['reference_model_extension_checked'] and fresh['all_candidate_model_clauses_checked']
selections=[load('results/'+e+'/v1/selection_receipt.json') for e in ('E735','E745','E749')];s0,s1,s2=selections;assert s0['case']==s1['excluded_case']==0 and len(s1['excluded_groups'])==1;groupids=s1['excluded_groups']+[s1['group_id'],s2['group_id']];assert len(set(groupids))==3 and s2['excluded_groups']==sorted(groupids[:2])
required=['## Plain-language explanation','source word annotations are uncertain','transductive','not an equal total-compute benchmark','Exact total solution\ncounts are NULL','same agent, not an external researcher','not constitute a matched performance comparison','not enumerated and remains NULL','No paper has been submitted or published','exact low-level cause remains unknown','recorded unused vocabulary-container decoding','No novelty claim']
for phrase in required:assert phrase.lower() in text.lower(),phrase
links=0
for md in paper.glob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
        if target.startswith(('http:','https:','mailto:','#')):continue
        assert (md.parent/target.split('#')[0]).resolve().is_file(),(md,target);links+=1
summary=load('results/E750/v1/summary.json');assert summary['new_numeric_display_instances']==len(displays) and summary['total_claims']==1279 and not summary['new_experiment'] and not summary['new_figure']
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,inherited_literal_claims=1251,new_selected_claims=28,total_claims=1279,new_display_instances_checked=len(displays),old_files_copied_byte_identical=preserved,old_claim_table_prefix_exact=True,old_definitions_and_derived_displays_unchanged=True,source_contexts_checked=True,distinct_constructed_source_groups=3,local_links_checked=links,no_corpus_or_solver_reads=True,no_new_experiment_or_figure=True,no_matched_performance_or_native_claim=True,publication_status='INTERNAL_UNSUBMITTED',fresh_whole_history_byte_audit=False)
p=Path('results/E750/v1/independent_audit.json');assert not p.exists();dump(p,out);(paper/'readiness_audited.md').write_text('Internal v0.16 selected-claim/context/preservation/local-link audit passes. Prior v0.15 unchanged. No submission/publication; novelty, redistribution rights, human responsibility and external review remain unresolved. No native decipherment.\n',encoding='utf8');print(out)
