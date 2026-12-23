"""Register derived TRAINphysical wholeform selection, no image/source retrieval."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1130_WORD_FORM_SELECTION_PROTOCOL.md','experiments/20261031_CYCLE6_PHYSICAL_FORM_DECISION.md','tools/prepare_E1130_selection.py',
        'results/E1122/manifest.json','results/E1126/manifest.json','results/E1129/manifest.json','data/metadata/folio_split.json','data/metadata/yale_canvases.json',
        'src/statistics/space_pressure_selection.py','tools/E1124_inputs.py']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_selector_and_native_panel_counts=True,selection_only=True,retrieval_or_page_reading_registered=False,
        derived_TRAIN_only=True,phase_seconds=60,output_cap_bytes=33554432,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1130_selection_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1130 selection registered only; no retrieval or page reading authority')
if __name__=='__main__':main()
