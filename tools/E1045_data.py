import hashlib
from tools import E1045_io as io
from tools.E1040_data import records

def header(row):
 h=row['header'];assert type(h)is dict and type(h['character'])is str and len(h['character'])==1 and type(h['codepoint'])is int and h['codepoint']==ord(h['character'])and h['UTF8_hex']==h['character'].encode('utf8').hex()and h['role']=='trn'and type(h['writer_number'])is int and type(h['repetition'])is int and h['repetition']in [1,2]
 declaration={d['writer_number']:d['site']for d in io.read('data/metadata/E1039_input_spec.json')['TRAIN_writer_declaration']};assert h['writer_number']in declaration and h['site']==declaration[h['writer_number']]
 return [h['codepoint'],h['site'],h['writer_number'],h['repetition']]
def row_hash(row):return hashlib.sha256(io.canonical(row)).hexdigest()
def empty_preflight():return dict(records=0,groups=0,model_segments=0,logical_cells=0,logical_distances=0)
def preflight_row(row,description):return dict(ordinal=row['ordinal'],source_record_SHA256=row_hash(row),header=header(row),**description)
def finish_preflight(total,headers,owned):
 writers={h[2]for h in headers};labels={h[0]for h in headers};keys={(h[2],h[0],h[3])for h in headers};assert len(keys)==len(headers)and keys=={(w,c,r)for w in writers for c in labels for r in [1,2]}
 if not owned:assert len(writers)==40 and len(labels)==97 and len(headers)==7760
 total['logical_distances']=len(headers)**2
 return total
def feature_row(row,bits):return dict(ordinal=row['ordinal'],source_record_SHA256=row_hash(row),header=header(row),bits=bits,domain='UNSUPPORTED_ZERO_EXTENT'if bits is None else'SUPPORTED')
def load_features(path,receipt,p):
 from tools.E1039_container import rows
 result=list(rows(path,receipt,p))
 for f in result:f['_integer']=None if f['bits']is None else int.from_bytes(bytes.fromhex(f['bits']),'little')
 return result
def empty_predictions():return dict(queries=0,unsupported_queries=0,eligible_queries=0,recorded_correct=0,recorded_wrong=0,recorded_abstained=0,wrong_correct=0,wrong_wrong=0,wrong_abstained=0,minimum_distance_histogram={})
def add_prediction(t,r,domain):
 t['queries']+=1;t['unsupported_queries']+=domain=='UNSUPPORTED_ZERO_EXTENT';t['eligible_queries']+=r['eligible_candidates']>0
 for name in ['recorded','wrong']:
  if r[name+'_prediction']is None:t[name+'_abstained']+=1
  elif r[name+'_correct']:t[name+'_correct']+=1
  else:t[name+'_wrong']+=1
 if r['minimum_distance']is not None:
  k=str(r['minimum_distance']);t['minimum_distance_histogram'][k]=t['minimum_distance_histogram'].get(k,0)+1
def secondary(p,role,features,model):
 from importlib import import_module
 parser=import_module('tools.E1039_parser_'+role);d=p['generated_controls'][role];raw=io.local(d['path']).read_bytes();rows=list(parser.parse(raw,io.read('data/metadata/E1039_input_spec.json')));assert len(rows)==1;row=rows[0];key=header(row);matches=[r for r in features if r['header']==key];assert len(matches)==1
 groups=[[tuple(v[:2])for v in g['points']]for g in row['strokes']];bits=model.feature(groups);same=bits==matches[0]['bits'];supported=bits is not None and matches[0]['bits']is not None
 return dict(generated_header_match_unique=True,generated_supported=supported,generated_same_plane=same if supported else None,prediction=None if not supported else same)
def projection(pref,features,predictions,second):
 primary=None if predictions is None else 2*predictions['recorded_correct']>=predictions['queries']and predictions['recorded_correct']>predictions['wrong_correct']
 return dict(preflight=pref,feature_domains=features,predictions=predictions,generated_control=second,primary=primary,secondary=None if second is None else second['prediction'],provided_label_development_not_physical_or_native=True)
