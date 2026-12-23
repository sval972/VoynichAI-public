from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E853_io as io
from tools.E853_reading import record
path,folder=sys.argv[1:]
if not io.synthetic(folder):assert folder==io.BASE+'/observations' and path.startswith('data/metadata/E853_page_')
record(path,folder);print('Original page observation paired')
