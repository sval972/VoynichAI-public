"""Exact development-view bookkeeping; no source normalization or selection."""
from collections import Counter
import hashlib
class IndexSummary:
    def __init__(self):
        self.counts=Counter();self.words={};self.body=Counter();self.word_chars=Counter();self.flag_counts=Counter();self.n=0
    def add(self,row):
        kind=row['kind'];raw=row['text'];self.n+=1;self.counts[kind]+=1
        if kind!='SOURCE_HEADER':self.body.update(raw)
        if kind=='WORD':
            if raw not in self.words:self.words[raw]=dict(count=0,first_byte=row['start_byte'],flags=row['flags'])
            self.words[raw]['count']+=1;self.word_chars.update(raw);self.flag_counts.update(row['flags'])
    def result(self,blob):
        return dict(spans=self.n,counts=dict(self.counts),word_types=[dict(text=w,**self.words[w]) for w in sorted(self.words)],
                    body_codepoints={str(ord(c)):v for c,v in self.body.items()},word_codepoints={str(ord(c)):v for c,v in self.word_chars.items()},
                    word_flag_counts=dict(self.flag_counts),source_sha256=hashlib.sha256(blob).hexdigest())
