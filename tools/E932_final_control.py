"""Owned-only assessor-input corruption; actual driver source is unchanged."""
from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E932_final_driver as driver
from tools import E932_io as io
case,out,dest,kind=sys.argv[1:];assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [case,out,dest])and kind in ['disagreement','corrupt_read_trace']
original=driver.assess
def controlled(config,values):
 values=copy.deepcopy(values)
 if kind=='disagreement':values[1]['result']['leaf_boundary']='OWNED_CORRUPTION'
 else:values[0]['admitted_project_reads']=[]
 return original(config,values)
driver.assess=controlled
driver.run(case,out,dest,'qualification')
