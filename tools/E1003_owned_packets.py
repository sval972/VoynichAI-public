"""Owned fixtures only; no network calls or import-time writes."""
import json,urllib.error
from email.message import Message
from tools import E1003_io as io
from tools.E1003_request import acquire_one
def defaults():
 return dict(id=42,full_name='brendenlake/omniglot',private=False,fork=False,archived=False,disabled=False,default_branch='master',license={'name':'Owned license','spdx_id':'OWNED','html_url':'https://owned.invalid/license'},unused='owned unselected metadata'),dict(ref='refs/heads/master',object={'type':'commit','sha':'a'*40},unused=True)
class Response:
 def __init__(self,url,body,status=200):
  self.url=url;self.body=body;self.status=status;self.headers=Message();self.headers['Content-Type']='application/json; charset=utf-8';self.headers['Content-Length']=str(len(body))
 def getcode(self):return self.status
 def geturl(self):return self.url
 def read(self,n):return self.body[:n]
 def close(self):pass
class Opener:
 def __init__(self,body,status=200,error=False):self.body=body;self.status=status;self.error=error;self.calls=0
 def open(self,request,timeout):
  self.calls+=1
  if self.error:raise urllib.error.URLError('owned private source error')
  return Response(request.full_url,self.body,self.status)
def pair(root,values=None,bodies=None,error_slot=None,status_slot=None):
 assert io.local(root).is_relative_to(io.local(io.BASE+'/qualification'))
 io.local(root).mkdir(parents=True,exist_ok=False);values=defaults()if values is None else values;paths=[]
 for slot in range(2):
  body=bodies[slot]if bodies is not None else json.dumps(values[slot],ensure_ascii=False,separators=(',',':')).encode('utf8');opener=Opener(body,404 if slot==status_slot else 200,slot==error_slot);acquire_one(slot,root+'/'+str(slot),opener);assert opener.calls==1;paths.append(root+'/'+str(slot)+'/packet.json')
 return paths
