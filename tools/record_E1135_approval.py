"""Record a NEW exact human instruction; never run on old/general approval."""
import sys,argparse
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1135_io import load,sha,write,PREP,CODE,TRAIN,APPROVAL
def main():
    a=argparse.ArgumentParser();a.add_argument('--human-instruction',required=True);v=a.parse_args();assert v.human_instruction.strip();p=load(PREP)
    write(APPROVAL,dict(utc=datetime.now(timezone.utc).isoformat(),status='APPROVED_BY_HUMAN',human_instruction=v.human_instruction,protocol_sha256=p['protocol_sha256'],code_freeze_sha256=sha(CODE),train_freeze_sha256=sha(TRAIN),groups=p['groups'],pages=p['pages'],sources=p['sources'],projection='five-metadata-fields-counts-only',producer_passes_per_file=1,auditor_passes_per_file=1))
    print('New exact count-scope approval recorded; no protected source opened')
if __name__=='__main__':main()
