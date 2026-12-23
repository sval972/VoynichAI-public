from pathlib import Path
import sys,time,gzip,json
from collections import defaultdict
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E378_audit_relations import profile,join
reg=load('data/metadata/E378_preregistration.json');verify_bindings(reg['bindings']);check_guard('E378_native_lexical_producer_v1');start=time.perf_counter()
assert load('results/E378/v1/fixtures.json')==dict(tests=22,errors=0,failures=0)
rank=load('results/E371/v1/PAIR_candidate_rank.json')
assert [r['token'] for r in rank]==reg['queries'] and [r['rank'] for r in rank]==list(range(1,7))
nodes={n['token']:n for n in readgz('results/E371/v1/PAIR_all_surface_nodes.jsonl.gz')}
selected=[dict(rank=r,node=nodes[r['token']]) for r in rank];assert load('results/E378/v1/selected_source_nodes.json')==selected
rows={(r['source_id'],r['locus_id']):r for r in readgz('results/E366/v1/TRAIN_source_row_ledger.jsonl.gz')}
split=load('data/metadata/folio_split.json');source_references=[]
for record in selected:
    rankrow=record['rank'];node=record['node']
    assert all(rankrow[k]==node[k] for k in rankrow if k not in ('rank','E329_eligible_groups'))
    for inc in node['incidence']:
        zr=rows['ZL',inc['locus_id']];ir=rows['IT',inc['locus_id']]
        assert zr['text_without_comments']==ir['text_without_comments'] and zr['locus_type']==ir['locus_type']==inc['locus_type']
        for r in (zr,ir):
            assert r['split']==split[r['folio_group']]['split']=='train'
            assert not r['invalid_locus'] and not r['flags'] and r['strict_tokens']==r['segments']
            assert r['segments'][inc['token_index']]==node['token'] and r['locator']==inc['locator']
            assert r['page']==inc['page'] and r['folio_group']==inc['physical_group']
            source_references.append(dict(token=node['token'],incidence=inc,source=r))
expected={v:{} for v in reg['views']}
with gzip.open('results/E063/v1/lexicons.jsonl.gz','rt',encoding='utf-8') as f:
    for line in f:
        row=json.loads(line)
        if row['view'] not in expected:continue
        for e in row['candidates']:
            assert e['word'] not in expected[row['view']];expected[row['view']][e['word']]=e['fit_count']
voc=load('results/E377/v1/fitting_vocabularies.json')
assert voc=={v:[dict(word=w,fit_count=c) for w,c in sorted(d.items())] for v,d in expected.items()}
assert [len(expected[v]) for v in reg['views']]==reg['source_types']
def check():assert time.perf_counter()-start<reg['math_seconds_cap']
audits=[];domains_all={};unresolved=[]
for view in reg['views']:
    index=defaultdict(list)
    for w in sorted(expected[view]):index[profile(w)].append(w)
    domains_all[view]=[dict(query=q,candidates=index[profile(q)]) for q in reg['queries']]
    for n in reg['prefixes']:
        rid=view+'_prefix_'+str(n);record=load('results/E378/v1/'+rid+'.json');res=record['result'];qs=reg['queries'][:n]
        assert record['run_id']==rid and record['view']==view and record['prefix']==n
        domains=[index[profile(q)] for q in qs]
        assert res['root_candidate_counts']==[len(d) for d in domains] and res['query_words']==qs
        assert res['dictionary_types']==len(expected[view]) and res['used_cipher_characters']==sorted(set(''.join(qs)))
        assert res['unused_characters_not_assigned'] and res['solution_count_found']==len(res['partial_keys'])<=reg['solution_cap']
        assert 1<=res['nodes']<=reg['node_cap'] and res['no_match_only_if_complete']==(res['status']=='COMPLETE' and not res['partial_keys'])
        decoded=[]
        for kp in res['partial_keys']:
            k=dict(kp);assert len(kp)==len(k)==len(set(k.values())) and sorted(k)==sorted(set(''.join(qs)))
            words=[''.join(k[c] for c in q) for q in qs];assert all(w in d for w,d in zip(words,domains));decoded.append(words)
        assert decoded==record['literal_outputs']
        oracle=join(qs,domains,reg['independent_join_state_cap'],check)
        if oracle['status']=='COMPLETE':
            if res['status']=='COMPLETE':assert oracle['keys']==res['partial_keys']
            else:assert res['status']=='CENSORED' and all(k in oracle['keys'] for k in res['partial_keys'])
        else:unresolved.append(rid)
        audits.append(dict(run_id=rid,oracle=oracle,producer_complete=res['status']=='COMPLETE'))
        dump(Path('results/E378/v1/auditor_checkpoint.json'),dict(completed=len(audits),last=rid,seconds=time.perf_counter()-start));check()
full=[load('results/E378/v1/'+v+'_prefix_6.json')['result'] for v in reg['views']]
ready=any(r['status']=='COMPLETE' and r['solution_count_found']>0 for r in full)
unique=any(r['status']=='COMPLETE' and r['solution_count_found']==1 for r in full)
uncertain=bool(unresolved) or any(r['status']=='CENSORED' for r in full)
pred=dict(N1='PASS',N2='PASS' if not unresolved else 'UNKNOWN',N3='PASS' if ready else 'UNKNOWN' if uncertain else 'FAIL',N4='PASS' if unique else 'UNKNOWN' if uncertain else 'FAIL')
dump(Path('results/E378/v1/source_witness_references.json'),source_references)
dump(Path('results/E378/v1/all_root_candidate_domains.json'),domains_all)
dump(Path('results/E378/v1/independent_joins.json'),audits)
dump(Path('results/E378/v1/independent_validation.json'),dict(status='pass' if not unresolved else 'incomplete',runs=24,source_witness_references=len(source_references),unresolved_audits=unresolved,final_predictions=pred,prior_false_uniqueness_gate='FAIL',native_key_truth_unknown=True,no_solver_import=True,protected_sources_closed=True,seconds=time.perf_counter()-start))
assert sum(p.stat().st_size for p in Path('results/E378').rglob('*') if p.is_file())<reg['artifact_cap_bytes']
print(load('results/E378/v1/independent_validation.json'))
