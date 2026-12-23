"""Separate exact-word identity gate, permitted case/layout whitespace only."""
def printed_identity(obs):
 found=[x for x in obs if x['PDF_page']==1]
 title=[];author=[]
 if len(found)==1 and found[0]['view_status']=='COMPLETE':
  names={'TITLE':'a generative grammar underlying the voynich manuscript, the pastiche hypothesis: evidence from large language models','AUTHOR':'nicolas turenne'}
  for n,v in enumerate(found[0]['visible_literals']):
   role=v['role']
   if role in names and v['confidence']=='HIGH' and ' '.join(v['text'].casefold().split())==names[role]:
    (title if role=='TITLE' else author).append(n)
 return {'status':'PRINTED_TITLE_AUTHOR_AGREEMENT_ONLY' if title and author else 'PRINTED_IDENTITY_UNKNOWN','title_matches':title,'author_matches':author,'date_and_version':'UNKNOWN'}
