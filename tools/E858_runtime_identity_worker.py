from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E858_runtime_identity import identify
from tools.E858_io import write
write(sys.argv[1],identify());print('Selected archive runtime module origins and backing bytes recorded')
