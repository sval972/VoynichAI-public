from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
source='results/E1034/v1/source_reading/whole_source_utf8.txt';h='94d436d626aad445b3966e2642829ec31c80ac64d45088fdb9e1058b90de172b';assert sha(source)==h and read('results/E1034/v1/source_reading/return.json')['status']=='COMPLETE'
url='http://www.lrec-conf.org/proceedings/lrec2008/summaries/658.html';s=(R/source).read_bytes().decode('utf8');assert s.count(url)==1;start=s.index(url);end=start
while end<len(s)and not s[end].isspace()and s[end]not in '<>"':end+=1
token=s[start:end];assert token in [url,url+'.']
drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=None),'data/metadata/E1041_proposed_paper_page_history.json')
if token!=url:drive('data/metadata/OP006_source_history_index.json',dict(url=token,sha256=None,PDF_pages=None),'data/metadata/E1041_raw_citation_token_history.json')
v=subprocess.run(['rg','-l','-F','lrec2008/summaries/658','reports','experiments'],cwd=R,capture_output=True,text=True);assert v.returncode in [0,1]
write('data/metadata/E1041_paper_lead_review.json',dict(utc=now(),prior_source=source,prior_source_SHA256=h,prior_complete_reading=True,known_URL_substring_start=start,raw_citation_token=token,raw_citation_token_end=end,proposed_URL=url,terminal_sentence_period_excluded_from_proposal=token==url+'.',intended_href_or_target_identity='NOT_VERIFIED',proposal_not_authenticated_href=True,no_second_URL_attempt_permitted=True,new_human_source_views=0,new_page_or_paper_requests=0,authored_exact_path_candidate_files=v.stdout.splitlines(),manual_review='E1034 completed UJI Version2 source assertion scope plus attribution/measurement limits; E1039format/matrix and E1040conditional polyline outcome reviewed. Known source citation names a2008 paper mainly about original UJIpenchars and says it contains useful Version2 information; this is not verified dataset/edition identity or physical lineage. Prior query already human-exposed this citation, no paper-page view known in bounded authored/index review. Misses not firstuse/independence/pristine; unindexed/pretraining exposure unknown. E1034contactFalse remains fixed; proposed paper identity scope is not a query/host/client/copy rescue or a transfer of Version1facts to Version2.'))
print('E1041 source citation provenance/history reviewed; terminal-period ambiguity retained, one proposed URL only, no new source view/request.')
