"""Keep a verified contiguous prefix and use smaller byte ranges after it."""
from src.corpus.range_chunk_integrity import planned_ranges


def mixed_ranges(prefix,total,chunk_bytes):
    if type(total) is not int or total<1 or type(chunk_bytes) is not int or chunk_bytes<1:
        raise ValueError('Positive integer source and chunk sizes required')
    ranges=[];next_byte=0
    for row in prefix:
        a,b=row['start'],row['end']
        if type(a) is not int or type(b) is not int or a!=next_byte or b<a or b>=total:
            raise ValueError('Prefix must be ordered, nonoverlapping, contiguous and within source')
        ranges.append((a,b));next_byte=b+1
    if next_byte<total:ranges.extend((a+next_byte,b+next_byte) for a,b in planned_ranges(total-next_byte,chunk_bytes))
    return ranges
