"""Buffer-only membership predicate. No persistence, paths or dependency on a database."""
from dataclasses import dataclass
from hashlib import sha256
import json
import re


CAP = 256 * 2**20
CHUNK = 2**20


@dataclass(frozen=True, slots=True)
class Commitment:
    digest: bytes
    count: int


def _require(ok):
    if not ok:
        raise ValueError


def _object(pairs):
    data = dict(pairs)
    _require(len(pairs) == len(data))
    return data


def _raw(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False).encode("utf-8")


def _prepare(roster, constants, candidates):
    # Build approved bytes before examining any selected JSON.
    prefixes = {}
    for source, locus, page, group, split in roster:
        fingerprint, alphabet, version = constants[source]
        _require(all(type(x) is str and x for x in
                     (source, locus, page, group, split, fingerprint, alphabet, version)))
        _require(re.fullmatch('[0-9a-f]{64}', fingerprint) and split in ('train', 'validation'))
        p, _, digits = locus.partition('.')
        _require(p == page and digits.isascii() and digits.isdecimal())
        number = int(digits)
        _require(number > 1 and digits == str(number))
        head = dict(source_id=source, source_sha256=fingerprint, alphabet=alphabet,
                    format_version=version, page=page, folio_group=group, split=split,
                    locus_number=number, locus_id=locus)
        key = source, locus
        _require(key not in prefixes)
        prefixes[key] = _raw(head)[:-1] + b', '
    _require(prefixes)
    trie, targets = {}, []
    for source, locus, transcriber, text in candidates:
        _require(all(type(x) is str for x in (source, locus, transcriber, text)))
        prefix = prefixes.pop((source, locus))
        row = json.loads(text, object_pairs_hook=_object)
        _require(type(row) is dict and json.dumps(row, allow_nan=False) == text)
        who = row['transcriber']
        _require(who is None or (type(who) is str and len(who) == 1))
        _require((who or '') == transcriber)
        target = _raw(row)
        _require(target.startswith(prefix))
        node = trie
        for byte in prefix:
            node = node.setdefault(byte, {})
        _require(not node)
        node[None] = len(targets)
        targets.append(target)
    _require(not prefixes)
    return trie, targets


def _consume(chunks, digest, count, root, targets):
    whole = sha256()
    hits = [0] * len(targets)
    full = hits.copy()
    size = rows = pos = 0
    good = equal = True
    cr = False
    delimiter = slot = None
    node = root
    for chunk in chunks:
        _require(type(chunk) is bytes and 0 < len(chunk) <= CHUNK)
        size += len(chunk)
        _require(size <= CAP)
        whole.update(chunk)
        for byte in chunk:
            if byte == 10:
                if delimiter is None:
                    delimiter = cr
                good &= pos > 0 and cr == delimiter
                if slot is not None and equal and pos == len(targets[slot]):
                    full[slot] += 1
                rows += 1
                node, slot, pos, cr, equal = root, None, 0, False, True
                continue
            good &= not cr
            cr = byte == 13
            if cr:
                continue
            if node is not None:
                node = node.get(byte)
                if node is not None and None in node:
                    slot = node[None]
                    hits[slot] += 1
                    node = None
            elif slot is not None:
                equal &= pos < len(targets[slot]) and targets[slot][pos] == byte
            pos += 1
    return (good and not cr and pos == 0 and rows == count and whole.digest() == digest
            and hits == full == [1] * len(targets))


def check(pin, roster, constants, candidates, chunks):
    """One Boolean. Only a complete successful stream can return True."""
    try:
        _require(type(pin) is Commitment)
        digest, count = pin.digest, pin.count
        _require(type(digest) is bytes and len(digest) == 32 and type(count) is int and count > 0)
        root, targets = _prepare(roster, constants, candidates)
        return _consume(chunks, digest, count, root, targets)
    except Exception:
        return False
