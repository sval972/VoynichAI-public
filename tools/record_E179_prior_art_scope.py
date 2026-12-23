from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
sources=load('data/metadata/E179_prior_art_leads_v1.json');scope=[]
for z in sources:
 assert sha(z['path'])==z['sha256'];raw=Path(z['path']).read_text(encoding='utf-8');title=re.findall(r'<title[^>]*>([\s\S]*?)</title>',raw,re.I);scope.append(dict(name=z['name'],status=z['status'],path=z['path'],sha256=z['sha256'],HTML_title=title,consultation=z['scope'],full_article_read=False,HTTP200_not_full_text_confirmation=True))
dump(Path('data/metadata/E179_prior_art_consultation_scope.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),records=scope,Blackwell_MacQueen_full_text_unavailable=True,finite_exchangeability_identity_rederived_not_novel=True));print([dict(name=z['name'],title=z['HTML_title']) for z in scope])
