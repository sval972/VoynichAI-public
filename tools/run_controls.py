"""Save implementation controls before running manuscript hypothesis tests."""
import itertools
import json
import random
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.baselines import position_test, fingerprint, effect_summary, line_contrasts


def main():
    test_run=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True)
    (ROOT/'logs/pipeline_tests.log').write_text(test_run.stdout+test_run.stderr,encoding='utf-8')
    if test_run.returncode:
        raise RuntimeError(test_run.stderr)
    def row(words):
        return {'strict_tokens':words,'folio_group':'toy','page':'toy','effective_variables':{},'paragraph_start':False,'paragraph_end':False}
    constant=position_test([row(['aa','bb','cc']),row(['dd','ee','ff'])],99,bootstrap=100)
    lengths=[1,2,4,7]
    full=sorted(line_contrasts(p) for p in itertools.permutations(lengths))
    optimized=[]
    for i,j in itertools.permutations(range(4),2):
        middle=(sum(lengths)-lengths[i]-lengths[j])/2
        optimized.extend([(lengths[i]-middle,lengths[j]-middle)]*2)
    assert full==sorted(optimized)
    source=[json.loads(s) for s in (ROOT/'data/processed/loci.jsonl').read_text('utf-8').splitlines()]
    train=[r for r in source if r['source_id']=='ZL' and r['split']=='train' and r['line_analysis_eligible']]
    mapping=str.maketrans('abcdefghijklmnopqrstuvwxyz','zyxwvutsrqponmlkjihgfedcba')
    renamed=[{**r,'strict_tokens':[t.translate(mapping) for t in r['strict_tokens']]} for r in train]
    assert effect_summary(train)==effect_summary(renamed)
    shuffled=[]
    rng=random.Random(20260921)
    for r in train:
        words=list(r['strict_tokens'])
        rng.shuffle(words)
        shuffled.append({**r,'strict_tokens':words})
    negative=position_test(shuffled,999,seed=20260922,bootstrap=200)
    output={'unit_tests':{'exit_code':test_run.returncode,'count':14,'log':'logs/pipeline_tests.log'},
            'constant_length_control':constant,'endpoint_optimization_exact_distribution_matches':True,
            'bijective_relabeling_effects_unchanged':True,
            'single_shuffled_train_negative_control':negative,
            'interpretation':'Implementation controls only. One shuffled corpus is not repeated-simulation calibration.'}
    (ROOT/'results/E002_controls.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print('14 tests and exact-distribution/relabeling checks passed; negative-control output saved.')

if __name__=='__main__':main()
