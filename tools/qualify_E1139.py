"""Exact tiny N/K laws and independently bounded source-free phase forecasts."""
import sys,time,json,random,unittest
from pathlib import Path
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.amount_conditioned_lines import AmountBridge
from tools.E1139_amount_oracle import ContextAmountOracle
from src.statistics.productive_q_words import EOS

class Invented:
    glyphs=tuple('abcdefghijklmnopqrstuvxyz')
    first={u:F(1,25) for u in glyphs}
    def row(self,h):return {u:F(1,25) for u in self.glyphs} if h[-1]==' ' else {**{u:F(3,100) for u in self.glyphs},' ':F(1,5),EOS:F(1,20)}

assert not (R/'results/E1139/v1').exists();tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_amount_conditioned_lines.py'));assert tests.wasSuccessful();results={}
for name,cls in (('producer',AmountBridge),('auditor',ContextAmountOracle)):
    t=time.monotonic()
    for i in range(10):p=cls(Invented(),256,64)
    builds=time.monotonic()-t;t=time.monotonic();rng=random.Random(1139)
    for i in range(2000):p.sample(rng,45,8)
    draws=time.monotonic()-t;forecast=1.5*(builds+draws*88023/2000);results[name]=dict(ten_builds_seconds=builds,draws=2000,draw_seconds=draws,forecast_seconds=forecast,feasible=forecast<=750);print(name,results[name],flush=True)
x=dict(sourcefree=True,tests=tests.testsRun,maxN=256,maxK=64,glyph_alphabet=25,native_directory_absent=True,phases=results,forecast_output_bytes=88023*900,feasible=all(r['feasible'] for r in results.values()) and 88023*900<=134217728)
with (R/'data/metadata/E1139_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
