from pathlib import Path
import sys,json,gzip,hashlib,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.research_checkpoint_helpers import check_guard
root=Path.cwd();start=time.perf_counter()
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def gz(p):
    with gzip.open(root/p,'rt',encoding='utf-8') as f:return [json.loads(line) for line in f]
def sha(p):
    with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E371_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
amend=read('data/metadata/E371_auditor_newline_amendment.json')
for p,h in amend['bindings'].items():assert sha(p)==h,p
failed=read('logs/storage_resume_2026_10_03/E371_documented_role_graph_independent_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason']
assert not (root/'results/E371/v1/independent_validation.json').exists()
check_guard('E371_documented_role_graph_producer_v1');fixtures=read('results/E371/v1/fixtures.json');assert fixtures['scientific_tests']==13 and fixtures['scoped_seal_tests']==7 and fixtures['failures']==fixtures['errors']==0
assert fixtures['scientific_source_sha256']==sha('tests/test_E371_documented_roles.py') and fixtures['scoped_source_sha256']==sha('tests/test_research_checkpoint_scoped_v3.py') and fixtures['scoped_fixture_sha256']==sha(fixtures['scoped_fixture_path'])
fixture_bytes=(root/fixtures['scoped_fixture_path']).read_bytes()
assert fixture_bytes in (b'preserved source\n',b'preserved source\r\n')
fixture_newline='CRLF' if fixture_bytes.endswith(b'\r\n') else 'LF'
policy=read('experiments/E371_documented_role_policy.json');mapping={}
for key,role in [('illustration_associated_format_types','ILLUSTRATION'),('neutral_short_types','NEUTRAL_SHORT'),('extraneous_types','EXTRANEOUS'),('selected_prose_types','PROSE')]:
    for t in policy[key]:assert t not in mapping;mapping[t]=role
assert set(t for t in mapping if t.startswith('L'))==set(read('results/E369/v1/documentary_findings.json')['documented_label_codes'])
rows=gz(reg['TRAIN_ledger']);pairs=gz(reg['paired_ledger']);split=read('data/metadata/folio_split.json')
def quality(r):
    assert r['split']=='train' and split[r['folio_group']]['split']=='train'
    return r['strict_tokens'] is not None and len(r['strict_tokens'])>0 and len(r['flags'])==0 and not r['invalid_locus'] and not(set(r['boundaries'])-{'certain'})
cohorts={s:[r for r in rows if r['source_id']==s] for s in ('ZL','IT')};cohorts['PAIR']=[p['ZL']['row'] for p in pairs if p['corroborated']]
roles=('ILLUSTRATION','PROSE','NEUTRAL_SHORT','EXTRANEOUS');summaries={};total_nodes=total_entries=0;eligibility={r['group']:r['eligible_train'] for r in read('results/E329/v1/group_eligibility.json')}
for s,rs in cohorts.items():
    by={};qs=[]
    for r in rs:
        if not quality(r):continue
        qs.append(r);role=mapping.get(r['locus_type'],'OTHER');assert not r['locus_type'].startswith('L') or r['locus_type'] in mapping
        if role=='OTHER':continue
        for i,t in enumerate(r['strict_tokens']):by.setdefault(t,[]).append(dict(source_id=s,token=t,locus_id=r['locus_id'],token_index=i,role=role,locus_type=r['locus_type'],locator=r['locator'],page=r['page'],physical_group=r['folio_group'],complete_single_illustration=role=='ILLUSTRATION' and len(r['strict_tokens'])==1))
    expected=[]
    for t,es in sorted(by.items()):
        support={role:dict(occurrences=sum(e['role']==role for e in es),groups=sorted({e['physical_group'] for e in es if e['role']==role}),original_types=dict(sorted(collections.Counter(e['locus_type'] for e in es if e['role']==role).items()))) for role in roles}
        ig=support['ILLUSTRATION']['groups'];pg=support['PROSE']['groups'];joint=sorted(set(ig)|set(pg));candidate=len(ig)>=policy['candidate_min_illustration_groups'] and len(pg)>=policy['candidate_min_prose_groups'] and len(joint)>=policy['candidate_min_total_groups']
        expected.append(dict(token=t,role_support=support,illustration_prose_groups=joint,cross_illustration_prose=bool(ig and pg),candidate=candidate,complete_single_illustration_occurrences=sum(e['complete_single_illustration'] for e in es),incidence=es))
    assert expected==gz('results/E371/v1/'+s+'_all_surface_nodes.jsonl.gz');total_nodes+=len(expected);total_entries+=sum(len(n['incidence']) for n in expected)
    ranked=sorted([n for n in expected if n['candidate']],key=lambda n:(-min(len(n['role_support']['ILLUSTRATION']['groups']),len(n['role_support']['PROSE']['groups'])),-len(n['illustration_prose_groups']),len(n['token']),n['token']))
    er=[dict(rank=i+1,**{k:v for k,v in n.items() if k!='incidence'},E329_eligible_groups=[g for g in n['illustration_prose_groups'] if eligibility.get(g,False)]) for i,n in enumerate(ranked)];assert er==read('results/E371/v1/'+s+'_candidate_rank.json')
    single=[n for n in ranked if n['complete_single_illustration_occurrences']>0]
    summaries[s]=dict(rows=len(rs),qualified_rows=len(qs),qualified_original_types=dict(sorted(collections.Counter(r['locus_type'] for r in qs).items())),qualified_role_loci={role:sum(mapping.get(r['locus_type'],'OTHER')==role for r in qs) for role in roles+('OTHER',)},role_occurrences={role:sum(n['role_support'][role]['occurrences'] for n in expected) for role in roles},all_surface_types=len(expected),cross_illustration_prose_types=sum(n['cross_illustration_prose'] for n in expected),candidate_types=len(ranked),candidate_complete_single_illustration_types=len(single),candidate_single_spanning_multiple_illustration_types=sum(len(n['role_support']['ILLUSTRATION']['original_types'])>=2 for n in single))
assert read('results/E371/v1/summary.json')==dict(cohorts=summaries,reused_exact_E368_pairing=True,outcome_informed_corrective_role_view=True,old_E368_results_unchanged=True,no_semantic_or_intrinsic_unit_identity=True)
pred=dict(G1='PASS',G2='PASS' if summaries['PAIR']['candidate_complete_single_illustration_types']>=1 else 'FAIL',G3='PASS' if summaries['PAIR']['candidate_single_spanning_multiple_illustration_types']>=1 else 'FAIL');old=read('results/E371/v1/predictions.json');assert old['G1']=='PENDING_INDEPENDENT' and all(old[k]==v for k,v in pred.items() if k!='G1')
elapsed=time.perf_counter()-start;assert elapsed<=reg['math_seconds_cap'];v=dict(status='pass',all_graph_nodes=total_nodes,all_incidence_entries=total_entries,final_predictions=pred,seconds=elapsed,frozen_documented_policy_replayed=True,reused_audited_pairing_not_new_transcription=True,no_production_graph_import=True,all_sources_unchanged=True,no_independent_image_or_semantic_identity=True,auditor_version='v2_synthetic_fixture_newline_only',synthetic_fixture_newline=fixture_newline,original_auditor_failed_before_graph_checks=True,fixture_bytes_not_rewritten=True,no_native_or_image_normalization=True)
(root/'results/E371/v1/independent_validation.json').write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8');print(v)
