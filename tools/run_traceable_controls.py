"""Source-checkpointed E086 extraction; preserve all failure directories."""
import sys,time,traceback,hashlib
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,savegz
from src.corpus.traceable_tei import extract_tei
from src.corpus.traceable_html import extract_html
from src.corpus.traceable_hebrew import extract_hebrew
SOURCES=dict(LA='perseus_pliny.xml',EN='culpeper.html',HE='sefaria_sample1.json')
def main(lang):
 assert lang in SOURCES;out=ROOT/'results/E086/v1'/lang;assert not out.exists();out.mkdir(parents=True);t=time.perf_counter();reg=load('data/metadata/E086_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h,p
 paths=['tools/run_traceable_controls.py','src/corpus/traceable_tei.py','src/corpus/traceable_html.py','src/corpus/traceable_hebrew.py','tests/test_traceable_tei.py','tests/test_traceable_html.py','tests/test_traceable_hebrew.py'];source='data/raw/E085_sources/'+SOURCES[lang]
 dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),source=source,source_sha256=sha(source),code_hashes={p:sha(p) for p in paths},main_holdout_used=False))
 try:
  raw=(ROOT/source).read_bytes()
  if lang=='LA':
   nodes,events=extract_tei(raw);savegz(out/'nodes.jsonl.gz',nodes);savegz(out/'body_text_events.jsonl.gz',events);summary=dict(nodes=len(nodes),tags=dict(Counter(r['tag'] for r in nodes)),body_text_events=len(events),event_roles=dict(Counter(r['role'] for r in events)),paragraphs=sum(r['tag']=='p' for r in nodes),paragraphs_with_annotations=sum(r['tag']=='p' and bool(r['annotation_ids']) for r in nodes),parsed_body_text_sha256=hashlib.sha256(''.join(r['text'] for r in events).encode()).hexdigest())
  elif lang=='EN':
   # All boundaries derive from already sealed documentary heading inventory.
   heads=load('results/E085/v1/culpeper_structure.json')['headings'];boundaries=dict(main=heads[5]['char_start'],annex=heads[332]['char_start'],index=heads[449]['char_start']);assert heads[5]['label']=='THE ENGLISH PHYSICIAN ENLARGED.' and heads[332]['label']=='DIRECTIONS FOR MAKING SYRUPS, CONSERVES, &c. &c.' and heads[449]['label'].startswith('GENERAL INDEX')
   dump(out/'role_boundaries.json',dict(source='results/E085/v1/culpeper_structure.json',boundaries=boundaries,rule='Explicit Gutenberg/tnote classes override position; no content-quality selection.'))
   def role(pos):return 'frontmatter' if pos<boundaries['main'] else 'herbal' if pos<boundaries['annex'] else 'annexes' if pos<boundaries['index'] else 'indexes'
   nodes,events=extract_html(raw,role);savegz(out/'nodes.jsonl.gz',nodes);savegz(out/'body_text_events.jsonl.gz',events);summary=dict(nodes=len(nodes),tags=dict(Counter(r['tag'] for r in nodes)),body_text_events=len(events),event_roles=dict(Counter(r['role'] for r in events)),paragraphs=sum(r['tag']=='p' for r in nodes),page_navigation_events=sum(r['suppressed_page_navigation'] for r in events),explicit_breaks=sum(r['kind']=='explicit_br' for r in events),parsed_body_text_sha256=hashlib.sha256(''.join(r['text'] for r in events).encode()).hexdigest())
  else:
   meta,rows=extract_hebrew(raw);assert len(rows)==44 and meta['versionTitle']=='Mechon Mamre Mishneh Torah';dump(out/'edition_metadata.json',meta);savegz(out/'paragraphs.jsonl.gz',rows);summary=dict(paragraphs=len(rows),source_scope='Selected exact-version introduction only')
  size=sum(p.stat().st_size for p in (ROOT/'results/E086').rglob('*') if p.is_file());assert size<150000000 and time.perf_counter()-t<600
  dump(out/'summary.json',dict(status='complete',source=source,seconds=time.perf_counter()-t,**summary));print(lang,load(out/'summary.json'),flush=True)
 except Exception:
  dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main(sys.argv[1])
