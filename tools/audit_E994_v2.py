from pathlib import Path
import sys,json,re,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E994_io_v2 as io
io.permit();io.guard('OP_E994_build_v1');reg=io.read(io.REG);paper=io.local(io.PAPER);oldpaper=io.local(io.OLDPAPER);old=io.read('results/E750/v1/claims.json');claims=io.read(io.BASE+'/claims.json');new=io.read(io.BASE+'/new_claims.json');assert len(old)==1279 and len(new)==34 and len(claims)==1313 and claims[:1279]==old and claims[1279:]==new
assert [c['id']for c in new]==['C'+str(i)for i in range(1280,1314)]and len({c['id']for c in claims})==1313
for c,s in zip(new,reg['claims']):
 assert {k:c[k]for k in s}==s and c['source_sha256']==io.sha(s['source']);value=json.loads(io.local(s['source']).read_bytes())
 for part in s['path']:
  if isinstance(value,list):assert type(part)is int and 0<=part<len(value)
  else:assert type(value)is dict and type(part)is str and part in value
  value=value[part]
 assert type(value)is int and value==s['expected']==c['value']
preserved=0
for p in oldpaper.iterdir():
 if not p.is_file()or p.name in ['manuscript.md','claim_table.md','readiness_audited.md']:continue
 assert p.read_bytes()==(paper/p.name).read_bytes();preserved+=1
assert (paper/'earlier_addendum_v016.md').read_bytes()==(oldpaper/'manuscript.md').read_bytes()and (paper/'inherited_claims_v016.json').read_bytes()==io.local('results/E750/v1/claims.json').read_bytes()and(paper/'claim_table.md').read_bytes().startswith((oldpaper/'claim_table.md').read_bytes())
text=(paper/'manuscript.md').read_text(encoding='utf8');matches=re.findall(r'([0-9][0-9,]*) \((C[0-9]+)\)',text);byid={c['id']:c for c in new};assert {cid for _,cid in matches}==set(byid)
for number,cid in matches:assert number==format(byid[cid]['value'],',')
assert '{{'not in text and '}}'not in text
pair=io.read('results/E984/v1/independent_audit.json');assert pair['prediction_pass']is False and pair['projection']['optimal_path_count_cap2']==2
partial=io.read('data/metadata/E988_process_partial.json');assert partial['P0']=='PARTIAL_PRE_SOURCE_FREEZE_ARCHIVED_SYNTAX'and partial['prediction_pass']is None and partial['precreated_final_config_EXISTS']and all(not io.local(p).exists()for p in partial['original_missing_paths'])
core=io.read('results/E989/v1/independent_audit.json');assert core['complete_coordinate_bytes_compared_identical']is True and core['projection']['certificate']['optimal_path_count_cap2']==2
ref=io.read('results/E990/v1/independent_audit.json');assert ref['prediction_pass']is False and ref['projection']['TEI_ref_count']==1 and ref['projection']['refs'][0]['under_sourceDesc']is False
cost=io.read('results/E991/v1/independent_audit.json');endpoint=io.read('results/E992/v1/independent_audit.json');bounds=io.read('results/E993/v1/independent_audit.json');assert cost['prediction_pass']is True and endpoint['prediction_pass']is False and bounds['prediction_pass']is True
assert 'False' in io.read('data/metadata/E991_preregistration.json')['primary_prediction']and 'deduced' in io.read('data/metadata/E992_preregistration.json')['primary_prediction']
for a in [cost,endpoint,bounds]:assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['complete_numeric_ledger_bytes_identical']is True
assert endpoint['projection']['cost_compatibility_prediction']is True and bounds['projection']['no_new_actual_edit_distance_computation']is True
for scope in ['E992','E993']:assert io.read('data/metadata/'+scope+'_E991_invariant_check.json')['status']=='PASS'
contexts=dict(original_path_count_saturated_not_exact=True,original_freeze_partial_absences_present_config_preserved=True,universal_coordinates_not_reopened=True,handbook_reference_outside_sourceDesc_not_image_lead=True,negative_cost_forecast_wrong=True,endpoint_negative_forecast_prior_derived=True,count_bound_plus_ordered_upper_bound_not_order_irrelevance=True,existing_source_and_cost_invariants_unchanged=True)
# These prose checks guard omissions; they do not prove semantic interpretation.
for phrase in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','not a confidence level','not automatically a count of ambiguous','UNSCORED','not independent new confirmation','does not show word order irrelevant','not external researchers','No paper has been submitted or published','not\na fresh full historical payload byte audit','Main native validation/test text stays closed','No native source, model, feature, anchor or corpus was admitted']:
 assert ' '.join(phrase.lower().split())in' '.join(text.lower().split()),phrase
links=0
for md in paper.glob('*.md'):
 for target in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
  if target.startswith(('http:','https:','mailto:','#')):continue
  path=(md.parent/target.split('#')[0]).resolve();assert path.is_relative_to(R)and path.is_file(),str(path);links+=1
summary=io.read(io.BASE+'/build_summary.json');assert summary['total_claims']==1313 and summary['new_display_instances']==len(matches)and not summary['new_experiment']and not summary['new_figure']and not summary['new_corpus_or_coordinate_reads']
io.local(io.PAPER+'/readiness_audited.md').open('xb').write(b'Internal v0.17selected-claim/context/preservation/local-link audit passes. Prior v0.16unchanged. No new experiment, source payload, corpus or private-coordinate read. Unsubmitted/unpublished; novelty, rights, human responsibility and external review unresolved. No native decipherment.\n')
paths={p.relative_to(R).as_posix()for p in paper.iterdir()if p.is_file()}|{io.BASE+'/'+name for name in ['claims.json','new_claims.json','ledger_bound_before_prose.json','build_summary.json']}
io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',P1='PASS_SELECTED_CLAIMS_CONTEXT_PRESERVATION_LINKS',prediction_pass=None,all_complete=True,audit_edition=2,original_failed_audit_preserved=True,shared_planned_final_and_readiness_produced_only_by_v2=True,inherited_claims=1279,new_claims=34,total_claims=1313,new_display_instances_checked=len(matches),old_files_copied_byte_identical=preserved,old_claim_table_prefix_exact=True,source_contexts=contexts,local_links_checked=links,no_new_experiment_or_figure=True,no_corpus_source_payload_or_coordinate_reads=True,all_owned_children_ended=True,same_agent_not_external_scholarly_review=True,pid=os.getpid(),parent_pid=os.getppid(),bindings={p:io.sha(p)for p in sorted(paths)}))
print('E994 separate selected-source/context/preservation/link audit PASS; internal unpublished manuscript only.')
