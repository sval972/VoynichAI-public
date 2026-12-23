"""Producer/request route predicate; reference has an independent interpretation."""
from urllib.parse import urlsplit
import re
ID='americanmedicina00mill'
def redirect(location,name):
 if type(location)is not str or not 1<=len(location)<=2048 or not location.isascii():return False
 if any(ord(c)<=32 or ord(c)==127 for c in location)or any(c in location for c in ['%','\\','?','#','@']):return False
 try:u=urlsplit(location)
 except ValueError:return False
 if u.scheme!='https'or u.username is not None or u.password is not None:return False
 if u.netloc!=u.hostname or u.port is not None or u.query or u.fragment:return False
 host=u.hostname
 if not host or len(host)>253 or host!=host.lower()or not(host=='archive.org'or host.endswith('.archive.org')):return False
 if any(re.fullmatch('[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',s)is None for s in host.split('.')):return False
 return re.fullmatch(r'/(?:[0-9]{1,6}/)?items/'+ID+'/'+re.escape(name),u.path)is not None
