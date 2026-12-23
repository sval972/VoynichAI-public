from pathlib import Path
from fractions import Fraction
import sys,random,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.font_outline_identity import canonical,classify
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E679_code_freeze.json')['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_font_outline_identity.py');assert suite.countTestCases()==18;assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(679);rows=[];counts=collections.Counter()
for i in range(2048):
    em=rng.choice([512,1000,1024,2048]);points=[(rng.randrange(-100,500),rng.randrange(-100,500)) for j in range(3)];record=[('moveTo',(points[0],)),('qCurveTo',tuple(points[1:])),('closePath',())];advance=rng.randrange(100,1000);lsb=rng.randrange(-50,50);width=rng.randrange(100,1000);factor=rng.choice([1,2,4]);other=[(op,tuple((x*factor,y*factor) for x,y in args)) for op,args in record];a=dict(mapping=dict(status='QUALIFIED'),canonical=canonical(record,em,advance,lsb,width));b=dict(mapping=dict(status='QUALIFIED'),canonical=canonical(other,em*factor,advance*factor,lsb*factor,width));variant=i%6
    if variant==1:other[0]=('moveTo',((other[0][1][0][0]+1,other[0][1][0][1]),));b['canonical']=canonical(other,em*factor,advance*factor,lsb*factor,width)
    elif variant==2:b['canonical']=canonical(other,em*factor,advance*factor+1,lsb*factor,width)
    elif variant==3:b['canonical']=canonical(other,em*factor,advance*factor,lsb*factor,width+1)
    elif variant==4:b['mapping']['status']='UNKNOWN'
    elif variant==5:a['canonical']=canonical([],em,advance,lsb,width);b['canonical']=canonical([],em*factor,advance*factor,lsb*factor,width)
    # Independent rational equality is exact; no producer canonicalizer import used here.
    expected=['QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS','OUTLINE_MISMATCH','METRICS_MISMATCH','PDF_WIDTH_MISMATCH','UNQUALIFIED_UNIT_MAPPING_OR_PROGRAM','EMPTY_OUTLINE_RETAINED'][variant];actual=classify(a,b);assert actual==expected;counts[actual]+=1;rows.append(dict(case=i,a=a,b=b,status=actual))
out=Path('results/E679/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_cases.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=18,cases=2048,statuses=dict(counts),no_source_fonts_or_answers_used=True));print(dict(fixtures=18,cases=2048))
