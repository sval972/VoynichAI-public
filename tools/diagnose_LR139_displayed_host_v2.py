"""Post-exposure diagnostic; the frozen original predicates are not edited."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,re,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR139_policy import decision
from tools.LR139_reference import reference_decision
source='literature/notes/LR139/01_initial_return.json';s=json.loads((R/source).read_text(encoding='utf8'))['result']
links=[]
for m in re.finditer('\ue200cite\ue202([0-9]+)\u2020([^\ue201]+)\ue201',s):
    parts=m[2].split('\u2020');assert 1<=len(parts)<=2
    link=dict(label=parts[0],id=int(m[1]),source_ref='turn80view1',url=None,displayed_domain=parts[1] if len(parts)==2 else None,start=m.start(),end=m.end(),literal=m[0],source_note=source)
    links.append(link)
candidate=next(l for l in links if l['id']==23);assert candidate['displayed_domain']=='tecabml.contentdm.oclc.org' and candidate['label']=='Nuova Teca Digitale BML'
a=decision(candidate,1,[]);b=reference_decision(candidate,1,[]);assert a==b and a['eligible'] and a['target']=='UNKNOWN'
out=dict(utc=datetime.now(timezone.utc).isoformat(),post_exposure_diagnostic=True,original_frozen_code_unchanged=True,actual_managed_calls=1,child_actions=0,counterexample=candidate,original_producer=a,original_reference=b,protocol_expected_eligible=False,expected_reason='Visible hostname is off root bmlonline.it; frozen URL-only code does not inspect it',all_numbered_links=links,original_source_sha256=hashlib.sha256((R/source).read_bytes()).hexdigest(),P0='PARTIAL_QUALIFICATION_GAP_DISPLAYED_HOST',original_node_and_final_checks_unrun=True)
with (R/'results/LR139/v1/displayed_host_diagnostic_v2.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2,ensure_ascii=False);f.write('\n')
print(json.dumps(dict(P0=out['P0'],numbered_links=len(links),counterexample_id=23,original_wrong_eligibility=a['eligible'],child_actions=0)))
