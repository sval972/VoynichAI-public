from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter
import sys,io,time,json,unittest
sys.path.insert(0,str(Path.cwd()));sys.setrecursionlimit(20000)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.inverse_word_junction import InverseLexicon,CompilerCensored
from tests.test_inverse_word_junction import TestInverseWordJunction
reg=load('data/metadata/E734_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E734_code_freeze.json')['bindings'])
out=Path('results/E734/v1');assert not out.exists();out.mkdir(parents=True);start=time.perf_counter()
old=readgz('results/E732/v1/block_consistency.jsonl.gz');ready=[r for r in old if r['disposition']=='READY'];assert len(old)==534 and len(ready)==526
origins=defaultdict(list);locals_=[]
for r in ready:
    i=0
    for p in r['input_conversions']:
        for child,part in enumerate(p['conversion']['parts']):
            word=''.join(part['units']);assert word==r['words'][i]
            origins[word].append(dict(case=r['case'],block_ordinal=r['block_ordinal'],group_id=r['group_id'],quality_stratum=r['quality_stratum'],source_layer_stratum=r['source_layer_stratum'],pair_id=p['pair_id'],child_analysis_id=p['child_analysis_ids'][child],child_source_line_ordinal=p['child_source_line_ordinals'][child],unit_word_index=i,original_IAST=part['original'],role='PRIOR_TRAIN'))
            i+=1
    assert i==len(r['words'])
    locals_.append(dict(scope='LOCAL_TYPES_ORACLE',case=r['case'],block_ordinal=r['block_ordinal'],words=sorted(set(r['words'])),order_and_counts_not_supplied_to_decoder=True))
global_words=sorted(origins);vocabulary_records=[dict(scope='EXPOSED_TRAIN_TYPES_ORACLE',words=global_words,origins={w:origins[w] for w in global_words},transductive_oracle_not_independent_lexicon=True)]+locals_
savegz(out/'vocabulary_oracles.jsonl.gz',vocabulary_records)
dump(Path('data/metadata/E734_vocabulary_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_compiler_tests_or_inverse_queries=True,bindings={(out/'vocabulary_oracles.jsonl.gz').as_posix():sha(out/'vocabulary_oracles.jsonl.gz')},global_word_types=len(global_words),local_vocabularies=len(locals_),no_new_source_or_protected=True))
s=io.StringIO();test=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestInverseWordJunction));dump(out/'scientific_tests.json',dict(all_complete=test.wasSuccessful(),tests=test.testsRun,failures=len(test.failures),errors=len(test.errors),output=s.getvalue()));assert test.wasSuccessful(),s.getvalue()
inventory=load('results/E732/v1/compiled_inventory.json');rules=inventory['rules'];alphabet=inventory['alphabet'];compiler_records=[]
def compile_model(words,scope,case=None,block=None):
    try:
        model=InverseLexicon(words,rules,alphabet,max_records=1000000,max_nodes=1000000);rec=dict(scope=scope,case=case,block_ordinal=block,**model.receipt);compiler_records.append(rec);return model,None
    except CompilerCensored as e:
        rec=dict(scope=scope,case=case,block_ordinal=block,**e.certificate);compiler_records.append(rec);return None,rec
global_model,global_error=compile_model(global_words,'EXPOSED_TRAIN_TYPES_ORACLE')
queries=[];local_by_key={(v['case'],v['block_ordinal']):v['words'] for v in locals_};local_summaries={}
with (out/'query_journal.jsonl').open('x',encoding='utf8') as journal:
    for ordinal,r in enumerate(old,1):
        assert time.perf_counter()-start<600
        header={k:r[k] for k in ['case','block_ordinal','group_id','quality_stratum','source_layer_stratum']}
        if r['disposition']!='READY':
            row=dict(**header,status='NOT_RUN_OLD_DISPOSITION',old_disposition=r['disposition']);queries.append(row);journal.write(json.dumps(row,ensure_ascii=False)+'\n');journal.flush();continue
        local_model,local_error=compile_model(local_by_key[r['case'],r['block_ordinal']],'LOCAL_TYPES_ORACLE',r['case'],r['block_ordinal'])
        for scope,model,error in [('LOCAL_TYPES_ORACLE',local_model,local_error),('EXPOSED_TRAIN_TYPES_ORACLE',global_model,global_error)]:
            for kind,target,reference in [('ACTUAL',r['target'],r['actual']['count']),('FROZEN_NEGATIVE',r['negative_definition']['target'],r['negative']['count'])]:
                assert target is not None
                row=dict(**header,scope=scope,target_kind=kind,target=target,identity=r['identity'],old_provider_sequence_count=reference,old_E731_disposition=r['old_E731_disposition'])
                if model is None:row.update(status='CENSORED_COMPILER',result=dict(status='CENSORED_COMPILER',count=None,witness=None,certificate=error),provider_comparison=None,provider_diagnostic=None)
                else:
                    result=model.query(target,max_states=10000,max_edges=100000);row['result']=result.summary;row['status']=result.summary['status'];row['provider_comparison']=None;row['provider_diagnostic']=None
                    if result.summary['status']=='EXACT':
                        n=int(result.summary['count']);m=int(reference);assert n>=m
                        row['first_witness_equals_provider']=result.summary['witness']['words']==r['words'] if n else None
                        row['provider_comparison']=dict(reference_count=reference,inverse_count=str(n),alternative_derivation_count=str(n-m),provider_unit_sequence_unique_relative_to_oracle=bool(m and n==m),alternative_unit_sequence_exists=n>m)
                        if kind=='ACTUAL':
                            row['provider_diagnostic']=model.provider_diagnostic(result,r['words'],max_states=10000,max_edges=100000)
                            if row['provider_diagnostic']['status']=='EXACT':assert row['provider_diagnostic']['provider_count']==reference and row['provider_diagnostic']['alternative_count']==str(n-m)
                        if scope=='LOCAL_TYPES_ORACLE':local_summaries[kind]=result.summary
                        elif local_summaries.get(kind,{}).get('status')=='EXACT':assert n>=int(local_summaries[kind]['count'])
                queries.append(row);journal.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');journal.flush()
        local_model=None;local_summaries={}
        if ordinal%25==0:
            dump(out/f'checkpoint_{ordinal:06d}.json',dict(utc=datetime.now(timezone.utc).isoformat(),source_blocks_processed=ordinal,journal_rows=len(queries),seconds=time.perf_counter()-start));assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<67108864
savegz(out/'inverse_queries.jsonl.gz',queries);dump(out/'compiler_receipts.json',compiler_records)
summary_scopes={}
for scope in ['LOCAL_TYPES_ORACLE','EXPOSED_TRAIN_TYPES_ORACLE']:
    qq=[q for q in queries if q.get('scope')==scope];counter=Counter();strata=defaultdict(Counter)
    for q in qq:
        key=q['target_kind'];counter[key+'_'+q['status']]+=1;tag=q['quality_stratum']+'|'+q['source_layer_stratum']+'|'+key;strata[tag][q['status']]+=1
        if q['status']!='EXACT':continue
        n=int(q['result']['count']);m=int(q['old_provider_sequence_count']);counter[key+'_positive']+=n>0;strata[tag]['positive']+=n>0
        if key=='ACTUAL':
            counter['previously_compatible']+=m>0;counter['previously_compatible_with_alternative_sequence']+=bool(m and n>m);counter['previously_incompatible_now_positive']+=bool(not m and n);counter['provider_sequence_unique_relative_to_oracle']+=bool(m and n==m);counter['first_witness_equals_provider']+=q['first_witness_equals_provider'] is True;counter['provider_diagnostic_'+q['provider_diagnostic']['status']]+=1
    summary_scopes[scope]=dict(counts=dict(counter),strata={k:dict(v) for k,v in sorted(strata.items())})
g=summary_scopes['EXPOSED_TRAIN_TYPES_ORACLE']['counts']
summary=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,fixtures=test.testsRun,source_blocks=534,ready_blocks=526,old_not_run=8,inverse_queries=sum('scope' in q for q in queries),global_word_types=len(global_words),compiler_attempts=len(compiler_records),scopes=summary_scopes,P0='PENDING_INDEPENDENT_AUDIT',P1='PASS' if g.get('previously_compatible_with_alternative_sequence',0) else 'FAIL_OR_CENSORED',P2='PASS' if g.get('previously_incompatible_now_positive',0) else 'FAIL_OR_CENSORED',P3='PASS' if g.get('FROZEN_NEGATIVE_positive',0) else 'FAIL_OR_CENSORED',word_units_and_vocabularies_are_oracles=True,no_ground_truth_or_key_recovery_claim=True,seconds=time.perf_counter()-start)
dump(out/'summary.json',summary);assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<67108864;print(summary)
