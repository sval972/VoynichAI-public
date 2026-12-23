from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
receipts=[]
for name in ['prepare','run','freeze']:
    old=Path('tools')/(name+'_E628_control_replay.py');new=Path('tools')/(name+'_E629_native_replay.py');assert not new.exists();t=old.read_text(encoding='utf8').replace('E628','E629').replace('E625','E626').replace('KNOWN_BLIND_BASE','NATIVE_ROUTE_UNION')
    if name=='run':
        needle="    if r['status']=='IMPOSSIBLE':halt='KNOWN_CONTROL_REJECTED'";assert needle in t;t=t.replace(needle,"    # Native negative is retained for independently confirmed interpretation.")
    new.write_text(t,encoding='utf8');receipts.append(dict(source=old.as_posix(),source_sha256=sha(old),derived=new.as_posix(),derived_sha256=sha(new),edits='Literal stage/source/kind rename; native negative no longer triggers known-control rejection'))
p=Path('data/metadata/E629_source_derivation.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),receipts=receipts,no_original_modified=True))
