"""Classify immutable E1112 predictions without fitting or regenerating scores."""
import gzip,hashlib,json,sys,time,unittest
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.unseen_base_transfer import vocabularies,classify,support,summarize
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(ROOT/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def dump(p,v):
    with (ROOT/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
def main():
    start=time.monotonic();reg=load('data/metadata/E1116_preregistration.json')
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    tests=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests',pattern='test_unseen_base_transfer.py'));assert tests.wasSuccessful()
    paths=['src/statistics/unseen_base_transfer.py','tests/test_unseen_base_transfer.py','tools/run_E1116.py']
    dump('data/metadata/E1116_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_classification=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    (ROOT/'results/E1116/v1').mkdir(parents=True,exist_ok=False)
    dump('results/E1116/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),executable=sys.executable))
    split=load('data/metadata/folio_split.json');oldsummary=load('results/E1112/v1/summary.json');prepared=[]
    for config in ('ZL_EVA','ZL_STA','IT_EVA','IT_STA'):
        (ROOT/'results/E1116/v1'/config).mkdir();rows=[];vocab=[]
        for fold in range(5):
            model=gz(f'results/E1112/v1/{config}/model_fold{fold}.json.gz');raw,base=vocabularies(model)
            predictions=gz(f'results/E1112/v1/{config}/predictions_fold{fold}.json.gz')
            assert model['fold']==fold and not set(model['fit_groups'])&set(model['evaluation_groups'])
            vocab.append(dict(fold=fold,raw_word_types=len(raw),base_types=len(base)))
            for i,r in enumerate(predictions):
                assert r['fold']==fold and split[r['group']]['split']=='train'
                assert r['page'] in split[r['group']]['pages'] and r['group'] not in model['fit_groups']
                category,b=classify(r['word'],model['q_unit'],raw,base)
                rows.append(dict(**r,canonical_base=b,novelty=category,original_prediction_path=f'results/E1112/v1/{config}/predictions_fold{fold}.json.gz',original_prediction_index=i))
        s=support(rows);s.update(configuration=config,vocabularies=vocab)
        with (ROOT/f'results/E1116/v1/{config}/classified.json.gz').open('xb') as f:f.write(gzip.compress(json.dumps(rows,separators=(',',':')).encode(),mtime=0))
        prepared.append((config,rows,s));print(config,'newbase',s['new_base_occurrences'],'groups',s['new_base_groups'],flush=True)
    dump('results/E1116/v1/readiness.json',[s for _,_,s in prepared]);summaries=[]
    if not all(s['ready'] for _,_,s in prepared):outcome='UNASSESSABLE_SUPPORT'
    else:
        for config,rows,ready in prepared:
            q,y=('q','y') if config.endswith('EVA') else ('D1','A2');s=summarize(rows,y,q)
            old=next(c for c in oldsummary['configurations'] if c['configuration']==config)
            assert s['all_targets']['n']==old['n']
            assert abs(s['all_targets']['equal_group']-(old['group_losses']['RAW']-old['group_losses']['RAW_QY']))<1e-12
            assert abs(s['all_targets']['pooled']-(old['token_losses']['RAW']-old['token_losses']['RAW_QY']))<1e-12
            s.update(configuration=config,readiness=ready);summaries.append(s)
        outcome='UNSEEN_BASE_QY_TRANSFER_SUPPORTED' if all(c['primary'] for c in summaries) else 'CRITERION_NOT_MET'
    dump('results/E1116/v1/summary.json',dict(outcome=outcome,configurations=summaries))
    dump('results/E1116/v1/exposure.json',dict(existing_TRAIN_predictions_only=True,new_model_fit=False,regenerated_probabilities=False,protected_text=False,new_source=False))
    assert time.monotonic()-start<reg['phase_seconds']
    assert sum(p.stat().st_size for p in (ROOT/'results/E1116/v1').rglob('*') if p.is_file())<reg['output_cap_bytes']
    dump('results/E1116/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start));print(outcome)
if __name__=='__main__':main()
