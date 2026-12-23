from pathlib import Path
from datetime import datetime,timezone
import gzip,json,sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.conditional_boundary_information import expected_table,observed_table,dense,scale_expected,reference_draw,summarize_draws
from src.statistics.boundary_information import information_decomposition

def main():
    start=time.perf_counter();p=load('data/metadata/E713_preregistration.json')
    verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E713_code_freeze.json')['bindings'])
    verify_bindings(load('results/E712/report_artifact_manifest.json')['frozen_input_hash_checks'])
    suite=unittest.defaultTestLoader.discover('tests',pattern='test_conditional_boundary_information.py')
    test=unittest.TextTestRunner(verbosity=1).run(suite); assert test.wasSuccessful()
    out=Path('results/E713/v1');assert not out.exists();out.mkdir(parents=True)
    with gzip.open('results/E030/v1/records.jsonl.gz','rt',encoding='utf8') as f:source=[json.loads(s) for s in f]
    members=load('results/E030/v1/memberships.json'); split=load('data/metadata/folio_split.json')
    configurations=load('results/E712/v1/configurations.json'); summaries=[]
    for k,config in enumerate(configurations):
        view,policy,cohort,representation=config['configuration'].split('|'); srcview=view+'|'+policy
        ids=members[srcview+'|'+cohort]; records=sorted([r for r in source if r['view']==srcview and r['locus_id'] in set(ids)],key=lambda r:r['locus_id'])
        assert [r['locus_id'] for r in records]==sorted(ids)
        prior=load(Path(config['folder'])/'analysis.json');alphabet=[r['unit'] for r in prior['preferences']]; index={u:i for i,u in enumerate(alphabet)};cls=[r['classification'] for r in prior['preferences']]
        lines=[]
        for r in records:
            assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
            words=[list(w) for w in r['tokens']] if representation=='EVA' else r['units']
            lines.append([(index[w[-1]],index[w[0]]) for w in words])
        observed=information_decomposition(dense(observed_table(lines),len(alphabet)),cls,cls)
        assert all(abs(observed[name]-value)<=p['information_tolerance'] for name,value in prior['boundary_information']['terms'].items())
        for j,mode in enumerate(p['modes']):
            folder=out/(config['configuration'].replace('|','_')+'_'+mode);folder.mkdir()
            expected=expected_table(lines,mode);matrix,denominator=scale_expected(expected,len(alphabet))
            assert sum(expected.values())==config['boundaries']
            dump(folder/'expected_table.json',dict(alphabet=alphabet,classes=cls,
                counts=[[a,b,str(v.numerator),str(v.denominator)] for (a,b),v in expected.items()],
                integer_scale_denominator=denominator,terms=information_decomposition(matrix,cls,cls),
                is_MI_of_expected_counts_not_expected_MI=True))
            all_terms=[]
            with (folder/'replicates.jsonl.gz').open('wb') as raw:
                with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as zipped:
                    for r in range(p['replicate_count']):
                        seed=p['seed']+1000000*k+100000*j+r
                        pairs,digest=reference_draw(lines,mode,seed)
                        terms=information_decomposition(dense(pairs,len(alphabet)),cls,cls);all_terms.append(terms)
                        record=dict(replicate=r,seed=seed,order_sha256=digest,
                            counts=[[a,b,n] for (a,b),n in pairs.items()],terms=terms)
                        zipped.write((json.dumps(record,separators=(',',':'))+'\n').encode())
                        assert time.perf_counter()-start < p['phase_seconds']
            summary=dict(configuration=config['configuration'],mode=mode,replicates=p['replicate_count'],
                folder=folder.as_posix(),terms=summarize_draws(observed,all_terms,p['information_tolerance']))
            dump(folder/'summary.json',summary);summaries.append(summary)
            assert sum(f.stat().st_size for f in out.rglob('*') if f.is_file())<p['output_byte_cap']
            print(config['configuration'],mode,'complete',round(time.perf_counter()-start,3),flush=True)
    dump(out/'summaries.json',summaries)
    dump(out/'run_receipt.json',dict(all_complete=True,fixtures=test.testsRun,configurations=len(configurations),
        mode_cells=len(summaries),replicates=len(summaries)*p['replicate_count'],
        python=platform.python_version(),seconds=time.perf_counter()-start,
        all_rows_existing_train_only=True,no_protected_text_opened=True))

if __name__=='__main__':main()
