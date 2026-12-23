from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1093_io as io
assert io.preserved();root=io.BASE+'/owned';io.local(root).mkdir(parents=True,exist_ok=False)
# Literal complete invented byte oracle, declared before console trials.
raw=b'OWNED E1093 START\nA B C\nEMPTY NEXT\n\nCRLF NEXT\r\nLF-END\nOWNED E1093 END\n'
io.local(io.read(io.SPEC)['fixture']).open('xb').write(raw)
io.write('data/metadata/E1093_owned_fixture.json',dict(utc=io.now(),path=io.read(io.SPEC)['fixture'],bytes=len(raw),SHA256=io.sha(io.read(io.SPEC)['fixture']),hand_binary_scalar_oracle=list(b'OWNED E1093 START\nA B C\nEMPTY NEXT\n\nCRLF NEXT\r\nLF-END\nOWNED E1093 END\n'),provenance='Literal complete invented ASCII fixture/oracle, no extraction or source-derived bytes.'))
print('E1093 invented exact ASCII/LF/CRLF fixture ready; no source APIs.')
