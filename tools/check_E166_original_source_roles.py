from pathlib import Path
p=Path('tools/verify_E166_CAL_transport.py');s=p.read_text(encoding='utf-8');s=s.replace("rec['role']=='CAL' and not rec['pixels_visually_reviewed']", "rec['role']=='CAL' and rec['original_author_role']==z['source']['author_role']=='train' and not rec['pixels_visually_reviewed']");p.write_text(s,encoding='utf-8');compile(s,str(p),'exec')
