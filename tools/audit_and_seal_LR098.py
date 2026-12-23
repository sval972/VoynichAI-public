from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR098_preregistration.json');verify_bindings(p['bindings'])
files=sorted(Path('literature/raw/LR098').glob('*.json'));assert len(files)==4
docs=[load(f) for f in files];args=[d['args'] for d in docs]
queries=sum(len(a.get('search_query',[])) for a in args)
retrievals=sum(sum(len(a.get(k,[])) for k in ('open','find','click')) for a in args)
assert queries==2 and retrievals==6
assert all(not a.get('image_query') and not a.get('screenshot') for a in args)
primary=docs[1]['result'];checks={
 'pmid':'21798859' in primary,'pmcid':'PMC3158695' in primary,'doi':'10.1093/aob/mcr182' in primary,
 'author1':'Harry S Paris' in primary,'author2':'Jules Janick' in primary,'author3':'Marie-Christine Daunay' in primary,
 'folio26v':'Egerton 747, folio 26v' in primary,'literal_label':'labelled Cucurbita' in primary,
 'publisher_minimal':'article-minimal/283714' in primary,
 'docs403':'403' in docs[2]['result'],'api_managed_unavailable':'not accessible via this tool' in docs[3]['result']}
assert all(checks.values()),checks
assert load('results/LR099/retention_validation.json')['http_status']==404
out=Path('results/LR098/v1');assert not out.exists();out.mkdir(parents=True)
dump(out/'documentary_audit.json',dict(all_complete=True,queries=queries,managed_retrievals=retrievals,
    identity_checks=checks,primary_identity_verified=True,abstract_and_published_captions_read=True,
    full_article_body_read=False,conditional_direct_XML_request_executed=False,
    full_methods='NOTREADY',no_image_or_native_admission=True,scope_closed=True,
    frozen_E715_observations_unchanged=True,raw_hashes={f.as_posix():sha(f) for f in files}))
dump(out/'caption_lead.json',dict(source='PubMed21798859 published Fig1A caption',
    manuscript='BritishLibrary_Egerton747',folio='26v',slot='right',author_quoted_label='Cucurbita',
    author_taxonomic_interpretation='Lagenaria siceraria',role='DOCUMENTARY_CANDIDATE_NOT_INDEPENDENT_PHYSICAL_TRUTH',
    image_opened=False,blind_reading_accuracy_claim=False,no_Voynich_mapping=True))
dump(Path('results/LR098/retention_validation.json'),load(out/'documentary_audit.json'))
b=dict(p['bindings']);b.update({f.as_posix():sha(f) for f in files})
dump(Path('data/metadata/LR098_documentary_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),bindings=b))
note='LR098 primaryidentity/abstract/publishedcaptions verified (ParisJanickDaunay2011 DOI mcr182), bodyNOTREADY. Documentedf26v/right Cucurbita lead, notf106vtruth or speciesvalidation. 2queries/6retrievals CLOSED, conditionalXMLGETunused.'
print(seal('LR098','reports/LR098_CUCUMIS_PRIMARY_METHODS_REPORT.md',note,[f.as_posix() for f in files],
    'Primary abstract/caption evidence with unfulfilled full-body documentary route gate; no image/native anchor',b))
