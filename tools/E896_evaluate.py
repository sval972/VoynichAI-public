"""Metadata readiness and weak discovery prediction; never a decipherment gate."""
def evaluate(acq,producer,reference,pipeline):
 gates={'all_children_ended':pipeline.get('all_children_ended')is True,'pipeline_complete':pipeline.get('complete')is True,'one_GET':acq.get('GETs_started')==1,'http_entity_complete':acq.get('success')is True and acq.get('EOF')is True,'two_records_present':producer is not None and reference is not None,'producer_reference_equal':producer is not None and producer==reference}
 if producer is not None:gates['stream_identity_agrees']=producer.get('SHA256')==acq.get('stream_SHA256') and producer.get('entity_bytes')==acq.get('entity_bytes')
 else:gates['stream_identity_agrees']=False
 ready=all(gates.values());data=producer['metadata']if ready else None
 return dict(gates=gates,technical_ready=ready,P1='CATALOGUE_METADATA_ONLY'if ready else 'NOT_READY',prediction_at_least_one_literal_Voynich_title=any(x['literal_Voynich_title']is True for x in data['records'])if ready else None,metadata=data)
