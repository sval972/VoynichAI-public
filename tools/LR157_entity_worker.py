from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR157_entity import audit
i,out,raw=sys.argv[1:];audit(out,raw,int(i))
