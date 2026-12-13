#!/usr/bin/env python3
"""Build a deterministic index and no-JavaScript directory from public sitemap pages."""
import argparse
import html
import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET

class Text(HTMLParser):
    def __init__(self):
        super().__init__();self.title=[];self.body=[];self.headings=[];self.description='';self.noindex=False;self.in_title=False;self.main=0;self.skip=0;self.heading=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='title':self.in_title=True
        if tag=='meta' and a.get('name','').lower() in ('robots','googlebot') and 'noindex' in a.get('content','').lower():self.noindex=True
        if tag=='main':self.main+=1
        if tag in ('script','style','nav','aside','footer'):self.skip+=1
        if tag in ('h1','h2','h3'):self.heading+=1
        if tag=='meta' and a.get('name')=='description':self.description=a.get('content','')
    def handle_endtag(self,tag):
        if tag=='title':self.in_title=False
        if tag=='main':self.main=max(0,self.main-1)
        if tag in ('script','style','nav','aside','footer'):self.skip=max(0,self.skip-1)
        if tag in ('h1','h2','h3'):self.heading=max(0,self.heading-1)
    def handle_data(self,data):
        if self.in_title:self.title.append(data)
        if self.main and not self.skip:self.body.append(data)
        if self.heading and not self.skip:self.headings.append(data)

def catalog(root, generated=()):
    allowed = set(subprocess.check_output(['git', '-C', str(root), 'ls-files', '-z'], text=True).split('\0')) | set(generated)
    result=[]
    for node in ET.parse(root/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'):
        u=urlsplit(node.text)
        if u.scheme!='https' or u.netloc!='fieldlight.com' or u.query or u.fragment:
            raise ValueError('Non-public sitemap entry')
        path=unquote(u.path).lstrip('/')
        if path=='search/':continue
        relative=path+'index.html' if not path or path.endswith('/') else path
        source=root/relative
        if relative not in allowed or source.is_symlink() or not source.resolve().is_relative_to(root.resolve()) or any(x.startswith('.') or x in ('post','docs','scripts','tests','templates') for x in Path(relative).parts):
            raise ValueError('Unapproved search source: '+relative)
        raw=source.read_text()
        t=Text();t.feed(raw)
        if t.noindex:continue
        title=' '.join(' '.join(t.title).split())
        title=re.sub(r'\s*[|–—]\s*Fieldlight(?: Institute)?\s*$','',title)
        if not title or not t.body:raise ValueError('Missing searchable title or main content: '+relative)
        result.append({'url':u.path,'title':title,'description':t.description,'headings':' '.join(' '.join(t.headings).split()),'text':' '.join(' '.join(t.body).split()),'section':'Writing' if path.startswith('writing/') else 'Stream' if path.startswith('stream/') else 'Mella' if path.startswith('mella/') else 'Story Worlds' if path.startswith('story-worlds/') else 'Fieldlight'})
    return sorted(result,key=lambda row:row['url'])

def build(root, generated=(), check=False):
    rows=catalog(root,generated)
    if len({row['url'] for row in rows})!=len(rows):raise ValueError('Duplicate search URLs')
    directory='\n'.join('<li><a href="'+html.escape(row['url'],quote=True)+'">'+html.escape(row['title'])+'</a></li>' for row in sorted(rows,key=lambda row:row['title'].casefold()))
    outputs={root/'assets/search-index.json':json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n',
             root/'search/index.html':(root/'scripts/templates/search.html').read_text().replace('{{SEARCH_DIRECTORY}}',directory)}
    for path,content in outputs.items():
        if check:
            if not path.is_file() or path.read_text()!=content:raise ValueError('Outdated search asset: '+str(path.relative_to(root)))
        else:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content)
    return len(rows)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    print(f'Search index verified: {build(Path(__file__).resolve().parents[1],check=args.check)} public pages')
