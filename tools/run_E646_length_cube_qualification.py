from pathlib import Path
import sys,time,collections,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.fixed_length_refutation_support import decide_fixed_length_tables
from src.statistics.length_cube_refutation import generalize_profile_negative
from src.statistics.word_pattern_support import compile_tables,PatternCache

p=load('data/metadata/E646_preregistration.json');code=load('data/metadata/E646_code_freeze.json')
for d in [p,code]:verify_bindings(d['bindings'])
out=Path('results/E646/v1');out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir();start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(code['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==code['fixtures']
counts=collections.Counter();sizes=collections.Counter();generalized=collections.Counter();paths=[];batch=[];models=questions=0;cache=PatternCache()
def flush():
    if not batch:return
    path=out/'batches'/('batch_'+str(len(paths)).zfill(3)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(models=models,questions=questions,counts=dict(counts),generalized=dict(generalized),cube_sizes=dict(sizes),seconds=time.monotonic()-start));print(dict(models=models,questions=questions),flush=True)
halt=False
for path in load('results/E643/v1/summary.json')['batches']:
    for old in read(path):
        if time.monotonic()-start>=p['producer_seconds'] or Path(p['stop_marker']).exists():halt=True;break
        s=old['spec'];u=s['unit_inventory'];a=s['atom_alphabet'];L=s['max_codeword_length']
        if old['kind']=='ORIGINAL_E598':
            groups=[]
            for gi in range(len(s['observed_option_groups'])):
                union=set()
                for q in old['profiles']:
                    if q['compilation']['tables'] is not None:union.update(tuple(map(tuple,r['bindings'])) for r in q['compilation']['tables'][gi]['rows'])
                groups.append([[list(p) for p in row] for row in sorted(union)])
            complete=True;compilation_reason=None
        else:
            comp=compile_tables(s,cache,max_seconds=p['compiler_seconds']);complete=comp['status']=='COMPLETE';compilation_reason=comp['stop_reason'];groups=None if comp['tables'] is None else [[r['bindings'] for r in g['rows']] for g in comp['tables']]
        outputs=[]
        for q in old['profiles']:
            theta=q['unit_lengths'];lm=dict(zip(u,theta));t=q['compilation'];filtered=[] if t['profile_capacity_impossible'] else [[r['bindings'] for r in g['rows']] for g in t['tables']]
            if not t['profile_capacity_impossible']:
                if complete:assert filtered==[[row for row in g if all(len(v)==lm[x] for x,v in row)] for g in groups]
            r=decide_fixed_length_tables(u,a,filtered,theta,max_codeword_length=L,max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=p['search_seconds'])
            before=q['result'];fields=['status','witness','stop_reason','unit_lengths','required_by_length','capacity_by_length','original_domain','parent_status','no_profile_negative_to_parent_transfer','no_UD_or_message_probability_claim']
            for k in fields:assert r[k]==before[k],(old['case_id'],theta,k)
            if before['decision'] is None:assert r['decision'] is None
            else:
                for k in ['status','witness','negative_certificate','stop_reason','nodes','states','original_domain']:assert r['decision'][k]==before['decision'][k],(old['case_id'],theta,k)
            core=None
            if r['status']=='IMPOSSIBLE' and complete:
                core=generalize_profile_negative(u,a,groups,theta,r,max_codeword_length=L,max_seconds=p['generalization_seconds']);generalized[core['status']]+=1
                if core['status']=='GENERALIZED':sizes[str(len(core['proof']['assumptions']))]+=1
            outputs.append(dict(unit_lengths=theta,result=r,generalization=core));counts[r['status']]+=1;questions+=1
        batch.append(dict(case_id=old['case_id'],kind=old['kind'],spec=s,original_unbound_groups=groups,unbound_complete=complete,compilation_reason=compilation_reason,profiles=outputs));models+=1
        if models%250==0:flush()
    if halt:break
flush();assert sum(f.stat().st_size for f in out.rglob('*') if f.is_file())<p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if questions==p['questions'] else 'CENSORED',models=models,questions=questions,counts=dict(counts),generalized=dict(generalized),cube_sizes=dict(sizes),batches=paths,fixtures=tr.testsRun,all_original_answer_and_counter_fields_identical=True,no_native_or_real_controls=True,seconds=time.monotonic()-start))
