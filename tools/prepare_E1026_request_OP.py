from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
url='http://amadi.univ-lr.fr/ICFHR2016_Contest/index.php/download-123';oldurl='https://doi.org/10.20944/preprints202602.0301.v1';bindings={}
for old,new in [('tools/E969_request.py','tools/E1026_request.py'),('tools/E969_packet.py','tools/E1026_packet.py'),('tools/E969_qualification_helpers.py','tools/E1026_owned_capture.py')]:
 s=(R/old).read_text().replace('E969','E1026').replace(oldurl,url);ast.parse(s);(R/new).open('x',encoding='utf8',newline='\n').write(s);bindings[old]=sha(old);bindings[new]=sha(new)
write('data/metadata/E1026_request_preparation.json',dict(utc=now(),namespace_URL_only_capture_and_packet_adaptation=True,normal_configured_transport_unchanged=True,originals_preserved=True,no_actual_HEAD=True,bindings=bindings));print('E1026 exact no-follow/no-body capture/packet versions prepared; no actual request.')
