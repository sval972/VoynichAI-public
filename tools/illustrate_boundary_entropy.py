"""Algebraic boundary example; no manuscript data or new fitted result."""
import hashlib,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.matched_controls import gram_counts,profile_counts
rows=[]
for copies in [1,1000]:
    result=profile_counts(gram_counts(['aab']*copies))
    expected=1-(-(2/3)*math.log2(2/3)-(1/3)*math.log2(1/3))
    assert abs(result['h2_difference']-expected)<1e-12
    assert abs(result['h2_paired_context']-1)<1e-12
    rows.append({'copies':copies,**result})
output={'scope':'Post-run algebraic explanation using only synthetic aab tokens; not a new manuscript analysis or a change to E004b v1.',
 'explanation':'All-position unigram entropy differs from the marginal entropy of characters with an in-token successor. This persists as the token is repeated; it is not only finite-sample bias.',
 'examples':rows,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'statistics_code_sha256':hashlib.sha256((ROOT/'src/statistics/matched_controls.py').read_bytes()).hexdigest()}
p=ROOT/'results/E004b/boundary_estimator_example.json'
assert not p.exists()
p.write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'examples':rows},indent=2))
