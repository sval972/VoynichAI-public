"""Conservative IVTFF 2.x reader. Raw source is authoritative; no silent normalization."""
from __future__ import annotations
import hashlib
import re
from collections import Counter

LOCUS = re.compile(r'^<(?P<page>f[^.>]+)\.(?P<number>\d+),(?P<locator>.)(?P<kind>[A-Z][a-z0-9])(?:;(?P<transcriber>[^>]))?>(?P<text>.*)$')
PAGE = re.compile(r'^<(f[^.>]+)>(.*)$')
INLINE = re.compile(r'<([^<>]*)>')
BASIC_EVA = re.compile(r'[abcdefghijklmnopqrstuvxyz]+(?:\.[abcdefghijklmnopqrstuvxyz]+)*')


def folio_group(page):
    # The Rosettes foldout spans folios 85/86; keep the entire structure together.
    if page == 'fRos' or re.match(r'f(?:85|86)[rv]', page):
        return 'f85_f86'
    match = re.match(r'f(\d+)[rv]', page)
    if not match:
        raise ValueError(f'Unknown folio identifier {page}')
    return 'f' + match[1]


def split_assignment(group):
    bucket = int(hashlib.sha256(('VoynichAI-split-v1|' + group).encode()).hexdigest()[:16], 16) % 100
    split = 'train' if bucket < 60 else ('validation' if bucket < 80 else 'test')
    override = 'Raw format examples examined before splitting' if group in {'f1', 'f2'} else None
    return {'split': 'train' if override else split, 'hash_bucket': bucket, 'override': override}


def logical_lines(text):
    """Yield start/end source line numbers, exact physical text, and unwrapped line."""
    pending = ''
    raw = []
    start = None
    for number, line in enumerate(text.splitlines(), 1):
        if start is not None:
            if not line.startswith('/'):
                raise ValueError(f'Continuation missing slash at line {number}')
            pending += line[1:]
            raw.append(line)
        else:
            start, pending, raw = number, line, [line]
        if pending.endswith('/'):
            pending = pending[:-1]
            continue
        yield start, number, '\n'.join(raw), pending
        start = None
    if start is not None:
        raise ValueError('Unterminated wrapped locus')


def split_segments(text):
    """Keep punctuation inside uncertain readings/ligatures; preserve boundary type."""
    segments, boundaries, buffer = [], [], ''
    square = curly = 0
    for char in text:
        if char == '[': square += 1
        if char == ']': square -= 1
        if char == '{': curly += 1
        if char == '}': curly -= 1
        if square < 0 or curly < 0:
            raise ValueError('Unbalanced annotation')
        if char in '.,' and not square and not curly:
            segments.append(buffer)
            boundaries.append('certain' if char == '.' else 'uncertain')
            buffer = ''
        else:
            buffer += char
    segments.append(buffer)
    if square or curly:
        raise ValueError('Unclosed annotation')
    return segments, boundaries


def text_view(raw_text):
    flags = set()
    comments = []
    def remove_comment(match):
        value = match.group(1)
        comments.append(value)
        if value.startswith('!') and re.search(r'truncat|cut off|incomplete', value, re.I):
            flags.add('truncated')
        if value in {'-', '~'}:
            flags.add('drawing_interruption')
            return '.'
        if value in {'%', '$'} or value.startswith('!') or re.fullmatch(r'@[A-Z]=.', value):
            return ''
        raise ValueError(f'Unsupported inline annotation <{value}>')
    cleaned = INLINE.sub(remove_comment, raw_text)
    # Whitespace in an IVTFF record is layout, not a manuscript word boundary.
    cleaned = re.sub(r'\s+', '', cleaned)
    if '<' in cleaned or '>' in cleaned:
        raise ValueError('Malformed inline annotation')
    segments, boundaries = split_segments(cleaned)
    if 'uncertain' in boundaries: flags.add('uncertain_space')
    if '[' in cleaned: flags.add('alternative_reading')
    if '?' in cleaned: flags.add('illegible')
    if '{' in cleaned: flags.add('ligature')
    if '@' in cleaned: flags.add('rare_code')
    if re.search(r'[A-Z]', cleaned): flags.add('uppercase')
    if not BASIC_EVA.fullmatch(cleaned): flags.add('not_plain_lowercase_eva')
    if any(not x for x in segments): flags.add('empty_segment')
    return {
        'text_without_comments': cleaned,
        'segments': segments, 'boundaries': boundaries,
        'inline_annotations': comments,
        'alternatives': [{'start': m.start(), 'end': m.end(), 'readings': m.group(1).split(':')}
                         for m in re.finditer(r'\[([^\]]+)\]', cleaned)],
        'flags': sorted(flags),
        'strict_tokens': cleaned.split('.') if BASIC_EVA.fullmatch(cleaned) else None,
    }


def parse_ivtff(text, source_id, source_hash):
    physical = text.splitlines()
    if not physical or not physical[0].startswith('#=IVTFF '):
        raise ValueError('Missing IVTFF header')
    header = physical[0].split()
    if len(header) < 3 or not header[2].startswith('2.'):
        raise ValueError('Only standard IVTFF 2.x page/locus identifiers supported')
    alphabet, version = header[1:3]
    rows, pages, seen = [], {}, set()
    page = None
    page_variables = {}
    effective = {}
    for start, end, raw, line in logical_lines(text):
        if not line or line.startswith('#'):
            continue
        locus = LOCUS.match(line)
        if locus:
            item = locus.groupdict()
            if item['page'] != page:
                raise ValueError(f'Locus/page mismatch at source line {start}')
            key = (page, int(item['number']), item['transcriber'])
            if key in seen:
                raise ValueError(f'Duplicate witness/locus: {key}')
            seen.add(key)
            for tag, value in re.findall(r'<@([A-Z])=(.)>', item['text']):
                if page_variables.get(tag) != '@':
                    raise ValueError(f'Text tag overrides unmarked page variable {tag} at {start}')
                if value == '@':
                    effective.pop(tag, None)
                else:
                    effective[tag] = value
            view = text_view(item['text'])
            group = folio_group(page)
            rows.append({
                'source_id': source_id, 'source_sha256': source_hash,
                'alphabet': alphabet, 'format_version': version,
                'page': page, 'folio_group': group, 'split': split_assignment(group)['split'],
                'locus_number': int(item['number']), 'locus_id': f"{page}.{item['number']}",
                'locator': item['locator'], 'locus_type': item['kind'],
                'transcriber': item['transcriber'], 'source_line_start': start, 'source_line_end': end,
                'raw_source_lines': raw, 'raw_text': item['text'].strip(),
                'page_variables': dict(page_variables), 'effective_variables': dict(effective),
                'paragraph_start': '<%>' in item['text'], 'paragraph_end': '<$>' in item['text'],
                'invalid_locus': item['locator'] == '!', **view,
            })
        else:
            match = PAGE.match(line)
            if not match:
                raise ValueError(f'Unsupported source line {start}: {line[:90]}')
            page = match.group(1)
            if page in pages:
                raise ValueError(f'Repeated page header: {page}')
            page_variables = dict(re.findall(r'\$([A-Z])=(.)', match.group(2)))
            effective = {k: v for k, v in page_variables.items() if v != '@'}
            pages[page] = dict(page_variables)
    linked = set()
    for row in rows:
        if row['locator'] in {'=', '~', '&', '/'}:
            linked.add((row['page'], row['locus_number']))
            linked.add((row['page'], row['locus_number'] - 1))
    for row in rows:
        reasons = list(row['flags'])
        if alphabet not in {'Eva-', 'EvaT'}: reasons.append('not_eva_witness')
        if row['locus_type'] not in {'P0', 'P1'}: reasons.append('not_P0_P1')
        if row['invalid_locus']: reasons.append('invalid_locus')
        if (row['page'], row['locus_number']) in linked: reasons.append('linked_fragment')
        if row['strict_tokens'] is None or len(row['strict_tokens']) < 3: reasons.append('fewer_than_3_strict_tokens')
        row['line_analysis_exclusions'] = sorted(set(reasons))
        row['line_analysis_eligible'] = not reasons
    return rows, {'source_id': source_id, 'alphabet': alphabet, 'format_version': version,
                  'pages': len(pages), 'loci': len(rows), 'invalid_loci': sum(x['invalid_locus'] for x in rows),
                  'locus_types': dict(sorted(Counter(x['locus_type'] for x in rows).items()))}
