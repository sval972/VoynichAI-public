from pathlib import Path
from collections import Counter
from fractions import Fraction
import sys,unittest,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.exact_char_prior import fit_prior
from src.statistics.scaled_boundary_interval import ScaledBoundaryInterval,interval_fractions,compare_intervals
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E699_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_scaled_boundary_interval.py');assert suite.countTestCases()==27 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();cfg=load('data/metadata/E699_preregistration.json');cases=read('results/E698/v1/QUALIFICATION_V3/all_cases_and_renderings.jsonl.gz');rows=[];certificates=Counter();bounds_count=0;comparisons=0
for c in cases:
    text=c['observed_letters'];texts=dict(ORIGINAL=text,REVERSED=text[::-1],CYCLIC_SHIFT1=text[1:]+text[:1]);truth={};expected={};bounds={};engine=ScaledBoundaryInterval(c['model'])
    for variant,letters in texts.items():
        rec=result_from_rows(enumerate_renderings(letters,c['model']))['marginal_probability'];truth[variant]=rec;expected[variant]=Fraction(int(rec['numerator']),int(rec['denominator']))
        for bits in cfg['precisions']:
            b=engine.bound(letters,bits);lo,hi=interval_fractions(b);assert lo<=expected[variant]<=hi;assert b['maximum_mantissa_bits']<=bits+1;bounds[variant,bits]=b;bounds_count+=1
    checks=[]
    for bits in cfg['precisions']:
        for variant in ['REVERSED','CYCLIC_SHIFT1']:
            cert=compare_intervals(bounds['ORIGINAL',bits],bounds[variant,bits]);sign=(expected['ORIGINAL']>expected[variant])-(expected['ORIGINAL']<expected[variant]);assert cert!='GT' or sign==1;assert cert!='LT' or sign==-1;certificates[cert]+=1;comparisons+=1;checks.append(dict(precision_bits=bits,other_variant=variant,certificate=cert,exact_sign=sign))
    rows.append(dict(case=c['case'],model=c['model'],texts=texts,exact_marginal_probabilities=truth,bounds=[dict(variant=variant,precision_bits=bits,interval=bounds[variant,bits]) for variant in texts for bits in cfg['precisions']],comparisons=checks))
uniform=fit_prior([],2,['A',' ']);p=Fraction(1,4);stress=[]
digest=lambda n:hashlib.sha256(n.to_bytes((n.bit_length()+7)//8,'big')).hexdigest()
for length in cfg['stress_lengths']:
    value=p**(length+1)*(1+p)**(length-1);engine=ScaledBoundaryInterval(uniform)
    for bits in cfg['precisions']:
        b=engine.bound('A'*length,bits);lo,hi=interval_fractions(b);assert lo<=value<=hi;stress.append(dict(length=length,precision_bits=bits,interval=b,exact_numerator_bits=value.numerator.bit_length(),exact_denominator_bits=value.denominator.bit_length(),exact_numerator_binary_sha256=digest(value.numerator),exact_denominator_binary_sha256=digest(value.denominator),relative_interval_width_upper=dict(numerator=str(b['upper_integer']-b['lower_integer']),denominator=str(b['upper_integer']))))
out=Path('results/E699/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_questions_bounds_and_comparisons.jsonl.gz',rows);dump(out/'uniform_stress_bounds.json',dict(model=uniform,questions=stress));dump(out/'summary.json',dict(all_complete=True,fixtures=27,cases=len(cases),text_variants=3,precisions=cfg['precisions'],bounds=bounds_count,comparisons=comparisons,comparison_certificates=dict(certificates),wrong_strict_certificates=0,uniform_stress_questions=len(stress),all_exact_values_contained=True,no_actual_source_or_native_use=True));print(load(out/'summary.json'))
