from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from fractions import Fraction
import sys,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E701_independent_matrix_prior import MatrixSpacePrior
from tools.E701_independent_space_replay import replay_space,endpoints
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows
from tools.E696_independent_search import decoded
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E701_'+n+'.json')['bindings'])
cases=read('results/E701/v1/QUALIFICATION/all_cases_exact_maps_and_search_traces.jsonl.gz');assert len(cases)==512;audits=[];misses=[];keys_count=renderings=proposals=found=0;maxerror=0.0
frac=lambda r:Fraction(int(r['numerator']),int(r['denominator']))
for case in cases:
    counts=defaultdict(Counter)
    for s in case['training_strings']:
        history=['<BOS>','<BOS>']
        for c in list(s)+['<EOS>']:counts[tuple(history[-2:])][c]+=1;history.append(c)
    expected=[dict(context=list(ctx),outcomes=[[c,n] for c,n in sorted(v.items())],total=sum(v.values())) for ctx,v in sorted(counts.items())];assert expected==case['model']['context_counts'];columns=sorted(set(case['units']));A=len(case['alphabet']);n=len(columns);legal=[k for k in product(range(A),repeat=n) if len(set(k))==n];assert len(legal)==len(case['all_keys_exact_marginals']);exact={};matrix=MatrixSpacePrior(case['model'])
    for key,record in zip(legal,case['all_keys_exact_marginals'],strict=True):
        text=decoded(case['units'],case['alphabet'],columns,key);assert record['key_indices']==list(key) and record['projected_text']==text;allrows=enumerate_renderings(text,case['model']);value=frac(result_from_rows(allrows)['marginal_probability']);assert value==frac(record['exact_marginal']) and record['renderings']==len(allrows);exact[key]=value;renderings+=len(allrows);keys_count+=1;assert abs(matrix.log_mass(text)-(math.log(value.numerator)-math.log(value.denominator)))<1e-10
    r=case['search_result'];audit=replay_space(case['units'],case['alphabet'],case['model'],r);proposals+=audit['proposal_count'];maxerror=max(maxerror,audit['maximum_log_delta_discrepancy']);retained={tuple(c['key_indices']) for c in r['retained_candidates']};best=max(exact[k] for k in retained);globalbest=max(exact.values());truebest={k for k in retained if exact[k]==best};frontier={tuple(c['key_indices']) for c in r['possible_best_retained']};assert truebest<=frontier;assert len(frontier)!=1 or frontier==truebest;assert best==frac(case['best_retained_exact']) and globalbest==frac(case['global_exhaustive_best']);success=best==globalbest;assert success==case['found_global_optimum'];found+=int(success)
    if not success:misses.append(dict(case=case['case'],best_retained=case['best_retained_exact'],exhaustive_global=case['global_exhaustive_best']))
    audits.append(dict(case=case['case'],all_models_exact_maps_proposals_bounds_and_frontier_verified=True,exact_optimum_found=success))
for c in read('results/E698/v1/QUALIFICATION_V3/all_cases_and_renderings.jsonl.gz'):
    value=frac(c['producer_exact']['marginal_probability']);assert abs(MatrixSpacePrior(c['model']).log_mass(c['observed_letters'])-(math.log(value.numerator)-math.log(value.denominator)))<1e-10
matrixreport=load('results/E701/v1/QUALIFICATION/matrix_qualification.json')
for s in matrixreport['uniform_stresses']:
    n=s['length'];expected=(n+1)*math.log(.25)+(n-1)*math.log1p(.25);assert abs(s['actual']-expected)<1e-10
s=load('results/E701/v1/QUALIFICATION/summary.json');assert s['full_keys']==keys_count and s['exhaustive_renderings']==renderings and s['search_proposals']==proposals and s['global_optimum_found_cases']==found and s['global_optimum_missed_cases']==len(misses)
out=Path('results/E701/v1/AUDIT');out.mkdir(parents=True,exist_ok=False);dump(out/'all_case_audits.json',audits);dump(out/'preserved_heuristic_misses.json',misses);dump(out/'summary.json',dict(all_complete=True,cases=len(cases),full_keys=keys_count,renderings=renderings,independent_proposals=proposals,exact_optima_found=found,heuristic_misses=len(misses),maximum_replay_delta_discrepancy=maxerror,all_retained_exact_best_keys_in_frontiers=True,prior1024matrix_cases_and_uniform_stresses_rechecked=True,no_producer_search_or_boundaryDP_imports=True,sourcefree_only=True));print(load(out/'summary.json'))
