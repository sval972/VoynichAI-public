from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import sha,write,now
source='tools/qualify_E862_release.py';dest='tools/qualify_E863_release.py'
(R/dest).open('xb').write((R/source).read_bytes().replace(b'E862',b'E863'))
write('data/metadata/E863_release_qualification_adapter.json',dict(utc=now(),source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),changes='scope labels only'))
