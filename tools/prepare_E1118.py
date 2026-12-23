"""Register complete word-class sequence law before new implementation/fitting."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'data/metadata/E1118_preregistration.json';assert not out.exists()
    old=json.loads((ROOT/'results/E1112/manifest.json').read_text())['bindings']
    paths=['results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','data/metadata/folio_split.json',
        'data/metadata/E005_development_folds.json','results/E1112/v1/summary.json']
    for c in ('ZL_EVA','ZL_STA','IT_EVA','IT_STA'):
        for fold in range(5):paths += [f'results/E1112/v1/{c}/model_fold{fold}.json.gz',f'results/E1112/v1/{c}/predictions_fold{fold}.json.gz']
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    for p in paths:
        if p in old:assert old[p]==hashes[p],p
    for p in ('experiments/E1118_WORD_CLASS_SEQUENCE_PROTOCOL.md','tools/prepare_E1118.py',
        'src/statistics/productive_q_words.py','src/statistics/productive_q_evaluation.py',
        'tools/E1112_word_oracle.py','tools/audit_E1112.py',
        'results/E712/v1/ZL_strict-v1_native_STA/analysis.json','results/E712/v1/IT_strict-v1_native_STA/analysis.json'):
        hashes[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    out.write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_analysis_code=True,
        TRAIN_only=True,no_VAL_design=True,phase_seconds=900,output_cap_bytes=268435456,
        fit_steps=20,latent_classes=2,bindings=hashes),indent=2)+'\n',encoding='utf-8')
    print('E1118 registered; IID2/CHAIN2 complete-word laws, exact original TRAIN inputs/baselines frozen')
if __name__=='__main__':main()
