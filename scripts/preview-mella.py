#!/usr/bin/env python3
"""Local website review with an explicit rehearsal link; never an internet gateway."""
import argparse,json,mimetypes,subprocess
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse,parse_qs,quote
from urllib.request import urlopen
SITE=Path(__file__).resolve().parents[1]
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def output(self,status,body,kind='text/html; charset=utf-8',location=None):
  self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store');self.send_header('X-Robots-Tag','noindex, nofollow');self.send_header('X-Content-Type-Options','nosniff')
  if location:self.send_header('Location',location)
  self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def do_GET(self):
  if self.headers.get('Host')!='127.0.0.1:'+str(self.server.server_port):return self.output(403,b'Local preview only.')
  u=urlparse(self.path);route=u.path
  if route in ['/mella/encounter.json','/mella/encounter']:
   gateway=self.server.gateway
   try:
    with urlopen(gateway+'/api/info',timeout=2) as r:info=json.load(r)
    protected=info.get('human_reply_required') is True
    if self.server.protected!=protected:raise ValueError('Configured gateway mode does not match.')
    available=True
   except Exception:available=False
   if route=='/mella/encounter':
    if not available:return self.output(503,b'<p>The selected private encounter is paused. No registration or message was sent.</p><a href="/mella/">Return to Mella</a>')
    intent=parse_qs(u.query).get('intent',['conversation'])[0]
    if intent not in ['conversation','message','testing']:return self.output(400,b'Unknown encounter.')
    return self.output(303,b'',location=gateway+'/?intent='+quote(intent))
   data={'version':1,'available':available,'url':'/mella/encounter' if available else None,'label':('Private registered trial' if self.server.protected else 'Private rehearsal') if available else 'Private encounter paused','message':('This local website preview opens the protected browser trial. It is not publicly accessible.' if self.server.protected else 'This local website preview opens the working rehearsal. Registration uses a separate test authority; messages stay in the preview inbox. Nothing is emailed.') if available else 'The selected private encounter is paused. No public registration or messaging is available.'}
   return self.output(200,json.dumps(data).encode(),'application/json')
  relative=route.lstrip('/')+('index.html' if route.endswith('/') else '')
  p=SITE/relative
  if relative not in self.server.allowed or p.is_symlink() or not p.is_file():return self.output(404,b'Not found.')
  return self.output(200,p.read_bytes(),mimetypes.guess_type(p.name)[0] or 'application/octet-stream')
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8764);parser.add_argument('--protected',action='store_true');a=parser.parse_args()
 allowed=set(subprocess.check_output(['git','-C',str(SITE),'ls-files','-z'],text=True).split('\0'))
 allowed={p for p in allowed if not any(x.startswith('.') or x in ['scripts','tests','docs','templates'] for x in Path(p).parts)}
 s=ThreadingHTTPServer(('127.0.0.1',a.port),Handler);s.allowed=allowed;s.protected=a.protected;s.gateway='http://127.0.0.1:'+('8740' if a.protected else '8738')
 print('Mella website preview: http://127.0.0.1:'+str(a.port)+'/mella/',flush=True);s.serve_forever()
