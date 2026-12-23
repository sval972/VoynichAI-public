from pathlib import Path
from fractions import Fraction
import sys,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E679_qualification_freeze.json')['bindings']);check_guard('E679_OUTLINE_IDENTITY_QUALIFICATION');saved=read('results/E679/v1/QUALIFICATION/all_cases.jsonl.gz');assert len(saved)==2048;rng=random.Random(679);questions=[]
def rational(x,n=1):
    value=Fraction(str(x))/n;return [value.numerator,value.denominator]
def independent(record,em,adv,lsb,width):
    commands=[[op,[[rational(x,em),rational(y,em)] for x,y in points]] for op,points in record]
    return dict(commands=commands,advance=rational(adv,em),left_side_bearing=rational(lsb,em),pdf_width=rational(width),nonempty=bool(record))
for i,case in enumerate(saved):
    em=rng.choice([512,1000,1024,2048]);points=[(rng.randrange(-100,500),rng.randrange(-100,500)) for j in range(3)];rec=[('moveTo',(points[0],)),('qCurveTo',tuple(points[1:])),('closePath',())];adv=rng.randrange(100,1000);lsb=rng.randrange(-50,50);width=rng.randrange(100,1000);factor=rng.choice([1,2,4]);other=[(op,tuple((x*factor,y*factor) for x,y in args)) for op,args in rec];badv=adv*factor;blsb=lsb*factor;bwidth=width;v=i%6
    if v==1:other[0]=('moveTo',((other[0][1][0][0]+1,other[0][1][0][1]),))
    elif v==2:badv+=1
    elif v==3:bwidth+=1
    elif v==5:rec=[];other=[]
    a=independent(rec,em,adv,lsb,width);b=independent(other,em*factor,badv,blsb,bwidth);assert case['a']['canonical']==a and case['b']['canonical']==b
    if v==4:expected='UNQUALIFIED_UNIT_MAPPING_OR_PROGRAM'
    elif not a['nonempty'] or not b['nonempty']:expected='EMPTY_OUTLINE_RETAINED'
    elif a['commands']!=b['commands']:expected='OUTLINE_MISMATCH'
    elif (a['advance'],a['left_side_bearing'])!=(b['advance'],b['left_side_bearing']):expected='METRICS_MISMATCH'
    elif a['pdf_width']!=b['pdf_width']:expected='PDF_WIDTH_MISMATCH'
    else:expected='QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS'
    assert expected==case['status'];questions.append(dict(case=i,record_a=rec,em_a=em,advance_a=adv,lsb_a=lsb,pdfwidth_a=width,record_b=other,em_b=em*factor,advance_b=badv,lsb_b=blsb,pdfwidth_b=bwidth,mapping_b_qualified=v!=4,independent_status=expected))
savegz(Path('results/E679/v1/QUALIFICATION/reconstructed_raw_questions.jsonl.gz'),questions);dump(Path('results/E679/v1/QUALIFICATION/independent_audit.json'),dict(all_complete=True,cases=2048,independent_fraction_and_raw_question_replay=True,no_producer_canonicalizer_or_comparator_imported=True,original_runner_expected_variants_not_independent_code=True));print(dict(all_complete=True,cases=2048))
