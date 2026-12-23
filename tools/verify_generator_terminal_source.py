"""Independent byte, anchor, map and adaptation checks for E039."""
import sys,re,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E039/v1';prior=prior_checks();r=load(out/'results.json');reg=load('data/metadata/E039_preregistration.json')
assert sha(reg['protocol'])==reg['sha256']==r['protocol_sha256'];assert reg['frozen_utc']<r['created_utc'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256']
tree={x['path']:x for x in load('data/raw/E024_sources/tree.json')['tree']}
assert len(r['sources'])<=12
for x in r['sources']:
 b=(ROOT/x['path']).read_bytes();assert sha(x['path'])==x['sha256'];assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==x['git_blob']==tree[x['upstream_path']]['sha']
anchors=load(out/'anchors.json')
for a in anchors:
 lines=(ROOT/a['path']).read_text().splitlines();assert a['text']=='\n'.join(lines[a['start']-1:a['end']])
glyph=(ROOT/'data/raw/E024_sources/Glyph.java').read_text();block=glyph.split('private static String[][] finalLineReplacementsStrings = {',1)[1].split('};',1)[0]
assert [list(x) for x in re.findall(r'\{"([^"\n]+)", "([^"\n]+)"\}',block)]==r['terminal_map']
source=(ROOT/'data/raw/E024_sources/SelfCitationTextGenerator.java').read_text();trim=source.split('private GlyphGroup tryToTrim(',1)[1];assert '.rand(' not in trim
assert r['observations']['trigger'] in source
unchanged=0
for a in r['adaptations']:
 assert sha(a['original'])==a['original_sha256'] and sha(a['adapted'])==a['adapted_sha256']
 if not a['changed']:assert (ROOT/a['original']).read_bytes()==(ROOT/a['adapted']).read_bytes();unchanged+=1
 else:
  assert Path(a['original']).name=='Config.java'
  old=(ROOT/a['original']).read_text();new=(ROOT/a['adapted']).read_text()
  assert old.split('    static {',1)[0]==new.split('    static {',1)[0]
  marker='    public SelfCitationTextGenerator.CURRIER currierType'
  assert old.split(marker,1)[1]==new.split(marker,1)[1]
assert unchanged==6
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),git_blobs=len(r['sources']),anchors=len(anchors),terminal_map_entries=len(r['terminal_map']),unchanged_adapted_files=unchanged,config_outside_initializer_identical=True,semantic_judgments_formally_verified=False,verifier_sha256=sha('tools/verify_generator_terminal_source.py'))
assert not (out/'validation.json').exists();dump(out/'validation.json',v);print(v)
