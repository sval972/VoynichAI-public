"""Lossless source framing only; no word extraction or orthographic changes."""
import hashlib

def inspect_frame(blob):
    if not isinstance(blob,bytes):raise ValueError('Original bytes required')
    if b'\0' in blob:raise ValueError('NUL is not an admitted text frame')
    text=blob.decode('utf8',errors='strict');first=text.splitlines()[0] if text else ''
    if first not in ['######OpenITI#','\ufeff######OpenITI#']:raise ValueError('Literal OpenITI magic line required')
    marker='#META#Header#End#'
    if text.count(marker)!=1:raise ValueError('One explicit header boundary required')
    end=text.index(marker)+len(marker);header=text[:end];offset=len(header.encode('utf8'));body=blob[offset:]
    if not body.decode('utf8').strip(' \t\r\n'):raise ValueError('Nonempty body required')
    return dict(format='OPENITI_FRAME_INSPECTION_V1',source_sha256=hashlib.sha256(blob).hexdigest(),
                bytes=len(blob),utf8_strict=True,has_utf8_bom=blob.startswith(b'\xef\xbb\xbf'),
                header_text=header,header_end_character_offset=end,body_start_byte_offset=offset,
                body_bytes=len(body),body_sha256=hashlib.sha256(body).hexdigest(),
                header_metadata_lines=[line for line in header.splitlines(keepends=True) if line.startswith('#META# ')],
                CRLF_count=blob.count(b'\r\n'),bare_LF_count=blob.count(b'\n')-blob.count(b'\r\n'),
                bare_CR_count=blob.count(b'\r')-blob.count(b'\r\n'),final_LF=blob.endswith(b'\n'),
                has_page_marker_prefix=b'PageV' in body,has_continuation_marker=b'~~' in body,
                source_unchanged=True,no_tokenization_or_normalization=True,
                quality_accuracy_rights_and_corpus_admission_not_established=True)
