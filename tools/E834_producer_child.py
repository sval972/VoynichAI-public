from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E834_io as io,E834_model as model
io.write(sys.argv[2],model.produce(io.read(sys.argv[1])))
