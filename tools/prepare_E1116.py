"""Register fixed-prediction unseen-base transfer diagnostic."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'data/metadata/E1116_preregistration.json';assert not out.exists()
    prior=json.loads((ROOT/'results/E1112/manifest.json').read_text())['bindings']
    paths=[]
    for config in ('ZL_EVA','ZL_STA','IT_EVA','IT_STA'):
        for fold in range(5):
            paths += [f'results/E1112/v1/{config}/model_fold{fold}.json.gz',f'results/E1112/v1/{config}/predictions_fold{fold}.json.gz']
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    assert all(prior[p]==h for p,h in hashes.items())
    for p in ('experiments/E1116_UNSEEN_BASE_TRANSFER_PROTOCOL.md','tools/prepare_E1116.py',
        'results/E1112/manifest.json','results/E1112/v1/summary.json','results/E1112/v1/audit.json',
        'data/metadata/E005_development_folds.json','data/metadata/folio_split.json',
        'results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','tools/E1112_word_oracle.py'):
        hashes[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    out.write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),before_classification=True,
        no_refitting=True,TRAIN_only=True,phase_seconds=600,output_cap_bytes=33554432,bindings=hashes),indent=2)+'\n',encoding='utf-8')
    print('E1116 registered; immutable full-word predictions/counts, no model fitting')
if __name__=='__main__':main()
