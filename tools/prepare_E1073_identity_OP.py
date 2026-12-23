"""Bind one exact previously visible paper URI, no new prose/URL discovery or payload access."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
url='https://grfia.dlsi.ua.es/repositori/grfia/pubs/316/homus.pdf';s=read('data/metadata/E1072_input_spec.json');assert read('results/E1072/v1/reading/return.json')['status']=='COMPLETE';source=read(s['original']);assert type(source)is str;at=source.find(url);assert at>=0 and source.find(url,at+len(url))<0
write('data/metadata/E1073_paper_link_identity.json',dict(utc=now(),literal_URL=url,source=s['original'],source_SHA256=sha(s['original']),literal_scalar_span=[at,at+len(url)],prior_whole_window_received=True,prior_source_context='E1072already_seen unselected institutional author-paper PDF pointer/excerpt',direct_PDF_identity_and_version_NOT_VERIFIED=True,search_ages_not_publication_or_release_dates=True,website36_vs_paper_excerpt38_templates_unresolved=True,no_source_prose_reprint_or_new_source_read=True))
print('E1073 exact already-visible paper URI/source span bound; no PDF request or text parse.')
