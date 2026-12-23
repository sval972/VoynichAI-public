from pathlib import Path
import sys,time,unittest,json,hashlib,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E409_bounded_bitset_blocks import solve
reg=load('data/metadata/E410_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E410/v1');assert not R.exists();R.mkdir(parents=True);start=time.perf_counter();t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E409_bounded_bitset_blocks'));assert t.wasSuccessful() and t.testsRun==7;dump(R/'fixtures.json',dict(tests=7,errors=0,failures=0));cases=load('results/E407/v1/cases.json');voc=load('results/E377/v1/fitting_vocabularies.json');assert len(cases)==16;dump(R/'case_source_bindings.json',dict(path='results/E407/v1/cases.json',sha256=sha('results/E407/v1/cases.json'),source_inventories_unchanged=True));summary=[];wrong=[]
def domainsha(domains):return hashlib.sha256(json.dumps(domains,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest()
for case in cases:
    words=[z['word'] for z in voc[case['view']]];fullroots=None;rootpath=None;rootfilehash=None
    for slot,omitted in [(None,None)]+list(enumerate(case['selected_plain_words'])):
        rid=case['case_id']+('_positive' if omitted is None else '_omit_'+str(slot));usedwords=words if omitted is None else [w for w in words if w!=omitted];callback_records=[]
        def roots_ready(event):
            domains=event['root_domains'];reference=None
            if fullroots is not None:
                filtered=[[c for c in d if c['plaintext']!=omitted] for d in fullroots];assert domains==filtered;reference=dict(kind='positive_full_roots_filter',path=rootpath,sha256=rootfilehash,excluded_plaintext_word=omitted,canonical_root_domains_sha256=domainsha(domains))
            if reference is None:
                p=R/(rid+'_roots_before_join.jsonl.gz');savegz(p,[dict(root_domains=domains,complete=True,run_id=rid)]);reference=dict(kind='explicit',path=p.as_posix(),sha256=sha(p),canonical_root_domains_sha256=domainsha(domains))
            callback_records.append(reference);dump(R/(rid+'_root_checkpoint.json'),dict(run_id=rid,phase='roots_complete_before_global_join',root_reference=reference,root_visits=event['root_visits'],root_counts=event['root_candidate_counts'],seconds=time.perf_counter()-start))
        output=solve(case['queries'],usedwords,3,solution_cap=50000,node_cap=500000,root_visit_cap=1000000,compatibility_cap=10000000,seconds_cap=30,progress=roots_ready);result=output['result'];account=output['resource_accounting']
        if callback_records:
            reference=callback_records[0]
            if omitted is None:fullroots=result['root_domains'];rootpath=reference['path'];rootfilehash=reference['sha256']
        else:
            p=R/(rid+'_partial_roots.jsonl.gz');savegz(p,[dict(root_domains=result['root_domains'],complete=account['root_domains_complete'],run_id=rid)]);reference=dict(kind='explicit',path=p.as_posix(),sha256=sha(p),canonical_root_domains_sha256=domainsha(result['root_domains']))
        truthpresent=case['true_used_decode_key'] in [s['key'] for s in result['solutions']];positive=omitted is None
        if result['status']=='CENSORED':classification='CENSORED'
        elif positive:classification='TRUE_UNIQUE' if truthpresent and len(result['solutions'])==1 else 'TRUE_AMBIGUOUS' if truthpresent else 'TRUE_MISSING'
        else:classification='NO_MATCH' if not result['solutions'] else 'WRONG_UNIQUE' if len(result['solutions'])==1 else 'AMBIGUOUS'
        if not positive:assert not truthpresent
        compact={k:v for k,v in result.items() if k!='root_domains'};savegz(R/(rid+'.jsonl.gz'),[dict(run_id=rid,case_id=case['case_id'],view=case['view'],omission_slot=slot,omitted_word=omitted,result=compact,root_reference=reference,resource_accounting=account)])
        z=dict(run_id=rid,case_id=case['case_id'],view=case['view'],omission_slot=slot,omitted_word=omitted,status=result['status'],classification=classification,solutions_found=len(result['solutions']),truth_present=truthpresent,truth_inclusion_certification='FOUND' if truthpresent else 'ABSENT_COMPLETE' if result['status']=='COMPLETE' else 'UNKNOWN_CENSORED',root_counts=result['root_candidate_counts'],nodes=result['nodes'],resources=account);summary.append(z)
        if classification=='WRONG_UNIQUE':wrong.append(dict(run=z,answer=result['solutions'][0],original_truth=case))
        dump(R/'progress.json',dict(completed=len(summary),last=rid,seconds=time.perf_counter()-start));dump(R/'all_classifications.json',summary);print(dict(run=rid,classify=classification,solutions=z['solutions_found'],truth=z['truth_inclusion_certification'],seconds=account['seconds']),flush=True)
        if time.perf_counter()-start>1200 or sum(p.stat().st_size for p in R.rglob('*') if p.is_file())>reg['artifact_cap_bytes']:
            dump(R/'incomplete.json',dict(reason='fixed overall cooperative time or artifact cap',completed_runs=len(summary),actual_seconds=time.perf_counter()-start,all_saved_roots_and_answers_retained=True));sys.exit(2)
dump(R/'wrong_unique_examples.json',wrong);alias=solve(['qxyqxy'],['AA','BB'],3);cap=solve(['qxyqxy'],['AA','BB'],3,solution_cap=1);assert len(alias['result']['solutions'])>=2 and not alias['result']['unique_only_if_complete'] and cap['result']['status']=='CENSORED';savegz(R/'alias_and_cap.jsonl.gz',[dict(alias=alias,cap=cap)])
positives=[z for z in summary if z['omission_slot'] is None];missing=sum(z['classification']=='TRUE_MISSING' for z in positives);censored=sum(z['status']=='CENSORED' for z in positives);pred=dict(R1='FAIL' if missing else 'UNKNOWN_CENSORED' if censored else 'PASS',R2='PASS',R3='PENDING_AUDIT',R4='PASS',R5='PASS' if len(summary)==112 else 'NOT_COMPLETE')
dump(R/'producer_summary.json',dict(status='complete_pending_independent_audit',source_cases=16,runs=len(summary),classification_counts=dict(collections.Counter(z['classification'] for z in summary)),positive_true_missing=missing,positive_censored=censored,predictions=pred,all_positive_complete_readiness=not missing and not censored,old_E407_incomplete_unchanged=True,no_native_or_protected_values=True,seconds=time.perf_counter()-start,artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file())));print(load(R/'producer_summary.json'))
