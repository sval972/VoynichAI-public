"""The sole authorized network entry; run with execution permissions BEFORE GET."""
from pathlib import Path
import sys,runpy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E800_io as io
io.verify();assert not io.local(io.BASE).exists() and not io.local(io.RAW).exists()
sys.argv=['tools/run_with_storage_base_guard_v4.py','tools/run_E800.py','E800_acquisition_v1']
runpy.run_path(str(R/'tools/run_with_storage_base_guard_v4.py'),run_name='__main__')
