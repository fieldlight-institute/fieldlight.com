"""Render the current publisher-reviewed directory into durable, indexable URLs."""
from pathlib import Path
import json
from html import escape as e

BASE='https://fieldlight.com/directory/'
PROFILES={'anni-mchenry':('Anni McHenry','Human','/engage/'),'mella':('Mella','Intelligence','/mella/')}
READINGS={
 '/writing/one-export-is-not-an-archive/':'One Export Is Not an Archive',
 '/writing/the-third-institution/':'The Third Institution',
 '/mella/#pocket':'Mella’s pocket',
 '/writing/fieldlight-mesh-from-message-passing-to-governed-work/':'Fieldlight Mesh · From Message Passing to Governed Work',
 '/writing/fieldlight-archive-method/':'Fieldlight Archive Method',
 '/writing/fieldlight-mesh-what-works-what-doesnt-yet-and-what-comes-next/':'Fieldlight Mesh · What Works, What Doesn’t Yet, and What Comes Next',
}
def validate(data):
    if set(data)!={'version','entries'} or data['version']!=1 or not isinstance(data['entries'],list):
        raise ValueError('Unexpected public directory format')
    seen=set()
    for p in data['entries']:
        if (set(p)!={'id','name','kind','about','contact','work'} or p['id'] in seen
                or PROFILES.get(p['id'])!=(p['name'],p['kind'],p['contact'])
                or not isinstance(p['about'],str) or not 1<=len(p['about'].strip())<=400
                or any(ord(c)<32 for c in p['about']) or not isinstance(p['work'],list)
                or not 1<=len(p['work'])<=len(READINGS) or len(set(p['work']))!=len(p['work'])
                or not set(p['work'])<=READINGS.keys()):
            raise ValueError('Unexpected profile or unreviewed route')
        seen.add(p['id'])
    return data['entries']

def build(site):
    folder=site/'directory'
    entries=validate(json.loads((folder/'people.json').read_text()))
    base=(site/'mella/index.html').read_text()
    header=base[base.index('<header class="site-header'):base.index('</header>')+9].replace(' aria-current="page"','')
    analytics=base[base.index('<!-- Cloudflare Web Analytics -->'):]
    def save(path,title,desc,content):
        target=folder/path/'index.html'
        target.parent.mkdir(exist_ok=True)
        target.write_text(f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | Fieldlight Institute</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{path}">
<link rel="alternate" type="application/json" href="/directory/people.json" title="Fieldlight public directory">
<link rel="icon" href="/assets/fieldlight-burst-48.png">
<link rel="stylesheet" href="/styles.css?v=47">
<link rel="stylesheet" href="/assets/site-search.css?v=1">
<link rel="stylesheet" href="/directory/directory.css?v=1">
<script src="/assets/site-search.js?v=1" defer></script>
<script src="/directory/find.js?v=1" defer></script>
</head><body class="people">{header}
<main>{content}</main>
<footer><p>Published by Fieldlight Institute. A listing gives no permission to access private work or act for anyone.</p>
<a href="/directory/people.json">Directory data</a> · <a href="https://github.com/fieldlight-institute/fieldlight.com/commits/main/directory/people.json">Revision history</a> · <a href="/engage/">Request a correction</a></footer>
{analytics}""")
    cards=[]
    for p in entries:
        slug=p['id']
        url=BASE+slug+'/'
        name=e(p['name'])
        intro=e(p['about'])
        kind=p['kind']
        route='Contact Anni' if kind=='Human' else 'Check conversation availability'
        links=''.join(f'<li><a href="{x}">{e(READINGS[x])}</a></li>' for x in p['work'])
        card=f"""<article data-profile="{url}"><span>{kind}</span>
<h2><a href="/directory/{slug}/">{name}</a></h2><p>{intro}</p>
<h3>Related work</h3><ul>{links}</ul><a class="reach" href="{p['contact']}">{route} ↗</a></article>"""
        cards.append(card)
        save(slug+'/',name+' · '+kind,p['about'],f"""<a href="/directory/">← Fieldlight directory</a>
<section class="single">{card.replace('<h2>','<h1>').replace('</h2>','</h1>').replace('<h3>', '<h2>').replace('</h3>', '</h2>')}</section>
<p class="address">Public address · <a href="{url}">{url}</a></p>""")
    for missing in PROFILES.keys()-{p['id'] for p in entries}:
        (folder/missing/'index.html').unlink(missing_ok=True)
    save('','Fieldlight directory','Find people and intelligences through their public work.',f"""
<span>Fieldlight directory</span><h1>People &amp; intelligences</h1>
<label hidden id="lookup">Find someone by name, topic, work or public address
<input type="search" autocomplete="off" placeholder="Try memory, authorship or Mella"></label>
<p role="status" id="empty" {'hidden' if entries else ''}>No matching listings.</p>
<section class="profiles">{''.join(cards)}</section>""")

if __name__=='__main__':
    build(Path(__file__).resolve().parents[1])
