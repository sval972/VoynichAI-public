"""Close manual metadata interpretation of the retained bounded tool returns."""
from pathlib import Path
from datetime import datetime,timezone
import json,re
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
base='literature/notes/LR137';saved=read(base+'/candidate_decisions.json');anchors=[]
def anchor(path,literal,role):
    s=read(path)['result'];start=s.index(literal);a=dict(source=path,start=start,end=start+len(literal),literal=literal,role=role);anchors.append(a);return a
anchor(base+'/01_search_return.json','Image: Page 47','Incidental extra Haines page text in search output, not a new permitted delivery route')
anchor(base+'/01_search_return.json','?pageId=T2_47','Same excluded article route with page-query variant; not opened')
anchor(base+'/01_search_return.json','II 233–368','A bibliography page-range co-occurrence does not identify a manuscript shelfmark')
anchor(base+'/01_search_return.json','Corpus Christi College MS 144','Bibliography also mentions an unrelated Cambridge manuscript; no Oxford233 witness identification')
record_anchors=[anchor(base+'/02_record_return.json','Dictionary of Medieval Latin from British Sources','Actual opened source identifies a bibliography, not the desired manuscript record'),anchor(base+'/02_record_return.json','Total lines: 9021','Reported page length, not full returned/read coverage')]
record=read(base+'/02_record_return.json')['result'];labels=[int(x) for x in re.findall(r'(?m)^L([0-9]+):',record)];assert labels and max(labels)<9020
calls=[dict(kind='search',args=read(base+'/01_search_intent.json')['args'],intent=base+'/01_search_intent.json',return_=base+'/01_search_return.json'),dict(kind='record',candidate_index=4,args=read(base+'/02_record_intent.json')['args'],intent=base+'/02_record_intent.json',return_=base+'/02_record_return.json',metadata_anchors=record_anchors,no_delivery_followed=True)]
for c in calls:c['return']=c.pop('return_')
gates=dict(P1='NOT_READY_NO_NEW_ARTICLE_OR_WITNESS_RECORD',P2='NOT_READY_NO_TARGET_DELIVERY_POINTER',operational_encoder='NOT_READY',lexical_candidate_false_positive=True)
ledger=dict(utc=datetime.now(timezone.utc).isoformat(),candidates=saved['candidates'],selected_candidate_indices=saved['selected_candidate_indices'],calls=calls,anchors=anchors,gates=gates,prior_Archive_edition_lookup_closed=True,no_witness_merge=True,no_author_language_key_claim=True,metadata_decision='OpenedOxfordbibliographyisnotanidentifiedCorpus233record. Genericpublisher/editionbibliographylinksarenottargetwitnessdelivery. NoPDF/viewerpointeradmitted.',same_agent_manual_source_classification=True,source_reading_scope='Only provided search/record snippets. No full bibliography or Haines article reading; no new operative argument adopted.')
ex=dict(search_queries=3,managed_search_calls=1,record_opens=1,ordinary_GETs=0,clicks=0,finds=0,image_views=0,explicit_OCR=0,protected_body_reads=0,new_native_images=0,rule_argument_adoption=0,pristine_claim=False,actual_managed_return_exposure=dict(search='Full retained combined search output, includingHainesprinted46andremainder/printed47andbibliography/issue/authoritysnippets; notmetadataonly',record='DMLBSbibliographyprovidedfrontfragment, notfull9021lines or dictionary entries',reported_total_lines=9021,visible_label_min=min(labels),visible_label_max=max(labels),explicit_full_bibliography_read=False),original_server_entity_bytes_acquired=False,project_global_dictionary_body_read=False)
for path,value in [(base+'/call_and_selection_ledger.json',ledger),('data/metadata/LR137_exposure_log.json',ex)]:
    with (R/path).open('x',encoding='utf8') as f:json.dump(value,f,indent=2,ensure_ascii=False);f.write('\n')
print(json.dumps(dict(gates=gates,anchors=len(anchors),managed_calls=len(calls),record_visible_label_max=max(labels))))
