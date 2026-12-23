"""Register metadata/eligible-TRAIN selection only, before its implementation/run."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1119_SPACE_PRESSURE_SELECTION_PROTOCOL.md','experiments/20261027_POST_E1118_CANDIDATE_DECISION.md',
        'tools/prepare_E1119_selection.py','results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json',
        'data/metadata/folio_split.json','data/metadata/yale_canvases.json']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),selection_only=True,retrieval_or_page_reading_registered=False,
        before_new_selector=True,phase_seconds=60,output_cap_bytes=33554432,
        bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1119_selection_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1119 TRAIN selection registered; image phase still unregistered/closed')
if __name__=='__main__':main()
