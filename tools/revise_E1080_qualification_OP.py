from pathlib import Path
R=Path(__file__).resolve().parents[1]
def create(p,t):
    with(R/p).open('x',encoding='utf8',newline='\n')as f:f.write(t)
t=(R/'tools/qualify_E1080.py').read_text().replace("root=io.BASE+'/qualification'", "root=io.BASE+'/qualification/v2'")
t=t.replace("del obj['items'][2]['label'];test(obj,False)","del obj['items'][2]['label'];test(obj,None,'PAIR_UNASSESSED')\nobj=manifest();obj['items'][1]['label']={'en':['other']};obj['items'][2]['items']=[];test(obj,False,'PAIR_LABEL_ABSENT_IN_COMPLETE_INVENTORY')")
t=t.replace("'disagreement','ledger_missing'", "'disagreement','ledger_only_disagreement','ledger_missing'")
t=t.replace("fault.endswith(':disagreement')", "(fault.endswith(':disagreement')or fault.endswith(':ledger_only_disagreement'))")
t=t.replace('process_faults=16','process_faults=18')
create('tools/qualify_E1080_v2.py',t)
p=R/'tools/E1080_worker.py';old=p.read_text();create('tools/E1080_worker_prequalification_v1.py',old)
t=old.replace("if fault=='disagreement'and projection is not None:","if fault=='ledger_only_disagreement'and projection is not None:\n projection=__import__('copy').deepcopy(projection);projection['target_decision_ledgers'][1]['projection']['canvas_label_ledger'][0]['width']=101\nif fault=='disagreement'and projection is not None:")
p.write_text(t,encoding='utf8',newline='\n')
p=R/'tools/E1080_lifecycle.py';old=p.read_text();create('tools/E1080_lifecycle_prequalification_v1.py',old);p.write_text(old.replace('OP_E1080_qualification_v1','OP_E1080_qualification_v2'),encoding='utf8',newline='\n')
create('experiments/E1080_OWNED_QUALIFICATION_REVISION.md','''# E1080 — Owned qualification revision before actual input

The original qualification stopped at a wrong fixture expectation: one target
label was absent and another canvas label missing, so neither target had a
complete-label absence. Both implementations returned the registered unknown
answer. Preserve the original code, failed guard and owned fixture bytes.

Fresh v2 uses a nested fixture namespace, expects unknown for that case, and adds
a complete-inventory absence combined with unsupported painting to check False
precedence. A new owned-only ledger disagreement fault changes a private ledger
field without changing the public summary, tested in both actor positions. No
selector, scientific outcome rule, actual source, target, cap or image is changed.
The lifecycle now requires the fresh v2 qualification guard before freezing.
''')
print('E1080 fresh owned v2 qualification prepared; no cached-source parse.')
