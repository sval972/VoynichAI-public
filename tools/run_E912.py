from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E912_io as io
from tools.E912_process import drive
print(drive(io.BASE+'/run','actual4'))
