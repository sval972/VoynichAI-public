from pathlib import Path
from datetime import datetime, timezone
import gzip, json, sys, time, unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha, savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.atomic_units import UnitMap
from src.statistics.train_boundary_inventory import analyze

def main():
    started=time.perf_counter(); p=load('data/metadata/E712_preregistration.json')
    verify_bindings(p['bindings']); verify_bindings(load('data/metadata/E712_code_freeze.json')['bindings'])
    suite=unittest.defaultTestLoader.discover('tests',pattern='test_train_boundary_inventory.py')
    result=unittest.TextTestRunner(verbosity=1).run(suite); assert result.wasSuccessful()
    out=Path('results/E712/v1'); assert not out.exists(); out.mkdir(parents=True)
    split=load('data/metadata/folio_split.json'); members=load('results/E030/v1/memberships.json')
    with gzip.open('results/E030/v1/records.jsonl.gz','rt',encoding='utf8') as f:
        source=[json.loads(line) for line in f]
    maps={v:UnitMap.read(Path('data/raw/E008_sources')/filename) for v,filename in
          [('ZL|strict-v1','STA-Eva_def.bit'),('IT|strict-v1','STA-EvaT_def.bit')]}
    configurations=[]; admitted={}
    for view in p['views']:
        candidates={}
        for index,r in enumerate(source):
            if r['view']!=view: continue
            assert r['split']=='train' and split[r['folio_group']]['split']=='train'
            assert r['page'] in split[r['folio_group']]['pages']
            assert r['locus_id'] not in candidates; candidates[r['locus_id']]=(index,r)
            assert len(r['tokens'])==len(r['units'])==len(r['spans']) and len(r['tokens'])>=3
            for word,units,spans in zip(r['tokens'],r['units'],r['spans']):
                assert maps[view].decode(units)==word
                assert maps[view].encode(word)==(units,spans)
        for cohort in p['cohorts']:
            key=view+'|'+cohort; ids=members[key]
            assert len(ids)==len(set(ids)) and set(ids)<=set(candidates)
            if cohort=='native': assert set(ids)==set(candidates)
            admitted[key]=ids
            for representation in p['representations']:
                config=key+'|'+representation; projected=[]
                for locus in sorted(ids):
                    index,r=candidates[locus]
                    projected.append(dict(source_record_index=index,locus_id=locus,folio_group=r['folio_group'],page=r['page'],
                        words=[list(w) for w in r['tokens']] if representation=='EVA' else r['units']))
                data=analyze(projected); folder=out/config.replace('|','_'); folder.mkdir()
                savegz(folder/'lines.jsonl.gz',data.pop('lines')); dump(folder/'analysis.json',data)
                configurations.append(dict(configuration=config,folder=folder.as_posix(),**data['summary']))
                assert time.perf_counter()-started < p['phase_seconds']
                assert sum(f.stat().st_size for f in out.rglob('*') if f.is_file()) < p['output_byte_cap']
                print(config, data['summary']['loci'],data['summary']['tokens'],flush=True)
    assert admitted['ZL|strict-v1|witness_matched']==admitted['IT|strict-v1|witness_matched']
    dump(out/'configurations.json',configurations)
    dump(out/'exposure_log.json',dict(utc=datetime.now(timezone.utc).isoformat(),
        source='results/E030/v1/records.jsonl.gz',source_sha256=sha('results/E030/v1/records.jsonl.gz'),
        admitted_memberships=admitted,existing_train_reuse_only=True,
        validation_text_opened=False,final_test_text_opened=False,
        no_new_uncertainty_repair=True, no_external_value_calibration=True))
    dump(out/'run_receipt.json',dict(all_requested_completed=True,fixtures=result.testsRun,
        configurations=len(configurations),seconds=time.perf_counter()-started))

if __name__=='__main__':main()
