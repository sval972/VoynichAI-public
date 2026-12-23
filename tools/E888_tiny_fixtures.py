"""Owned serialization-negative fixture. Its callback must never execute."""
from pathlib import Path
def unexecuted_payload(marker):
 p=Path(marker);p.open('xb').write(b'SYNTHETIC_GLOBAL_EXECUTED');return {'SYNTHETIC_UNSAFE':True}
class UnsafeGlobal:
 def __init__(self,marker):self.marker=str(marker)
 def __reduce__(self):return unexecuted_payload,(self.marker,)
