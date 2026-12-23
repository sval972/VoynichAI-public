from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E839_io_v2 as io
from tools.E839_identity_v2 import identity
from tools.E839_printed_v2 import printed_identity
def decide(obs,fields,stopped):
 p1,anchors=identity(obs,dict(instruction_fields=fields))
 return dict(instruction_fields=fields,P1=p1,P2='FIXED_WINDOW_READING_ONLY' if len(obs)==8 and not stopped else 'PARTIAL',printed_identity=printed_identity(obs),method_records_not_calculation_validation=True,public_native_examples_quarantined=True)
def main():
 io.verify();folder=io.BASE+'/observations';obs=[io.read(x.relative_to(io.R).as_posix()) for x in sorted(io.local(folder).glob('*_observation.json'))]
 fields=io.read(folder+'/decision_input.json')['instruction_fields'];out=decide(obs,fields,io.local(folder+'/stop.json').exists());io.write(folder+'/instruction_decision.json',dict(utc=io.now(),**out));print(out['P1'],out['P2'],out['printed_identity']['status'])
if __name__=='__main__':main()
