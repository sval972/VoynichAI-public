"""Additive count erratum; preserve every v1 report/result/seal byte."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
audit=load('results/LR123/v1/independent_audit.json');ev=load('results/LR123/v1/evidence_freeze.json')
assert audit['status']=='PASS' and audit['exact_anchors']==len(ev['anchors'])==17
v1='reports/LR123_CITED_BOOK_CATALOGUE_INVENTORY_REPORT.md';v2='reports/LR123_CITED_BOOK_CATALOGUE_INVENTORY_REPORT_v2.md'
seal='results/LR123/report_artifact_manifest.json';old=load(seal);assert sha(v1)==old['hashes'][v1]
text=(root/v1).read_text(encoding='utf-8');assert text.count('18literal source anchors')==1
text=text.replace('18literal source anchors','17literal source anchors')
text=text.replace('# LR123 —1875edition metadata admitted;1911copy remains unready',
 '# LR123 —1875edition metadata admitted;1911copy remains unready (v2)\n\nCount erratum17October2026: v1 narrative said18anchors; evidence/audit contain17.\nThis v2 corrects that narrative count only. Original v1/report seal, all queries,\nsource bytes, classifications and results remain unchanged.')
with (root/v2).open('x',encoding='utf-8') as f:f.write(text)
note='LR123 additive report-count erratum: frozen evidence/audit checked17literal anchors, not18 in original narrative/registry note. V1report/seal preserved; no scientific/source/gate change. [Corrected v2]('
for p in ['EXPERIMENTS.md','HYPOTHESES.md','README.md','experiments/ROADMAP.md']:
    oldtext=(root/p).read_text(encoding='utf-8');relative='../' if p.startswith('experiments/') else ''
    (root/p).write_bytes((oldtext+'\n'+note+relative+v2+').\n').encode('utf-8'))
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='pass',kind='ADDITIVE_NARRATIVE_COUNT_CORRECTION',original_narrative_count=18,
 verified_evidence_count=17,results_or_gates_changed=False,prior_seal_unchanged=True,
 hashes={p:sha(p) for p in [v1,v2,seal,'tools/amend_LR123_anchor_count_v2.py','results/LR123/v1/independent_audit.json','results/LR123/v1/evidence_freeze.json']})
with (root/'results/LR123/report_anchor_count_erratum_v2.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
assert sha(v1)==old['hashes'][v1]
print(json.dumps(dict(corrected_anchors=17,original_preserved=True,new_report=v2)))
