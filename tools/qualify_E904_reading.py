from pathlib import Path
import sys
import copy
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E904_io import read,write,BASE
from tools.E904_producer import analyze
from tools.E904_reader import render
fixture=read(BASE+'/qualification/owned_valid.json')
source=copy.deepcopy(fixture['source_document'])
for worker in source['value']['baseline']['worker_checks']:
    for i,row in enumerate(worker['F64']['rows'][:8]):
        row['scores']=[0.75 if j==i%4 else 0.25 for j in range(4)]
result=analyze(source,fixture['configuration'])
assert result['prediction_pass']is False and all(r['counts']['unknown_accepted']==0 for r in result['roles'])
text=render(dict(P0='PASS_SCOPED_PROVENANCE',P1='NO_UNKNOWN_ACCEPTANCE_IN_FIXED_CONTROL',
    prediction_pass=False,all_owned_children_ended=True,analysis=result))
assert len(text)<=12000 and 'remaining_scores'not in text and 'source_row_index'not in text
write(BASE+'/reading_qualification.json',dict(status='PASS',owned_all_unknown_tie_case=True,
    maximal_tied_extrema_case_ids_scalars=len(text),summary_cap=12000,
    full_raw_scores_or_case_table_not_rendered=True,no_real_retained_score_analysis=True))
print('E904 tied-unknown refusal and bounded derived-summary fixture PASS.')
