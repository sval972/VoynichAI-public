from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E918_io as io
text='Owned title\nDOI: 10.1234/owned'
positive=dict(kind='DOCUMENTARY_WINDOW',claims=[dict(field='TITLE',quote='Owned title',start=0,end=11,value='Owned title',confidence='HIGH',reason='Owned explicit title'),
 dict(field='DOI',quote='DOI: 10.1234/owned',start=12,end=len(text),value='10.1234/owned',confidence='HIGH',reason='Owned DOI')],unknown_fields=['AUTHOR','YEAR','VERSION','ROUTE'])
empty=dict(kind='DOCUMENTARY_WINDOW',claims=[],unknown_fields=['TITLE','DOI','AUTHOR','YEAR','VERSION','ROUTE'])
good='PASS_SCOPED_PROVENANCE';specs=[]
def add(name,claim,mode=None,raised=False,collision=None,window=text,P0=good,P1='EXPLICIT_TITLE_AND_DOI',pred=True,rc=0,audit=True):
 source=io.BASE+'/fixtures/'+name+'.json'
 io.write(source,dict(window=window,tool_raised=raised,claims=copy.deepcopy(claim),modes=mode or dict(producer='normal',reference='normal'),collision=collision))
 specs.append(dict(name=name,source=source,source_SHA256=io.sha(source),expected=dict(P0=P0,P1=P1,prediction_pass=pred,controller_returncode=rc,audit_exists=audit)))
add('positive',positive)
add('negative',empty,P1='REQUIRED_METADATA_NOT_ESTABLISHED',pred=False)
add('error',{**empty,'kind':'ACCESS_OR_ERROR_ONLY'},window='Owned access error',P1='NOT_READY_SOURCE_RETURN',pred=None)
add('raised',positive,raised=True,P1='NOT_READY_SOURCE_RETURN',pred=None)
medium=copy.deepcopy(positive);medium['claims'][1]['confidence']='MEDIUM';add('medium_DOI',medium,P1='REQUIRED_METADATA_NOT_ESTABLISHED',pred=False)
bad=copy.deepcopy(positive);bad['claims'][0]['quote']='Other title';add('malformed_quote',bad,P1='NOT_READY_CLAIM_CONTRACT',pred=None)
add('missing_reference',positive,mode=dict(producer='normal',reference='missing'),P0='PARTIAL_REQUIRED_RETENTION_ACTOR',P1='UNASSESSED',pred=None)
add('failing_producer',positive,mode=dict(producer='fail',reference='normal'),P0='PARTIAL_REQUIRED_RETENTION_ACTOR',P1='UNASSESSED',pred=None)
add('deadline_reference',positive,mode=dict(producer='normal',reference='timeout'),P0='PARTIAL_REQUIRED_RETENTION_ACTOR',P1='UNASSESSED',pred=None)
add('disagreement',positive,mode=dict(producer='normal',reference='disagree'),P0='NOT_READY_ACTOR_DISAGREEMENT',P1='UNASSESSED',pred=None)
add('duplicate_output_key',positive,collision='pair_list',P0=None,P1='DUPLICATE_OUTPUT_KEY_REFUSED',pred=None,rc=6,audit=False)
add('legacy_duplicate_keyword',positive,collision='legacy_keyword',P0=None,P1='LEGACY_DUPLICATE_KEYWORD_TYPEERROR',pred=None,rc=7,audit=False)
assert len(specs)==12
io.write('data/metadata/E918_owned_cases.json',dict(utc=io.now(),owned_only=True,cases=specs,frozen_before_execution=True,no_actual_E917_source_consumed=True))
print('Twelve owned fixtures/expectations created, not executed.')
