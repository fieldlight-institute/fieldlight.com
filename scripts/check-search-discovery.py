#!/usr/bin/env python3
"""Check public HTML discovery before deployment; Google indexing is separate."""
from collections import deque
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import subprocess
import sys
import xml.etree.ElementTree as ET

BASE = 'https://fieldlight.com/'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
EXCLUDED = {'scripts', 'tests', 'docs', 'templates', 'post'}

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical, self.robots, self.links = [], [], []
        self.title, self.in_title = '', False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonical.append(attrs.get('href'))
        if tag == 'meta' and attrs.get('name', '').lower() in {'robots', 'googlebot'}:
            self.robots.append(attrs.get('content', '').lower())
        if tag == 'a' and attrs.get('href'):
            self.links.append(attrs['href'])
        if tag == 'title':
            self.in_title = True

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def audit(site):
    urls = [node.text for node in ET.parse(site / 'sitemap.xml').iter(NS + 'loc')]
    problems = []
    if len(urls) != len(set(urls)):
        problems.append('Duplicate sitemap URLs')
    tracked = subprocess.check_output(['git', '-C', str(site), 'ls-files', '-z'], text=True).split('\0')
    files = {name for name in tracked if name.endswith('.html')}
    # Newly generated public pages can enter the sitemap before they are staged.
    for url in urls:
        parsed = urlsplit(url)
        if parsed.scheme != 'https' or parsed.netloc != 'fieldlight.com' or parsed.query or parsed.fragment:
            problems.append(f'Noncanonical sitemap URL: {url}')
            continue
        path = parsed.path.lstrip('/')
        files.add(path + 'index.html' if not path or path.endswith('/') else path)
    pages = {}
    for name in sorted(files):
        path = Path(name)
        if path.name.startswith('google') or any(part.startswith('.') or part in EXCLUDED for part in path.parts):
            continue
        url = BASE + (name[:-10] if name.endswith('index.html') else name)
        if not (site / name).is_file():
            problems.append(f'Missing sitemap page: {url}')
            continue
        page = Page()
        page.feed((site / name).read_text())
        if any('noindex' in value for value in page.robots):
            if url in urls:
                problems.append(f'Noindex page listed in sitemap: {url}')
            continue
        pages[url] = page
        if url not in urls:
            problems.append(f'Public page absent from sitemap: {url}')
        if page.canonical != [url]:
            problems.append(f'Incorrect or missing canonical: {url}')
        if not page.title.strip():
            problems.append(f'Missing page title: {url}')
    reached, pending = set(), deque([BASE])
    while pending:
        url = pending.popleft()
        if url in reached or url not in pages:
            continue
        reached.add(url)
        for href in pages[url].links:
            parsed = urlsplit(urljoin(url, href))
            pending.append(parsed._replace(query='', fragment='').geturl())
    for url in sorted(set(pages) - reached):
        problems.append(f'No crawlable link path from homepage: {url}')
    return len(pages), problems

if __name__ == '__main__':
    count, problems = audit(Path(__file__).resolve().parents[1])
    if problems:
        print('\n'.join(problems), file=sys.stderr)
        sys.exit(1)
    print(f'Search discovery passed: {count} public pages, sitemap, canonical URLs, titles and internal link paths.')
