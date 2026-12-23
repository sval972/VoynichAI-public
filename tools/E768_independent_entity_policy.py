"""Independent entity signal predicate, separately checked against fixed controls."""
def entity_ready(r):
    if r.get('status')!=200 or r.get('content_type')!='text/html' or r.get('resolved_url')!=r.get('url'):return False
    if r.get('error') is not None or (r.get('content_encoding') or '').lower().strip() not in ('','identity'):return False
    t=r.get('stream')
    if not t:return False
    return bool(t['complete'] and t['eof_seen'] and t['termination']=='eof' and t['exception'] is None
        and t['declared_length_matches'] is not False and t['automatic_retry'] is False
        and t['unclassified_error_fragments_appended_to_entity'] is False)
