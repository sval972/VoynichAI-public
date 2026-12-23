from pathlib import Path
class TraceCap(BaseException):pass
def projection(rows,config):
 missing=[k for k in ['tokenizer_BOS','tokenizer_EOS']if k not in config];prediction=True
 for row in rows:
  first=row['markers'][0]if row['markers']else None;prediction=bool(prediction and row['validator_returned_valid']is False and row['state_valid']is True and row['accepted_F64_returned']is False and row['trace_restored']is True and first and first['exception_type']=='KeyError'and first['key']=='tokenizer_BOS'and first['function']=='worker'and'tokenizer_BOS'in missing)
 return dict(roles=rows,missing_static_tokenizer_keys=missing,prediction_missing_BOS_is_first_failure=prediction,no_recognition_scores_or_decisions=True,original_E893_result_unchanged=True)
