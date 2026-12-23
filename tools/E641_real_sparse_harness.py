"""Fresh proof-carrying workers read answer-free inputs only, streamed per case."""
from pathlib import Path
import sys,time,collections,io,unittest,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.sparse_expansion_refutation_tables import decide_sparse_tables

def case_stream(kind):
    if kind=='CONTROLS':
        with gzip.open('results/E638/v2/cases_without_answers.jsonl.gz','rt',encoding='utf8') as f:
            for line in f:yield json.loads(line)
    else:
        for item in load('results/E639/v1/INPUT/index.json'):
            with gzip.open(item['path'],'rt',encoding='utf8') as f:
                c=json.loads(f.readline());assert not f.readline() and c['case_id']==item['case_id'];yield c

def run(kind):
    assert kind in ['CONTROLS','NATIVE'];p=load('data/metadata/E641_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E641_qualification_code_freeze.json')['bindings']);verify_bindings(load('data/metadata/E641_controls_code_freeze.json')['bindings']);check_guard('E641_INDEPENDENT_SOURCEFREE_SPARSE_PROOF_AUDIT');assert load('results/E641/v1/QUAL/independent_sparse_proof_qualification_audit.json')['all_complete']
    if kind=='NATIVE':
        verify_bindings(load('data/metadata/E641_native_readiness_freeze.json')['bindings']);check_guard('E641_INDEPENDENT_CONTROL_PROOF_AUDIT');assert load('results/E641/v1/CONTROLS/independent_control_proof_audit.json')['gate_pass']
    out=Path('results/E641/v1')/kind;out.mkdir(exist_ok=False);(out/'decisions').mkdir();start=time.monotonic();code=load('data/metadata/E641_qualification_code_freeze.json');stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(code['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==54;counts={'0':collections.Counter(),'1':collections.Counter()};by_sample={str(n):{'0':collections.Counter(),'1':collections.Counter()} for n in [18,42]};paths=[];halt=None;phase_seconds=p['controls_seconds'] if kind=='CONTROLS' else p['native_seconds']
    for c in case_stream(kind):
        if time.monotonic()-start>=phase_seconds or Path(p['stop_marker']).exists():break
        assert c['kind']==('KNOWN_BLIND_BASE' if kind=='CONTROLS' else 'NATIVE_ROUTE_UNION');s=c['spec'];results={str(K):decide_sparse_tables(s['unit_inventory'],s['atom_alphabet'],c['groups'],max_codeword_length=s['max_codeword_length'],max_expanded_units=K,max_seconds=p['seconds_per_question'],max_nodes=p['max_nodes'],max_states=p['max_states']) for K in [0,1]};path=out/'decisions'/(c['case_id']+'.jsonl.gz');savegz(path,[dict(case_id=c['case_id'],sample_groups=c['sample_groups'],results_by_K=results,no_old_key_teacher_or_proposed_word_seed=True)]);paths.append(path.as_posix())
        for K,r in results.items():counts[K][r['status']]+=1;by_sample[str(c['sample_groups'])][K][r['status']]+=1
        if kind=='CONTROLS' and results['1']['status']=='IMPOSSIBLE':halt='KNOWN_K1_CONTROL_REJECTED'
        if sum(q.stat().st_size for q in out.rglob('*') if q.is_file())>=p['max_artifact_bytes']:halt='ARTIFACT_BUDGET'
        dump(out/'progress.json',dict(processed=len(paths),counts_by_K={k:dict(v) for k,v in counts.items()},seconds=time.monotonic()-start,halt=halt));print(dict(case_id=c['case_id'],K0=results['0']['status'],K1=results['1']['status'],seconds=time.monotonic()-start),flush=True)
        if halt:break
    gate=kind=='CONTROLS' and len(paths)==32 and counts['1']=={'POSSIBLE':32};dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt=='KNOWN_K1_CONTROL_REJECTED' else 'COMPLETE_EXECUTION' if len(paths)==32 and halt is None else 'CENSORED',kind=kind,processed=len(paths),decision_paths=paths,counts_by_K={k:dict(v) for k,v in counts.items()},counts_by_sample_K={n:{k:dict(v) for k,v in ks.items()} for n,ks in by_sample.items()},fixtures=54,provisional_search_gate=gate,halt=halt,native_NOTRUN=kind=='CONTROLS',seconds=time.monotonic()-start));assert halt!='KNOWN_K1_CONTROL_REJECTED'
