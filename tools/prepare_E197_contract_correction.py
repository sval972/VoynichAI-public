from pathlib import Path
p=Path('tools/run_E197_context_learning.py');t=p.read_text(encoding='utf8');t=t.replace("for kind in ('coarse','pixel')", "for kind in ('near','wide')");p.write_text(t,encoding='utf8')
p=Path('tools/verify_E197_context_learning.py');t=p.read_text(encoding='utf8');t=t.replace("for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p", "assert sha(r['protocol'])==r['sha256']\nfor p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p");p.write_text(t,encoding='utf8')
