import urllib.parse,time
def resource_allowed(original,new):
    a=urllib.parse.urlsplit(original);b=urllib.parse.urlsplit(new)
    return a.scheme==b.scheme=='https' and (a.netloc,a.path,a.query)==(b.netloc,b.path,b.query) and not b.username and not b.password
def copy_body(response,output,cap,deadline):
    if type(cap) is not int or cap<1:raise ValueError('Positive integer cap required')
    count=0
    while True:
        if time.monotonic()>deadline:raise TimeoutError('Metadata deadline; partial bytes retained')
        chunk=response.read(4096)
        if not chunk:break
        output.write(chunk);output.flush();count+=len(chunk)
        if count>cap:raise ValueError('Metadata cap; partial bytes retained')
    return count
