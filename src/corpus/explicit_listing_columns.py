"""Retain literal accessibility labels by explicit row and column; no interpretation."""
from html.parser import HTMLParser

VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
class Columns(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.stack=[];self.rows=[];self.row=None;self.column=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs);depth=len(self.stack)+1
        if a.get('role')=='row' and a.get('data-target')=='doc':
            if self.row is not None:raise ValueError('Nested document row')
            ids=[v for k,v in attrs if k=='data-id']
            if len(ids)!=1:raise ValueError('Unique row ID required')
            self.row=dict(doc_id=ids[0],columns=[],raw_row_tag=self.get_starttag_text(),depth=depth)
        if self.row is not None and 'data-column-id' in a:
            if self.column is not None:raise ValueError('Nested column')
            self.column=dict(column_id=a['data-column-id'],labels=[],raw_column_tag=self.get_starttag_text(),depth=depth);self.row['columns'].append(self.column)
        if self.column is not None:
            labels=[v for k,v in attrs if k=='aria-label']
            if len(labels)>1:raise ValueError('Duplicate label attribute')
            if labels:self.column['labels'].append(dict(value=labels[0],raw_tag=self.get_starttag_text()))
        if tag not in VOID:self.stack.append(tag)
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:self.handle_endtag(tag)
    def handle_endtag(self,tag):
        if tag in VOID:return
        if not self.stack or self.stack[-1]!=tag:raise ValueError('Malformed markup')
        depth=len(self.stack)
        if self.column is not None and self.column['depth']==depth:self.column=None
        if self.row is not None and self.row['depth']==depth:
            self.row.pop('depth');self.rows.append(self.row);self.row=None
        self.stack.pop()
    def close(self):
        super().close()
        if self.row is not None:raise ValueError('Unclosed row')
def parse_columns(text):
    if type(text) is not str or len(text)>4194304:raise ValueError('Bounded literal HTML required')
    p=Columns();p.feed(text);p.close();return p.rows
