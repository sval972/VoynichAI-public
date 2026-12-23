"""No native I/O: preserve first freeze and bind required original-line receipts."""
import sys,unittest,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1166_io import *

def main():
    assert not (R/'results/E1166/v1').exists()
    test=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_local_composition_position.py'));assert test.wasSuccessful()
    oldcode=load('logs/research_run_20261026/E1166_prefreeze_E1166_code_freeze.json');oldreg=load('logs/research_run_20261026/E1166_prefreeze_E1166_preregistration.json')
    extra=['data/metadata/E1166_prefreeze_output_correction.json','logs/research_run_20261026/E1166_prefreeze_E1166_work.py','logs/research_run_20261026/E1166_prefreeze_E1166_code_freeze.json','logs/research_run_20261026/E1166_prefreeze_E1166_preregistration.json','tools/finalize_E1166_prefreeze_output_correction.py']
    code=dict(oldcode,bindings={p:sha(p) for p in oldcode['bindings']},output_receipt_correction_before_native=True);code['bindings'][extra[-1]]=sha(extra[-1])
    # Original bytes above remain immutable; current launch names intentionally revised before data.
    (R/'data/metadata/E1166_code_freeze.json').write_text(json.dumps(code,separators=(',',':'))+'\n',encoding='utf-8')
    reg=dict(oldreg,utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in oldreg['bindings']},output_receipt_correction_before_native=True)
    reg['bindings'].update({p:sha(p) for p in extra})
    (R/REG).write_text(json.dumps(reg,separators=(',',':'))+'\n',encoding='utf-8');authorize();print('E1166READY corrected output receipt/no native hash/read',flush=True)
if __name__=='__main__':main()
