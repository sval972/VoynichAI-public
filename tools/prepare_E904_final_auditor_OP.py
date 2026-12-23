"""Extract a pure independently testable final case checker before any real run."""
from pathlib import Path
import sys
import ast
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now,local
path='tools/final_E904.py'
old=local(path).read_bytes()
assert not local('data/metadata/E904_code_freeze.json').exists() and not local('results/E904/v1/run').exists()
archive='results/E904/v1/pre_freeze_editions/final_before_pure_auditor.py.bin'
local(archive).parent.mkdir(parents=True,exist_ok=True)
with local(archive).open('xb')as f:f.write(old)
s=old.decode('utf8')
start=s.index('        verification=[]\n')
end=s.index('        predicted=all',start)
body='\n'.join(line[8:] for line in s[start:end].rstrip().split('\n'))
body=body.replace("assert role['original_model_role_index']==index", "assert type(role['original_model_role_index'])is int and role['original_model_role_index']==index")
body=body.replace("cases=role['cases']", """cases=role['cases']
    assert len(role['full_menu_baseline'])==8
    for k,baseline in enumerate(role['full_menu_baseline']):
        assert baseline['source_row_index']==k and baseline['source_truth']==a['class_order'][k%4] and baseline['condition']==('RAW'if k<4 else'MASKED') and baseline['full_menu_correct_and_accepted']is True
    assert [g['metric']for g in role['confidence_gaps']]==['max_cosine','margin']""")
body=body.replace("for c in cases:\n", """for c in cases:
        assert type(c['source_row_index'])is int and type(c['omitted_label'])is int and type(c['source_truth'])is int
        assert c['case_id']==f"role{index}/omit{c['omitted_label']}/row{c['source_row_index']}" and c['original_model_role_index']==index
""")
body=body.replace("r=c['rank']", "r=c['rank']\n        assert type(r['max_cosine'])is float and type(r['margin'])is float")
body=body.replace("assert counts==role['counts']", "assert all(type(n)is int for n in role['counts'].values())\n    assert counts==role['counts']")
header="""\"\"\"Pure source/case/decision/count/gap audit; no producer or reference imports.\"\"\"
def audit_cases(source,a):
    assert len(source)==len(a['roles'])==2
    assert a['class_order']==[361,362,363,364] and all(type(x)is int for x in a['class_order'])
    assert type(a['original_margin'])is float and a['original_margin']==1e-7 and a['physical_images']==4
"""
helper=header+'\n'.join('    '+line if line else '' for line in body.split('\n'))+'\n    return verification\n'
ast.parse(helper)
with local('tools/E904_audit_cases.py').open('xb')as f:f.write(helper.encode('utf8'))
s=s[:start]+'        verification=audit_cases(source,a)\n'+s[end:]
needle='from tools.E904_io import read,write,sha,now,local,permit,guard,REG,FREEZE,BASE\n'
assert s.count(needle)==1
s=s.replace(needle,needle+'from tools.E904_audit_cases import audit_cases\n',1)
ast.parse(s)
local(path).write_bytes(s.encode('utf8'))
write('data/metadata/E904_final_auditor_build.json',dict(utc=now(),
    before_real_run_and_freeze=True,prior_unexecuted_source_archive=archive,
    prior_source_SHA256=sha(archive),new_final_SHA256=sha(path),
    pure_auditor_SHA256=sha('tools/E904_audit_cases.py'),
    scientific_case_checks_extracted_for_owned_countercorruption_tests=True,
    source_value_bits_role_count_case_IDs_metric_set_and_count_types_explicit=True,
    producer_reference_and_preexisting_qualification_unchanged=True))
print('E904 independent case auditor made pure/testable before freeze; original unexecuted source preserved.')
