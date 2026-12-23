from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,now
for name in ['note_E973_owned_header_spacing_OP.py','note_E973_client_header_spacing_OP.py']:
 s=(R/'tools'/name).read_bytes().decode().replace('E973','E981');(R/'tools'/name.replace('E973','E981')).open('xb').write(s.encode())
write('data/metadata/E981_header_note_preparation.json',dict(utc=now(),operational_preservation_only=True,science_freeze_unchanged=True,no_actual_source_or_header_read=True))
print('E981 operational header preservation prepared without science/source changes.')
