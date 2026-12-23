from pathlib import Path
from datetime import datetime,timezone
import urllib.request,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
O=Path('data/raw/LR003_abstract_sources');assert not O.exists();O.mkdir(parents=True);sources=[]
for name,url in [('topic_model_2021_v1','https://arxiv.org/abs/2107.02858v1'),('pastiche_2026_v1','https://arxiv.org/abs/2609.20835v1')]:
 req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI research provenance review/1.0'})
 with urllib.request.urlopen(req,timeout=30) as response:
  raw=response.read(512001);assert len(raw)<=512000 and response.status==200;p=O/(name+'.response');p.write_bytes(raw);sources.append(dict(url=url,final_url=response.url,status=response.status,path=p.as_posix(),bytes=len(raw),sha256=sha(p),retrieved_utc=datetime.now(timezone.utc).isoformat(),headers=dict(response.headers),scope='primary abstract and metadata only; no PDF/figures/corpus acquired'))
dump(Path('data/metadata/LR003_abstract_sources.json'),sources);dump(Path('data/metadata/LR003_search_context.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),queries=['Voynich Montemurro Zanette keywords co-occurrence 2013 information theoretic analysis','Voynich manuscript topic structure illustrations semantic information word clustering'],primary_domain_filters=['journals.plos.org','arxiv.org','aclanthology.org'],selected_urls=[z['url'] for z in sources]+['https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0066344'],other_hits_not_full_reviewed=True,existing_research_map_sha256=sha('literature/notes/research_map.md'),scope='Planning/abstract screening, not acceptance of semantic, language or botanical claims',new_native_or_FINAL_corpus_analysis=False,full_pdf_figures_not_acquired=True));print(dict(responses=len(sources)))
