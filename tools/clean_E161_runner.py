from pathlib import Path
p=Path('tools/run_balanced_multisource_fit.py');s=p.read_text(encoding='utf-8-sig').replace("round_float if False else float(rec['seconds'])", "float(rec['seconds'])");p.write_text(s,encoding='utf-8')
