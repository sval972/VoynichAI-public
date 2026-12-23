from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E827_io as io
from tools.E827_reference import inspect,compare
source,producer,out,report=sys.argv[1:];v=inspect(io.local(source));io.write(out,v);result=compare(io.read(producer),v);result['utc']=io.now();io.write(report,result);print(result['P1'])
