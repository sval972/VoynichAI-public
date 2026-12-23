from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['prepare_LR138_search.py','check_LR138_candidates.py','freeze_LR138_code.py','freeze_LR138_evidence.py','audit_LR138_final.py']:
    s=(R/'tools'/name).read_text(encoding='utf8').replace('LR138','LR141')
    if name=='audit_LR138_final.py':
        assert "x['search_queries']==3" in s;s=s.replace("x['search_queries']==3","x['search_queries']==2")
    with (R/'tools'/name.replace('LR138','LR141')).open('x',encoding='utf8') as f:f.write(s)
print('LR141 retained metadata-record scaffolds created exclusively; no source calls')
