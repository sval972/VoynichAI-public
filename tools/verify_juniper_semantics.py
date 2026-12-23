from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
import sys,json,re,unicodedata,subprocess,shutil
from pypdf import PdfReader
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.prepare_juniper_semantics import plain,props,strip_marks
OUT=Path('results/E122/v1');reg=load('data/metadata/E122_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
fixtures=[(plain('<b>A</b>&amp;<i>B</i>'),'A&B'),(plain('<b>عَرْعَر</b>'),'عَرْعَر'),(plain('<b>עַרְעָר</b>'),'עַרְעָר'),(strip_marks('عَرْعَر'),'عرعر'),(strip_marks('עַרְעָר'),'ערער'),(strip_marks('כערער'),'כערער'),(props('props: {"initialPanels":[1]} , next:3')['initialPanels'],[1]),(strip_marks('אַרְ'), 'אר')]
for actual,expected in fixtures:assert actual==expected,(actual,expected)
assert all(json.loads(p.read_text(encoding='utf-8')) for p in OUT.glob('E122_*.json'))
ops=load(OUT/'operations.json');assert len(ops['queries'])==ops['queries_used']==6;assert sum(map(len,ops['web_open_attempts']))==ops['web_opens_used']==8;assert ops['source_families_used']==4;assert ops['scan_pages_inspected']==ops['scan_downloads']==1
for k in ['queries_used','web_opens_used','source_families_used','scan_pages_inspected','scan_downloads','scan_bytes']:
 bound={'queries_used':'queries','web_opens_used':'web_opens','source_families_used':'sources','scan_pages_inspected':'scan_pages','scan_downloads':'scan_downloads','scan_bytes':'scan_bytes'}[k];assert ops[k]<=reg['bounds'][bound]
downloads=load(OUT/'downloads.json');assert len(downloads)==4
for d in downloads:
 assert d['outcome']=='saved' and sha(d['target'])==d['sha256'] and Path(d['target']).stat().st_size==d['bytes'];assert reg['frozen_utc']<d['retrieved_utc']
sources=load(OUT/'sources.json');assert len(sources)==4
for s in sources:
 if 'local' in s:assert sha(s['local'])==s['sha256']
anchors=load(OUT/'anchors.json');assert len(anchors)==2
s=Path(sources[0]['local']).read_text(encoding='utf-8');section=re.search(r'<section class="entry main" id="OabohalN">(.*?)</section>',s,re.S)[1]
assert plain(section).strip()==anchors[0]['exact_extracted_text'];assert anchors[0]['literal'] in plain(section);assert strip_marks(anchors[0]['literal'])==anchors[0]['display_consonants'];assert all(k in plain(section) for k in ['cypress','juniper-tree','In the present day','savin','as J imagined'])
p=props(Path(sources[1]['local']).read_text(encoding='utf-8'));t=p['initialPanels'][0]['text'];assert anchors[1]['exact_hebrew']==t['he'][0] and anchors[1]['exact_translation']==t['text'][0];assert anchors[1]['literal'] in t['he'][0];assert strip_marks(anchors[1]['literal'])==anchors[1]['display_consonants'];assert all(k in t['text'][0] for k in ['lonely tree','Menahem','forest trees']);assert 'juniper' not in t['text'][0].lower()
render=load(OUT/'render.json');assert sha(render['path'])==render['sha256'] and sha(render['source'])==render['source_sha256'];assert len(PdfReader(render['source']).pages)==1
exe=shutil.which('pdftoppm');assert exe
replay=OUT/'render_replay';replay.mkdir();prefix=replay/'page'
subprocess.run([exe,*render['command'][1:],render['source'],str(prefix)],check=True,capture_output=True)
a=Image.open(render['path']);b=Image.open(str(prefix)+'.png');assert a.mode==b.mode and a.size==b.size and a.tobytes()==b.tobytes();a.close();b.close();Path(str(prefix)+'.png').unlink();replay.rmdir()
claims=load(OUT/'claims.json');assert len(claims)==7
d=load(OUT/'decision.json');assert d['prediction_pass'] and not any(d[k] for k in ['independent_medieval_original_witness_added','Hebrew_explicit_juniper_attestation_added','exact_species_certified','medieval_spelling_certified','Voynich_anchor_accepted','main_holdout_used','reserved_Arabic_book_used'])
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),parser_fixtures=len(fixtures),anchor_replays=2,pixel_replays=1,documentary_claims=7,prior_unique_hash_checks=len(prior),verification_scope='Literal and rendered provenance, budgets and recorded decisions; no independent philological or botanical certification',main_holdout_used=False,reserved_Arabic_book_used=False));print(load(OUT/'validation.json'))

