"""Seal the parked selection result; no additional source or image access."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def main():
    for packet in ('data/metadata/E1119_selection_preregistration.json','data/metadata/E1119_selection_code_freeze.json','results/E1119/selection_output_freeze.json'):
        for p,h in load(packet)['bindings'].items():assert sha(p)==h,p
    assert load('results/E1119/selection_audit.json')['identity_enumeration_PASS']
    assert load('results/E1119/selection.json')['outcome']=='UNASSESSABLE_PAIR_SUPPORT'
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1119').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1119_selection_preregistration.json','data/metadata/E1119_selection_code_freeze.json',
        'reports/E1119_SPACE_PRESSURE_FEASIBILITY_REPORT.md','tools/finalize_E1119_selection.py',
        'logs/research_run_20261026/E1119_selection_qualification.log','logs/research_run_20261026/E1119_selection_production.log',
        'logs/research_run_20261026/E1119_selection_audit.log']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),outcome='UNASSESSABLE_PAIR_SUPPORT',exact_panel='PARKED',
        no_images=True,no_retrieval_or_page_reading_registration=True,no_gate_relaxation=True,
        bindings={p:sha(p) for p in sorted(paths)})
    with (R/'results/E1119/manifest.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    for p,h in value['bindings'].items():assert sha(p)==h,p
    print('E1119 parked selection seal verified',len(paths),'artifacts; image phase never opened')
if __name__=='__main__':main()
