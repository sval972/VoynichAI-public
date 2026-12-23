"""Persistence endpoint for genuine outer tool results supplied by the orchestrator."""
from pathlib import Path
import sys,json,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1073_io as io
kind,encoded=sys.argv[1:];assert kind in ['source','reading']
value=json.loads(base64.b64decode(encoded,validate=True))
path=io.BASE+('/source_original_tool_chain.json'if kind=='source'else'/reading/original_tool_return.json')
io.write(path,value);print('E1073 exact original outer '+kind+' tool return retained before display.')
