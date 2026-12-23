"""Exclusive source-free specialization; preserve all old code."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for old,new in [('run_E787.py','run_E788.py'),('run_E787_network_authorized.py','run_E788_network_authorized.py'),('audit_E787.py','audit_E788.py'),('qualify_E787_supervisor.py','qualify_E788_supervisor.py')]:
    t=(R/'tools'/old).read_text(encoding='utf8').replace('E787','E788')
    if new=='qualify_E788_supervisor.py':t=t.replace("title='Stenographiesystem'","title='Stenograph Mittelalter'")
    if new=='audit_E788.py':
        t=t.replace('for value,expected in q[\'title_cases\']:assert lead(value)==expected',"for c in q['lead_cases']:assert lead(c['record'])==c['expected']")
        # Unchanged identity/JSON gates remain in E787 reference, re-exported by E788.
    with (R/'tools'/new).open('x',encoding='utf8') as f:f.write(t)
print('E788 retained-scaffold specializations written exclusively, no source/network')
