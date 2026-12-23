from hashlib import sha256
from tools.E865_reference import precheck as old_check,parse_native

def inspect(receipt,body,asset):
 prior=old_check(receipt,body,asset);status_ok=type(receipt.get('status'))==int and receipt['status']==200;media_ok=any(receipt.get('content_type')==s for s in ('application/octet-stream','application/zip','application/x-wheel+zip'));digest=sha256(body).hexdigest();signature=list(body[:4])==[80,75,3,4]
 if prior['reason']=='STATUS_OR_MEDIA_NOT_READY':cause='MEDIA_OUTSIDE_FROZEN_ALLOWLIST' if status_ok and not media_ok else 'STATUS_OUTSIDE_FROZEN_RULE' if not status_ok else 'OTHER_OR_NO_STATUS_MEDIA_REFUSAL'
 else:cause='OTHER_OR_NO_STATUS_MEDIA_REFUSAL'
 return {'original_status':receipt.get('status'),'original_content_type':receipt.get('content_type'),'original_status200':status_ok,'original_media_in_allowlist':media_ok,'original_precheck_replay':prior,'original_cause':cause,'prediction_status200_media_refusal':prior['reason']=='STATUS_OR_MEDIA_NOT_READY' and status_ok and not media_ok,'retained_bytes':len(body),'Python_SHA256':digest,'expected_SHA256':asset['expected_SHA256'],'expected_size':asset['expected_size'],'nominal_ZIP_PK0304':signature,'eligible_for_new_native':len(body)==asset['expected_size'] and signature and digest==asset['expected_SHA256'],'original_E865_negative_unchanged':True,'no_request_archive_parse_install_model_native':True}

def finish(v,native):
 ready=v['eligible_for_new_native'] and native==v['Python_SHA256'] and native==v['expected_SHA256']
 return {'retained_bytes_verified':ready,'native_SHA256':native,'reason':'RETAINED_BYTES_EXPECTED_PYTHON_NATIVE_MATCH' if ready else 'RETAINED_EXPECTED_OR_NATIVE_IDENTITY_NOT_READY'}
