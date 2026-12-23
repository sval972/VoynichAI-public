"""Conservative classification of already recorded byte-transfer failures."""


def may_resume(run,failure):
    if run.get('status')!='CHECKPOINTED_INCOMPLETE' or run.get('reason')!='NETWORK_RANGE_OR_INTEGRITY_EXCEPTION':return False
    error=failure.get('error',{})
    return error.get('type') in ['URLError','TimeoutError','SSLError'] or (error.get('type')=='ValueError' and error.get('message')=='CHUNK_LENGTH_REFUSED')
