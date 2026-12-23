"""Invented byte chunks only. Trusted inputs are supplied separately from the stream."""
import hashlib
import json


FIELDS = ('source_id', 'source_sha256', 'alphabet', 'format_version', 'page',
          'folio_group', 'split', 'locus_number', 'locus_id')


def _serialize(record):
    return json.dumps(record, ensure_ascii=False, allow_nan=False).encode('utf-8')


def _prepare(approved, selected):
    # Only the signed prefixes and expected selected bytes enter this trie.
    if type(approved) is not tuple or not approved or type(selected) is not dict:
        raise ValueError
    root, keys, lines = {}, set(), []
    for head in approved:
        if type(head) is not dict or tuple(head) != FIELDS:
            raise ValueError
        if any(type(v) is not str or not v for k, v in head.items() if k != 'locus_number'):
            raise ValueError
        page, sep, num = head['locus_id'].partition('.')
        if (not sep or page != head['page'] or not num.isascii() or not num.isdigit()
                or type(head['locus_number']) is not int or int(num) != head['locus_number']):
            raise ValueError
        key = head['source_id'], head['locus_id']
        if key in keys:
            raise ValueError
        keys.add(key)
        row = selected[key]
        if type(row) is not dict or tuple(row)[:len(FIELDS)] != FIELDS:
            raise ValueError
        prefix = _serialize(head)[:-1] + b', '
        target = _serialize(row)
        if not target.startswith(prefix):
            raise ValueError
        node = root
        for octet in prefix:
            node = node.setdefault(octet, {})
        node[None] = len(lines)
        lines.append(target)
    if keys != selected.keys():
        raise ValueError
    return root, lines


def verify(chunks, pin, approved, selected):
    """Return one bit. Pin is (raw digest bytes, byte count, record count, delimiter)."""
    try:
        digest, size, count, eol = pin
        if (type(digest) is not bytes or len(digest) != 32 or type(size) is not int
                or type(count) is not int or min(size, count) <= 0
                or type(eol) is not bytes or eol not in (b'\n', b'\r\n')):
            return False
        root, lines = _prepare(approved, selected)
        hits = [0] * len(lines)
        full = hits.copy()
        whole = hashlib.sha256()
        n = rows = pos = 0
        cr = False
        good = equal = True
        node, slot = root, None
        for chunk in chunks:
            if type(chunk) is not bytes:
                return False
            whole.update(chunk)
            n += len(chunk)
            for octet in chunk:
                if octet == 10:
                    good &= pos > 0 and cr == (eol == b'\r\n')
                    rows += 1
                    if slot is not None and equal and pos == len(lines[slot]):
                        full[slot] += 1
                    node, slot, pos, cr, equal = root, None, 0, False, True
                    continue
                good &= not cr
                cr = octet == 13
                if cr:
                    continue
                if node is not None:
                    node = node.get(octet)
                    if node is not None and None in node:
                        slot = node[None]
                        hits[slot] += 1
                        node = None
                elif slot is not None:
                    equal &= pos < len(lines[slot]) and lines[slot][pos] == octet
                pos += 1
        return (good and not cr and pos == 0 and n == size and rows == count
                and whole.digest() == digest and hits == full == [1] * len(lines))
    except Exception:
        return False
