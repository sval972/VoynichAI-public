from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR152_io import *
from tools.LR152_policy import tool_text,parse,assess,span
verify();s,w=tool_text(read(B+'/00_return.json')['tool_result']);p=parse(s)
assert p['status']=='COMPLETE_HEADERS' and len(p['candidates'])==43 and p['unparsed_blocks']==[]
assert [x['index'] for x in p['candidates'] if x['decision']['automatic_fields_eligible']]==[3,6,15]
explicit={0,1,3,8,12,15,17,18};citation={2,4,5,7,9,10,13,19,20,21,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42}
contexts=[]
for c in p['candidates']:
 i=c['index'];state='EXPLICIT_WORK_RECORD' if i in explicit else 'CITATION_ONLY' if i in citation else 'UNKNOWN'
 reason='Insufficient original-work/date/method context or fixed lexical fields fail; no admission.'
 if i==3:reason='Original preprint record states3October2026/version1.0 and an explicit cross-validated morphology method. Only a search lead; unrelated-looking HIV/glycan PDF listed beside Voynich DOCX, requiring primary metadata identity before any document.'
 elif i==6:reason='Original arxiv title/date lead, but this returned snippet states no method beyond the claim title. Manual history identifies already-read LR091paper; no new question or novelty is established.'
 elif i==15:reason='Original arxiv research record explicitly names an LLM-based generative-grammar method and2026date. Formal fields pass, but manual history identifies already-screened LR003v1. Julydate/2609identifier discrepancy remains unchanged; not fresh independent evidence.'
 elif i==0:reason='Original2025research article, but known Naibbe DOI is explicitly excluded by the frozen filter.'
 elif i==18:reason='Known primary2026units preprint; frozen2608.17096exclusion applies and LR151remains closed.'
 elif i in {1,8,12,17}:reason='Original work/method record with explicit2026context, but excluded by fixed host/title fields. Retained without formal promotion, source admission or adopted claims.'
 if c['title']:anchor=span(s,c['title'],c['start'])
 else:anchor=span(s,c['url'],s.index(c['url'],c['start'],c['end']))
 contexts.append(dict(index=i,state=state,anchors=[anchor],reason=reason))
history=[('reports/LR003_TOPIC_AND_PASTICHE_ABSTRACT_SCREEN.md','https://arxiv.org/abs/2609.20835v1'),('reports/LR091_RECENT_PRIMARY_EVIDENCE_REPORT.md','https://arxiv.org/abs/2604.19762')]
items=[]
for path,url in history:
 text=(R/path).read_text();assert url in text
 items.append(dict(path=path,sha256=sha(path),literal_url=url))
write(B+'/history_reconciliation.json',dict(utc=now(),prior_source_evidence=items,known_prior_candidates=[6,15,18,0,22],frozen_exclusion_list_incomplete_for_prior_work=True,earlier_LR003_LR091_results_not_repaired=True,formal_selector_unchanged=True,no_new_first_use_or_independence_claim=True,potentially_distinct_candidate_within_this_bounded_review=3,full_repository_history_required_before_any_future_admission=True))
d=dict(utc=now(),partial=False,contexts=contexts,wrapper=w,zero_opens=True,single_observer=True,source_or_rules_admitted=False,observations=['43complete candidate headers preserved; three lexical candidates, context-qualified formal selection3and15.','Candidate15is known LR003work, candidate6known LR091; frozen limited exclusions missed these old works, disclosed without changing selection.','Candidate3claims a recent morphology preprint, but the same search extract lists an apparently unrelatedHIV/glycanPDF beside a VoynichDOCX. No file relationship or document identity is established.'],limitations=['Search metadata does not establish publication year/peer review/identity/validity/novelty or independent evidence.','Known-work exclusions were incomplete; manual history prevents re-admission as novel.','Combined result supplies no per-query independent counts or exhaustive bibliography.','Date/identifier inconsistencies for known arxiv leads remain unresolved.'],incidental_public_native_or_global_claims_quarantined=True,no_source_claim_used_for_native_feature_design_or_statistics=True,query_family_closed=True,new_source_body_reads=0,new_native_or_protected_corpus_requests=0)
d['decision']=assess(s,d);assert d['decision']['selected']==[3,15] and d['decision']['P1']=='PRIMARY_RESEARCH_SEARCH_LEAD_ONLY'
write(B+'/observations.json',d);print(json.dumps(dict(candidates=43,formal_selected=[3,15],known_repeat_selected=[15],potentially_distinct_lead=3,opens=0,source_or_method_not_admitted=True)))
