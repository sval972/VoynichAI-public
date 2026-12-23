from pathlib import Path
from tools import E895_io as io
from tools.E895_schema import complete,reference,verify,canonical,validate_required
from tools.E895_alternate import decode,score
from tools.E893_verify import check as original_check,evaluate as original_evaluate
from tools.E893_scores import maxabs,decisions
from tools.E883_reference import asset_table
def execute(documents,controller,mode,completion,synthetic=False,inventory=None):
 original=documents['configuration'];declared=documents['completed'];generated=complete(original,controller['declared_additions'])if mode=='producer'else reference(original,controller['declared_additions']);assert generated==declared and canonical(original)==completion['original_semantic_SHA256']and canonical(declared)==completion['completed_semantic_SHA256'];verify(original,declared,controller['declared_additions']);validate_required(declared,completion['required_production_keys'])
 asset=controller['BPE_asset'];raw=Path(asset['path']).read_bytes();definition=asset_table(raw,asset['SHA256'],controller['BPE_plain_SHA256']);assert (definition['BOS'],definition['EOS'],definition['vocab_size'])==(49406,49407,49408)and declared['tokenizer_BOS']==definition['BOS']and declared['tokenizer_EOS']==definition['EOS']
 if synthetic:records=[documents[m]for m in ['producer','reference']];old_status='SOURCE_FREE_PROVENANCE_SIMULATION'
 else:
  old=original_check(controller['original_run_root'],controller['original_configuration_path']);assert old['P0']=='PASS_SCOPED_PROVENANCE'and old['P1']=='NOT_READY'and old['prediction_RAW4_MASKED4_all_unique_correct']is None;records=[old[m+'_record']for m in ['producer','reference']];assert records==[documents[m]for m in ['producer','reference']];inventory=io.inventory();old_status=old['P0']
 baseline=original_evaluate(records,declared,inventory,controller['original_run_root'],synthetic);alternate=[];alternate_ready=baseline['technical_ready']
 if baseline['technical_ready']:
  dims=declared['qualification_embedding_dimension']if synthetic else 512
  for record,check in zip(records,baseline['worker_checks']):
   value=record['value'];a=decode(io.local(value['image_embeddings']['path']).read_bytes(),26,dims);b=decode(io.local(value['text_embeddings']['path']).read_bytes(),4,dims);scores=score(a,b);error=maxabs(scores,[r['scores']for r in check['F64']['rows']]);d=decisions(scores,declared['design']['plate_order'],declared['primary_margin']);same=all((x['top1_plate'],x['unique'],x['correct'])==(y['top1_plate'],y['unique'],y['correct'])for x,y in zip(d['rows'],check['F64']['rows'])if x['recipe']=='PRIMARY'and x['condition']in ['RAW','MASKED']);valid=error<=controller['alternate_F64_tolerance']and same;alternate.append(dict(valid=valid,maxabs=error,primary_decisions_agree=same,scores=scores));alternate_ready=alternate_ready and valid
 technical=bool(baseline['technical_ready']and alternate_ready);prediction=baseline['primary_pass']if technical else None;views=[]
 for record in records:
  v=record['value'];views.append(dict(value=dict(progress=v['progress'],diagnostic=v['diagnostic'],tokenizer={k:v['tokenizer'][k]for k in ['nonpadding_lengths','SHA256']},image_embeddings={'SHA256':v['image_embeddings']['SHA256']},text_embeddings={'SHA256':v['text_embeddings']['SHA256']})))
 assert canonical(declared)==completion['completed_semantic_SHA256'];return dict(evaluation_complete=True,technical_ready=technical,prediction_RAW4_MASKED4_all_unique_correct=prediction,original_configuration_semantic_SHA256=canonical(original),completed_configuration_semantic_SHA256=canonical(declared),only_declared_additions=controller['declared_additions'],BPE_definition=dict(BOS=definition['BOS'],EOS=definition['EOS'],vocab_size=definition['vocab_size']),production_schema_complete=True,original_provenance_recheck=old_status,baseline=baseline,alternate=alternate,model_views=views,no_new_model_pixels_package_tokenizer_or_native_use=True,diagnostic=None)
