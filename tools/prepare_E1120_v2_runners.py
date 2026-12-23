"""Create explicit v2 orchestration paths; retain every v1 file unchanged."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def main():
    park=json.loads((R/'data/metadata/E1120_v1_pre_native_park.json').read_text())
    for p,h in park['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
    for kind in ('run','audit'):
        old=R/f'tools/{kind}_E1120.py';new=R/f'tools/{kind}_E1120_v2.py';assert not new.exists()
        text=old.read_text(encoding='utf-8')
        for a,b in [('results/E1120/v1','results/E1120/v2'),('data/metadata/E1120_code_freeze.json','data/metadata/E1120_v2_code_freeze.json'),
            ('results/E1120/production_output_freeze.json','results/E1120/v2_production_output_freeze.json'),
            ('tools/run_E1120.py','tools/run_E1120_v2.py'),('tools/audit_E1120.py','tools/audit_E1120_v2.py'),
            ('tools/qualify_E1120.py','tools/qualify_E1120_v2.py'),('data/metadata/E1120_source_free_qualification.json','data/metadata/E1120_v2_source_free_qualification.json')]:
            text=text.replace(a,b)
        if kind=='run':
            a='from src.statistics.boundary_masks import WordMaskLaw,GraphicGaps,stream_cuts,gap_weights,evaluate_mask,prepare_lines'
            assert text.count(a)==1;text=text.replace(a,'from src.statistics.boundary_masks import WordMaskLaw,GraphicGaps,stream_cuts,gap_weights,prepare_lines\nfrom src.statistics.boundary_masks_v2 import evaluate_mask')
            a="    for p,h in reg['bindings'].items():assert sha(p)==h,p"
            assert text.count(a)==1;text=text.replace(a,a+"\n    for packet in ('data/metadata/E1120_v1_pre_native_park.json','data/metadata/E1120_v2_preregistration.json'):\n        for p,h in load(packet)['bindings'].items():assert sha(p)==h,p\n    assert not (R/'results/E1120/v1').exists()\n    assert not load('data/metadata/E1120_source_free_qualification.json')['feasible']")
            text=text.replace("pattern='test_boundary_masks.py'","pattern='test_boundary_masks*.py'")
            a="    write('data/metadata/E1120_v2_code_freeze.json'"
            assert text.count(a)==1;text=text.replace(a,"    paths+=['src/statistics/boundary_masks_v2.py','tools/E1120_mask_oracle_v2.py','tests/test_boundary_masks_v2.py',\n        'data/metadata/E1120_v1_pre_native_park.json','data/metadata/E1120_v2_preregistration.json',\n        'experiments/E1120_V2_VECTOR_EXECUTION_ADDENDUM.md','tools/prepare_E1120_v2_runners.py']\n"+a)
        else:
            a='from tools.E1120_mask_oracle import WordOracle,gap_counts,gap_probabilities,graphic_weights,evaluate,cuts_for'
            assert text.count(a)==1;text=text.replace(a,'from tools.E1120_mask_oracle import WordOracle,gap_counts,gap_probabilities,graphic_weights,cuts_for\nfrom tools.E1120_mask_oracle_v2 import evaluate')
            a="for packet in (reg,load('data/metadata/E1120_v2_code_freeze.json'),load('results/E1120/v2_production_output_freeze.json')):"
            assert text.count(a)==2;text=text.replace(a,"for packet in (reg,load('data/metadata/E1120_v1_pre_native_park.json'),load('data/metadata/E1120_v2_preregistration.json'),load('data/metadata/E1120_v2_code_freeze.json'),load('results/E1120/v2_production_output_freeze.json')):")
        text=text.replace('Frozen E1120 TRAIN','Frozen E1120 v2 TRAIN').replace('Independent E1120 source','Independent E1120 v2 source')
        with new.open('x',encoding='utf-8') as f:f.write(text)
    print('Created v2 runners with unchanged model/count/evidence laws; all v1 identities intact')
if __name__=='__main__':main()
