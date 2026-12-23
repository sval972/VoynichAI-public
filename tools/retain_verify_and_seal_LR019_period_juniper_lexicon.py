from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import seal
r=load('data/metadata/LR019_preregistration.json');m=load('literature/raw/LR019_tool_manifest.json');assert sha(r['scope'])==r['scope_sha256'] and r['before_queries']
assert (m['queries'],m['retrievals'],m['finds'])==(4,6,0) and m['search_budget_closed'] and m['retrieval_budget_closed'] and len(m['calls'])==2
assert sha('reports/HEBREW_JUNIPER_REVIEW_2026-09-20.md')==r['prior_review_sha256'];sources=[];texts=[]
for call in m['calls']:
    text=''.join(load(p)['text'] for p in call['chunks']);assert len(text.encode('utf-16-le'))//2==call['characters']
    if call['return_type']!='string':json.loads(text)
    p=Path('literature/raw')/(call['key']+'.txt');assert not p.exists();p.write_text(text,encoding='utf-8',newline='');assert p.read_bytes()==text.encode('utf-8')
    sources.append(dict(key=call['key'],path=p.as_posix(),sha256=sha(p),chunks={c:sha(c) for c in call['chunks']},args=call['args'],utf16_characters=call['characters']));texts.append(text)
joined='\n'.join(texts);anchors=['1329471','3711','1979','Tetraclinis','403'];assert all(a in joined for a in anchors)
o=Path('results/LR019');assert not o.exists();o.mkdir();report='reports/LR019_PERIOD_JUNIPER_NAME_SOURCE_READINESS_REPORT.md';assert 'Plain-language explanation' in Path(report).read_text(encoding='utf-8')
dump(o/'retention_manifest.json',dict(status='pass',scope_closed=True,queries=4,retrieval_attempts=6,finds=0,downloads=0,exact_returns=sources,dated_botanical_passage_gate='not_ready',no_native_or_sound_or_taxon_adoption=True))
dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),report_sha256=sha(report),roundtrips=2,chunks=3,anchors=anchors,source_access_qualified=True,original_prior_review_unchanged=True,public_commentary_copy_unproofread=True,no_dated_manuscript_or_drug_entry_checked=True))
paths=[r['scope']]+[p.as_posix() for p in Path('literature/raw').glob('LR019*') if p.is_file()]+[p.as_posix() for p in Path('literature/raw/LR019_tool_chunks').glob('*') if p.is_file()]
n=seal('LR019',report,'LR019 periodjuniperlexicon readinesslimited:attributedRashitext givesambiguous treeinterpretations/unproofreadcopy;1979glossarycatalog routeverified/relevantentryunread.4queries/6retrievals/2exactreturns checked, datedbotanicalgateNOTREADY/no newcrib/sound/taxon/language.',paths,'bounded historical-name source access and lexical ambiguity, no original dated botanical entry or manuscript anchor adoption');print(dict(status='sealed',paths=n))
