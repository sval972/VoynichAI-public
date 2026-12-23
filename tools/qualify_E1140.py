"""Source-free role/count identities and fixed two-role phase forecast."""
import sys,time,json,math,unittest
from pathlib import Path
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.causal_onset import OnsetHarmonics,raw_score
from tools.E1140_onset_oracle import OnsetNeumann
from src.statistics.productive_q_words import START,EOS

class Invented:
    glyphs=tuple('abcdefghijklmnopqrstuvxyz');first={u:F(1,25) for u in glyphs}
    def __init__(self):
        self.rows={r:{**{u:(F(11,20) if r=='FIRST' else F(3,5))/25 for u in self.glyphs},' ':F(7,20) if r=='FIRST' else F(3,10),EOS:F(1,10)} for r in ('FIRST','BODY')};self.sp={u:F(1,25) for u in self.glyphs}
    def row(self,role,h):return self.sp if h[-1]==' ' else self.rows[role]
    def global_row(self,h):return self.row('BODY',h)

def independent_raw(law,line):
    firstspace=line.index(' ');h=(START,line[0]);terms=[math.log(float(law.first[line[0]]))]
    for index,u in enumerate([*line[1:],EOS],start=1):role='FIRST' if index<=firstspace else 'BODY';terms.append(math.log(float(law.row(role,h)[u])));h=(h[-1],u)
    return math.fsum(terms)

assert not (R/'results/E1140/v1').exists();tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_causal_onset.py'));assert tests.wasSuccessful();results={};line=' '.join(['abcde']*8);assert len(line.replace(' ',''))==40 and len(line.split(' '))==8
for label,cls,scorer in (('producer',OnsetHarmonics,raw_score),('auditor',OnsetNeumann,independent_raw)):
    t=time.monotonic()
    for _ in range(10):
        law=Invented();h=cls(law)
        for k in range(1,65):h.word_log(k)
    builds=time.monotonic()-t;t=time.monotonic()
    for _ in range(2000):scorer(law,line)
    scoring=time.monotonic()-t;forecast=1.5*(builds+scoring*2257/2000);results[label]=dict(ten_two_role_kernels_maxK64_seconds=builds,lines=2000,glyphs_per_line=40,words_per_line=8,score_seconds=scoring,forecast_seconds=forecast,feasible=forecast<=750);print(label,results[label],flush=True)
x=dict(sourcefree=True,tests=tests.testsRun,glyph_alphabet=25,maxK=64,native_directory_absent=True,phases=results,forecast_output_bytes=2257*12000,feasible=all(p['feasible'] for p in results.values()) and 2257*12000<=33554432)
with (R/'data/metadata/E1140_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
