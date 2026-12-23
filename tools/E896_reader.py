import json
def text(a):
 v={'scope':'E896','P0':a['P0'],'P1':a['evaluation']['P1'],'technical_ready':a['evaluation']['technical_ready'],'prediction':a['evaluation']['prediction_at_least_one_literal_Voynich_title'],'gates':a['evaluation']['gates'],'metadata':a['evaluation']['metadata'],'known_prior_DOI_overlap':a['known_prior_DOI_overlap'],'limits':'Catalogue metadata only; no abstracts/full methods/native examples/first-use or independence claim. Prior article access scopes remain closed.'}
 s=json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n'
 if len(s)>32000:raise ValueError('one-projection cap; no shortened replacement')
 return s
