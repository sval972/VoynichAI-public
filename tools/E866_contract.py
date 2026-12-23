import hashlib
from tools.E865_contract import precheck as old_check,parse_native,CERTUTIL,ASSETS
ASSET=ASSETS[5]

def inspect(receipt,body,asset=ASSET):
 prior=old_check(receipt,body,asset);status=type(receipt.get('status'))is int and receipt['status']==200;media=receipt.get('content_type')in ['application/octet-stream','application/zip','application/x-wheel+zip'];identity=len(body)==asset['expected_size'] and body[:4]==b'PK\x03\x04' and hashlib.sha256(body).hexdigest()==asset['expected_SHA256']
 return dict(original_status=receipt.get('status'),original_content_type=receipt.get('content_type'),original_status200=status,original_media_in_allowlist=media,original_precheck_replay=prior,original_cause='MEDIA_OUTSIDE_FROZEN_ALLOWLIST' if prior['reason']=='STATUS_OR_MEDIA_NOT_READY' and status and not media else 'STATUS_OUTSIDE_FROZEN_RULE' if prior['reason']=='STATUS_OR_MEDIA_NOT_READY' and not status else 'OTHER_OR_NO_STATUS_MEDIA_REFUSAL',prediction_status200_media_refusal=prior['reason']=='STATUS_OR_MEDIA_NOT_READY' and status and not media,retained_bytes=len(body),Python_SHA256=hashlib.sha256(body).hexdigest(),expected_SHA256=asset['expected_SHA256'],expected_size=asset['expected_size'],nominal_ZIP_PK0304=body[:4]==b'PK\x03\x04',eligible_for_new_native=identity,original_E865_negative_unchanged=True,no_request_archive_parse_install_model_native=True)

def finish(value,native):
 ready=value['eligible_for_new_native'] and native==value['Python_SHA256']==value['expected_SHA256']
 return dict(retained_bytes_verified=ready,native_SHA256=native,reason='RETAINED_BYTES_EXPECTED_PYTHON_NATIVE_MATCH' if ready else 'RETAINED_EXPECTED_OR_NATIVE_IDENTITY_NOT_READY')
