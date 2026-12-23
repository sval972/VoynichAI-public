from pathlib import Path
import sys,urllib.parse
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
title='Cipher Key Instructions in Early Modern Europe: Analysis and Text Edition';params=[('query.title',title),('rows','3'),('select','DOI,title,URL,link,type,issued')];url='https://api.crossref.org/works?'+urllib.parse.urlencode(params)
write('data/metadata/E973_query_seed.json',dict(utc=now(),literal_title=title,URL=url,ordered_query_parameters=params,title_assertion_from='reports/E972_MAXIMILIAN_LOCATOR_NEGATIVE_REPORT.md',parent_read_window_UTF8_SHA256='ee0d52fa9bd2eab858fbe9d65b85b0fc1a3c537e39c73a8209661af64752dae4',distinct_2024_key_instructions_work_not_Maximilian_DOI_rescue=True,no_network_or_old_body_read=True));print(url)
