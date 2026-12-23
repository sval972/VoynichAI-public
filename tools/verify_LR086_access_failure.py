from pathlib import Path
import ast,sys
from html.parser import HTMLParser
from urllib.parse import urljoin
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/LR086_preregistration.json')['bindings']);verify_bindings(load('data/metadata/LR086_access_audit_freeze.json')['bindings']);check_guard('LR086_SCHOLARLY_STATIC_HTML')
r=load('data/raw/external_herbals/LR086_MediManus/receipt.json');assert r['attempt']==1 and not r['complete'] and r['error_type']=='URLError' and 'WinError 10013' in r['error'] and 'status' not in r and 'path' not in r
assert not Path('data/raw/external_herbals/LR086_MediManus/body.bin').exists()
a=load('results/LR086/v1/all_static_anchors.json');s=load('results/LR086/v1/selected_documentary_links.json');assert not a['parsed'] and a['anchors']==s['selected']==[] and s['images_requested']==0 and not s['rights_verified']
# Isolate only the parser class; do not execute acquisition top-level code.
tree=ast.parse(Path('tools/acquire_LR086_scholarly_html.py').read_text(encoding='utf8'));cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=='Anchors');scope=dict(HTMLParser=HTMLParser,urljoin=urljoin,r={'resolved_url':'https://example.org/dir/page'},cfg={})
exec(compile(ast.Module(body=[cls],type_ignores=[]),'LR086_parser_fixture_only','exec'),scope)
fixtures=[('<a href="../folio">f. 05r</a>','f. 05r','https://example.org/folio'),('<a href="/a"> f. <span>05r</span> </a>','f. 05r','https://example.org/a'),('<a href="/a">A<script>bad()</script>B</a>','AB','https://example.org/a'),('<a href="/a?x=1&amp;y=2">A &amp; B</a>','A & B','https://example.org/a?x=1&y=2')]
for text,wanted,url in fixtures:
    p=scope['Anchors']();p.feed(text);p.close();assert len(p.anchors)==1 and p.anchors[0]['text']==wanted and p.anchors[0]['resolved_href']==url
p=scope['Anchors']();p.feed('<base href="https://elsewhere.example/"><a href="f">F</a>');assert p.bases==[{'href':'https://elsewhere.example/'}] and p.anchors[0]['resolved_href']=='https://example.org/dir/f'
try:p=scope['Anchors']();p.feed('<a href="a"><a href="b">x</a></a>')
except ValueError:pass
else:raise AssertionError('Nested anchor must be uncertain')
dump(Path('results/LR086/retention_validation.json'),dict(all_complete=True,status='RETAINED_LOCAL_SOCKET_BLOCK_NO_HTTP_RESPONSE',attempts=1,http_responses=0,body_bytes_received=0,parser_fixtures=6,actual_source_parsing_qualified=False,images=0,budget_closed=True,remote_source_availability_inferred=False))
print(dict(all_complete=True,local_access_failure_preserved=True,parser_fixtures=6,no_http_body=True))
