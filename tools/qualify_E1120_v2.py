"""One registered vector qualification; same original synthetic timing gate."""
import json,sys,time,unittest,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.boundary_masks import WordMaskLaw,GraphicGaps,gap_weights
from src.statistics.boundary_masks_v2 import evaluate_mask
from tools.E1120_mask_oracle_v2 import evaluate
def main():
    park=json.loads((R/'data/metadata/E1120_v1_pre_native_park.json').read_text())
    for p,h in park['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_boundary_masks*.py'));assert tests.wasSuccessful()
    lines=[[tuple('aqy'),tuple('qy'),tuple('aya'),tuple('yaq')]]*10
    word=WordMaskLaw(lines,tuple('aqy'));gap=GraphicGaps(lines);stream=tuple(('aqy'*43)[:128]);cuts=tuple(range(6,120,6))
    start=time.monotonic();weights=word.weights(stream);gaplogs=gap_weights(gap.probabilities(stream));build=time.monotonic()-start;timings={}
    for name,function in (('production',evaluate_mask),('scalar',evaluate)):
        start=time.monotonic()
        for _ in range(3):
            for w in (weights,gaplogs):function(w,cuts)
        timings[name]=(time.monotonic()-start)/3
    estimate={name:3000*(value+build) for name,value in timings.items()};ready=all(value<750 for value in estimate.values())
    out=dict(source_free=True,tests=tests.testsRun,synthetic_L=len(stream),synthetic_k=len(cuts)+1,segment_build_seconds=build,
        two_law_seconds_per_line=timings,conservative_3000line_seconds=estimate,feasible=ready,native_data_read=False,
        v1_cost_failure_preserved=True,one_v2_continuation=True,scalar_label_refers_to_independent_vector_oracle=True)
    with (R/'data/metadata/E1120_v2_source_free_qualification.json').open('x',encoding='utf-8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(out,indent=2));assert ready,'PARK entire question: no third implementation'
if __name__=='__main__':main()
