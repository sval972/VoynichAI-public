"""Independent network-producer transport gate; not PDF-container/book identity."""
def ready_pdf(receipt, body):
    stream = receipt.get('stream') or {}
    return bool(
        receipt.get('status') == 200
        and receipt.get('resolved_url') == receipt.get('url')
        and receipt.get('content_type') == 'application/pdf'
        and receipt.get('error') is None
        and stream.get('complete') and stream.get('eof_seen')
        and stream.get('termination') == 'eof'
        and stream.get('exception') is None
        and stream.get('automatic_retry') is False
        and stream.get('unclassified_error_fragments_appended_to_entity') is False
        and body.startswith(b'%PDF-')
    )
