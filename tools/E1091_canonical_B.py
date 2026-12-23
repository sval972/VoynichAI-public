"""Bounded MuPDF canonical metadata syntax, not a general raw-PDF parser."""
import re
class Ref(tuple):
    def __new__(cls,x,g):return tuple.__new__(cls,(x,g))
class Name(str):pass
class Opaque(str):pass
def parse(text,cap=65536):
    if type(text)is not str or len(text.encode('utf8'))>cap:raise ValueError('Canonical bound')
    at=0;tokens=[]
    while at<len(text):
        c=text[at]
        if c.isspace():at+=1;continue
        if text.startswith('<<',at)or text.startswith('>>',at):tokens.append(text[at:at+2]);at+=2;continue
        if c in '[]':tokens.append(c);at+=1;continue
        if c=='(':
            start=at;at+=1;depth=1
            while at<len(text)and depth:
                if text[at]=='\\':at+=2;continue
                if text[at]=='(':depth+=1
                elif text[at]==')':depth-=1
                at+=1
            if depth:raise ValueError('Literal string')
            tokens.append(Opaque(text[start:at]));continue
        if c=='<':
            end=text.find('>',at+1)
            if end<0 or re.search('[^0-9a-fA-F\\s]',text[at+1:end]):raise ValueError('Hex string')
            tokens.append(Opaque(text[at:end+1]));at=end+1;continue
        m=re.match(r'/[^\s<>\[\]()%/]+',text[at:])
        if m:
            raw=m[0][1:]
            if re.search(r'#(?![0-9a-fA-F]{2})',raw):raise ValueError('Name escape')
            tokens.append(Name(re.sub(r'#([0-9a-fA-F]{2})',lambda z:chr(int(z[1],16)),raw)));at+=len(m[0]);continue
        m=re.match(r'(?:[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)|true|false|null|R)(?=$|[\s<>\[\]()/])',text[at:])
        if not m:raise ValueError('Unsupported canonical token')
        word=m[0];tokens.append(int(word)if re.fullmatch('[+-]?[0-9]+',word)else float(word)if re.fullmatch('[+-.0-9]+',word)else word);at+=len(word)
        if len(tokens)>20000:raise ValueError('Token cap')
    if len(tokens)>20000:raise ValueError('Token cap')
    index=0
    def value(depth=0):
        nonlocal index
        if depth>32 or index>=len(tokens):raise ValueError('Canonical depth/EOF')
        t=tokens[index];index+=1
        if type(t)is str and t=='<<':
            out={}
            while index<len(tokens)and tokens[index]!='>>':
                key=tokens[index];index+=1
                if type(key)is not Name or key in out:raise ValueError('Dictionary key')
                out[key]=value(depth+1)
            if index>=len(tokens):raise ValueError('Dictionary EOF')
            index+=1;return out
        if type(t)is str and t=='[':
            out=[]
            while index<len(tokens)and tokens[index]!=']':out.append(value(depth+1))
            if index>=len(tokens):raise ValueError('Array EOF')
            index+=1;return out
        if type(t)is int and index+1<len(tokens)and type(tokens[index])is int and type(tokens[index+1])is str and tokens[index+1]=='R':
            g=tokens[index];index+=2
            if t<1 or not 0<=g<=65535:raise ValueError('Reference')
            return Ref(t,g)
        if type(t)is str:
            if t=='null':return None
            if t in ['true','false']:return t=='true'
            raise ValueError('Unexpected token')
        return t
    result=value()
    if index!=len(tokens):raise ValueError('Canonical trailing value')
    return result
