"""Supply fixed actual arguments to unchanged qualified recorder; no source/view."""
from pathlib import Path
import sys,runpy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E908_io import sha,read,BASE
f=read('data/metadata/E908_code_freeze.json')
assert sha('tools/record_E908_reading.py')==f['bindings']['tools/record_E908_reading.py']
assert not(R/BASE/'reading/return.json').exists()
sys.argv=['tools/record_E908_reading.py',BASE+'/reading','data/metadata/E908_reading_input.json']
runpy.run_path(str(R/'tools/record_E908_reading.py'),run_name='__main__')
