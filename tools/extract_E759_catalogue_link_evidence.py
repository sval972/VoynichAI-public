"""Retain exact literal anchor metadata, without following or constructing routes."""
from pathlib import Path
from datetime import datetime,timezone
import json,re,html,hashlib
root=Path(__file__).resolve().parents[1]
inventory=json.loads((root/'results/E759/v1/metadata01_inert_inventory.json').read_text())
assert inventory['decode_ready'] and inventory['identity_qualified']
source=root/inventory['source'];raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()==inventory['source_sha256']
text=raw.decode('utf-8',errors='strict');assert text==inventory['decoded']['text']
target='/about-corpus/library-and-archives/special-and-historic-collections/catalogues-and-special';anchors=[]
for match in re.finditer(r'<a\b[^>]*>',text,re.I|re.S):
    attrs={k.lower():html.unescape(v) for k,q,v in re.findall(r'([\w:-]+)\s*=\s*([\"\'])(.*?)\2',match[0],re.S)}
    if attrs.get('href')!=target:continue
    anchors.append(dict(start=match.start(),end=match.end(),literal=match[0],attributes=attrs))
assert anchors and len(anchors)==inventory['derived']['links'].count(target)
r=dict(utc=datetime.now(timezone.utc).isoformat(),source=inventory['source'],source_sha256=inventory['source_sha256'],
       catalogue_href=target,raw_href_confirmed_same_as_failed_managed_URL=True,anchors=anchors,
       system_paths=[a['attributes']['data-drupal-link-system-path'] for a in anchors if 'data-drupal-link-system-path' in a['attributes']],
       routes_constructed_or_followed=False,source_execution=False,
       system_path_public_URL_semantics='NOT_QUALIFIED; metadata recorded only',scope='No witness/item/digital admission')
with (root/'results/E759/v1/catalogue_link_evidence.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
