"""Exact JSON-index extraction; duplicate keys and nonstring text are rejected."""
import json,hashlib

def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError('Duplicate JSON key')
        out[k]=v
    return out

def extract_hebrew(raw):
    doc=json.loads(raw.decode('utf-8'),object_pairs_hook=unique_pairs)
    if not isinstance(doc.get('text'),list) or not all(isinstance(v,str) for v in doc['text']):raise ValueError('Flat string array required')
    rows=[dict(id='paragraph:'+str(i+1),json_pointer='/text/'+str(i),paragraph=i+1,text=s,value_sha256=hashlib.sha256(s.encode('utf-8')).hexdigest(),role='introduction') for i,s in enumerate(doc['text'])]
    return {k:v for k,v in doc.items() if k!='text'},rows
