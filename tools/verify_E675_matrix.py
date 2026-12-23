from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E675_independent_modular import verify
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E675_'+n+'.json')['bindings'])
check_guard('E675_AUTHENTIC_MODULAR_MATRIX');out=Path('results/E675/v1/ANALYSIS');s=load(out/'summary.json');assert s['status']=='COMPLETE' and s['questions']==4;m=load('results/E675/v1/INPUT/count_matrices.json');ledger=list(read('results/E675/v1/INPUT/all_body_pair_count_ledger.jsonl.gz'));details=[];counts=collections.Counter()
for path,q in zip(s['question_paths'],load('results/E675/v1/INPUT/questions.json'),strict=True):
    c=load(path);assert c['question']==q;r=c['result'];B=m['answers'][q['answer_view']]['B'];verify(m['A'],B,q['prime'],r);counts[r['status']]+=1
    d=dict(question=q,status=r['status'],rows_processed=r['rows_processed'])
    if r['certificate']:
        h=r['certificate'];d['output_character']=m['answers'][q['answer_view']]['alphabet'][h['output_column']];d['certificate_source_terms']=[dict(row_index=i,coefficient=weight,parent_pair=ledger[i]['parent_pair']) for i,weight in h['row_coefficients']]
    details.append(d)
assert dict(counts)==s['counts'];dump(out/'independent_audit.json',dict(all_complete=True,questions=4,counts=dict(counts),details=details,no_elimination_producer_import=True,exact_all_source_column_nullity_and_answer_residue_checked=True,no_codebook_or_historical_cause_inferred=True));print(dict(counts=dict(counts)))
