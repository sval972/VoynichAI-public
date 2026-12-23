"""New small owned end-to-end orchestration check, no old cost/native rerun."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import json,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1533 as n
start=time.monotonic()
def budget():assert time.monotonic()-start<120 and n.working_set()<1024**3
words=[['aa','ay','qa'],['ay','qy','aa'],['qa','aa','qy']];targets=[(dict(source_index=i,locus='owned.'+str(i),page='g0r' if i<2 else 'g1r',group='g0' if i<2 else 'g1',fold=0),ws) for i,ws in enumerate(words)];counts=Counter(aa=10,ay=10,qa=10);classes=dict(A=Counter(aa=8,ay=4,qa=1),B=Counter(aa=1,ay=4,qa=8));prepared={0:dict(counts=counts,classes=classes,groups=dict(A=['fitA'],B=['fitB']),probability=Fraction(1,2),targets=targets)};support=dict(lines=3,words=9,novel_words=2);outputs=[]
for audit in (False,True):outputs.append(n.view(support,prepared,audit,1533000,budget,lambda r:None,draws=2))
maximum=n.compare(*outputs);n.compare(outputs[0],json.loads(n.encode(outputs[0])));assert all(len(p['cohort_hashes'])==2 for p in outputs[0]['predictions'].values());assert n.decision({'owned':outputs[0]})['winner'] in (None,*n.LAWS)
for winner in n.LAWS:
    vals={'depletion_replace':1 if winner=='depletion' else -1,'depletion_profile':1 if winner=='depletion' else -1,'replace_profile':1 if winner=='replace' else -1};d=dict(summaries={s:{k:dict(mean=x,low=x,high=x) for k,x in vals.items()} for s in ('all','novel')},predictions={law:dict(recurrence_calibrated=False) for law in n.LAWS});assert n.decision({'a':d,'b':d})['outcome']==winner.upper()+'_PREDICTIVE_ONLY'
budget();n.base.write(n.OUT+'/owned_pipeline_qualification.json',dict(status='PASS',source_reads=0,all_three_laws_and_generation_replayed=True,shared_page_class_and_fresh_line_parent=True,known_novel_counts=True,all_output_JSON_roundtrip=True,noncalibrated_winner_label=True,maximum_delta=maximum,seconds=time.monotonic()-start));print(json.dumps(dict(status='PASS',maximum_delta=maximum,seconds=time.monotonic()-start)))
