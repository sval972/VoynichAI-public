from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E834_io as io,E834_reference as reference
io.write(sys.argv[3],reference.check(io.read(sys.argv[2]),io.read(sys.argv[1])))
