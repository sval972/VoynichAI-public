TITLE='A Generative Grammar Underlying the Voynich Manuscript, the Pastiche Hypothesis: Evidence from Large Language Models'
AUTHOR='Nicolas Turenne'
def printed_identity(obs):
 pages=[o for o in obs if o['PDF_page']==1]
 if len(pages)!=1 or pages[0]['view_status']!='COMPLETE':return dict(status='PRINTED_IDENTITY_UNKNOWN',title_matches=[],author_matches=[],date_and_version='UNKNOWN')
 vals=pages[0]['visible_literals'];found=[]
 for role,expected in [('TITLE',TITLE),('AUTHOR',AUTHOR)]:
  found.append([i for i,v in enumerate(vals) if v['role']==role and v['confidence']=='HIGH' and ' '.join(v['text'].split()).casefold()==' '.join(expected.split()).casefold()])
 return dict(status='PRINTED_TITLE_AUTHOR_AGREEMENT_ONLY' if all(found) else 'PRINTED_IDENTITY_UNKNOWN',title_matches=found[0],author_matches=found[1],date_and_version='UNKNOWN')
