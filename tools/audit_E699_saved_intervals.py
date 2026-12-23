from pathlib import Path
from fractions import Fraction
from collections import Counter
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E699_'+n+'.json')['bindings'])
cfg=load('data/metadata/E699_preregistration.json');original=read('results/E698/v1/QUALIFICATION_V3/all_cases_and_renderings.jsonl.gz');cases=read('results/E699/v1/QUALIFICATION/all_questions_bounds_and_comparisons.jsonl.gz');assert len(cases)==len(original)==1024;nb=nc=0;certs=Counter();audits=[]
def endpoints(r):
    lo=r['lower_integer'];hi=r['upper_integer'];e=r['binary_exponent'];assert type(lo) is int and type(hi) is int and type(e) is int and 0<=lo<=hi;factor=Fraction(2**e) if e>=0 else Fraction(1,2**(-e));return lo*factor,hi*factor
for c,source in zip(cases,original,strict=True):
    assert c['case']==source['case'] and c['model']==source['model'];text=source['observed_letters'];assert c['texts']==dict(ORIGINAL=text,REVERSED=text[::-1],CYCLIC_SHIFT1=text[1:]+text[:1]);expected={};bounds={}
    for variant,s in c['texts'].items():
        mass=result_from_rows(enumerate_renderings(s,c['model']))['marginal_probability'];assert c['exact_marginal_probabilities'][variant]==mass;expected[variant]=Fraction(int(mass['numerator']),int(mass['denominator']))
    assert len(c['bounds'])==18
    for item in c['bounds']:
        variant=item['variant'];bits=item['precision_bits'];r=item['interval'];lo,hi=endpoints(r);assert lo<=expected[variant]<=hi;assert r['precision_bits']==bits and bits in cfg['precisions'] and r['maximum_mantissa_bits']<=bits+1 and r['peak_forward_states']<=2;assert r['no_floating_comparison'] and r['all_rounding_outward'];bounds[variant,bits]=(lo,hi);nb+=1
    assert len(bounds)==18 and len(c['comparisons'])==12
    for item in c['comparisons']:
        bits=item['precision_bits'];variant=item['other_variant'];alo,ahi=bounds['ORIGINAL',bits];blo,bhi=bounds[variant,bits];certificate='GT' if alo>bhi else 'LT' if ahi<blo else 'UNRESOLVED_OVERLAP';sign=(expected['ORIGINAL']>expected[variant])-(expected['ORIGINAL']<expected[variant]);assert certificate==item['certificate'] and sign==item['exact_sign'];assert certificate!='GT' or sign==1;assert certificate!='LT' or sign==-1;certs[certificate]+=1;nc+=1
    audits.append(dict(case=c['case'],all18intervals_contain_exact_values=True,all12comparisons_verified=True))
digest=lambda n:hashlib.sha256(n.to_bytes((n.bit_length()+7)//8,'big')).hexdigest()
stress=load('results/E699/v1/QUALIFICATION/uniform_stress_bounds.json');assert len(stress['model']['alphabet'])==4 and not stress['model']['context_counts']
for q in stress['questions']:
    n=q['length'];value=Fraction(5**(n-1),2**(4*n));lo,hi=endpoints(q['interval']);assert lo<=value<=hi;assert digest(value.numerator)==q['exact_numerator_binary_sha256'] and digest(value.denominator)==q['exact_denominator_binary_sha256'];assert value.numerator.bit_length()==q['exact_numerator_bits'] and value.denominator.bit_length()==q['exact_denominator_bits']
s=load('results/E699/v1/QUALIFICATION/summary.json');assert s['bounds']==nb and s['comparisons']==nc and s['comparison_certificates']==dict(certs);out=Path('results/E699/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);dump(out/'all_case_audits.json',audits);dump(out/'summary.json',dict(all_complete=True,cases=len(cases),bounds=nb,comparisons=nc,comparison_certificates=dict(certs),uniform_stress_questions=len(stress['questions']),all_exact_values_contained=True,zero_wrong_strict_certificates=True,no_producer_interval_DP_or_prior_imports=True,sourcefree_only=True));print(load(out/'summary.json'))
