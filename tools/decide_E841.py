from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E841_io as io
from tools.E841_identity import identity
from tools.E841_source_identity import verify_prior
def decide(obs,fields,stopped,prior):
 p1,anchors=identity(obs,dict(instruction_fields=fields))
 return dict(instruction_fields=fields,P1=p1,P2='FIXED_WINDOW_READING_ONLY' if len(obs)==6 and not stopped else 'PARTIAL',source_identity_reference=prior,method_records_not_calculation_validation=True,public_native_examples_quarantined=True)
def main():
 io.verify();reg=io.read('data/metadata/E841_preregistration.json');prior=verify_prior(io.R,reg);folder=io.BASE+'/observations';obs=[io.read(x.relative_to(io.R).as_posix()) for x in sorted(io.local(folder).glob('*_observation.json'))]
 out=decide(obs,io.read(folder+'/decision_input.json')['instruction_fields'],io.local(folder+'/stop.json').exists(),prior);io.write(folder+'/instruction_decision.json',dict(utc=io.now(),**out));print(out['P1'],out['P2'])
if __name__=='__main__':main()
