"""Pure HTML entity readiness only; no text/HTML interpretation."""
def transport_ready(r):
    s=r.get('stream')
    return bool(r.get('status')==200 and r.get('url')==r.get('resolved_url') and r.get('content_type')=='text/html'
        and (r.get('content_encoding') or '').strip().casefold() in ['', 'identity'] and r.get('error') is None
        and s and s['complete'] and s['eof_seen'] and s['termination']=='eof' and s['exception'] is None
        and s['declared_length_matches'] is not False and not s['automatic_retry']
        and not s['unclassified_error_fragments_appended_to_entity'])
