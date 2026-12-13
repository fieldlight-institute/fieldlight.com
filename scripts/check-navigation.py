#!/usr/bin/env python3
"""Keep Mella reachable from every page's opening navigation surface."""
from html.parser import HTMLParser
import importlib.util
from pathlib import Path
import re
import sys
from urllib.parse import urljoin, urlsplit

SPEC = importlib.util.spec_from_file_location('pages', Path(__file__).with_name('prepare-pages.py'))
pages = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pages)


class Navigation(HTMLParser):
    """Read the first header or navigation, including a nested primary nav."""
    def __init__(self):
        super().__init__()
        self.started = False
        self.depth = 0
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag in ('header', 'nav') and (not self.started or self.depth):
            self.started = True
            self.depth += 1
        if tag == 'a' and self.depth:
            self.links.append(dict(attrs).get('href', ''))

    def handle_endtag(self, tag):
        if tag in ('header', 'nav') and self.depth:
            self.depth -= 1


def check(text, name):
    nav = Navigation()
    nav.feed(text)
    base = 'https://fieldlight.com/' + name
    paths = {urlsplit(urljoin(base, href)).path.rstrip('/')
             for href in nav.links
             if urlsplit(urljoin(base, href)).netloc == 'fieldlight.com'}
    problems = []
    if '/mella' not in paths:
        problems.append(f'{name}: opening navigation is missing Mella')
    if '/search' not in paths:
        problems.append(f'{name}: opening navigation is missing Search')
    for asset in ('/assets/site-search.css?v=1', '/assets/site-search.js?v=1'):
        if asset not in text:
            problems.append(f'{name}: missing search asset {asset}')
    if '/story-worlds' in paths:
        problems.append(f'{name}: Story Worlds belongs under Writing, not the top menu')
    return problems


def audit(site):
    names = [name for name in pages.public_files(site)
             if name.endswith('.html') and not re.fullmatch(r'google[0-9a-f]+\.html', name)]
    names += [str(path.relative_to(site)) for path in (site / 'scripts/templates').glob('*.html')]
    problems = [problem for name in names for problem in check((site / name).read_text(), name)]
    return len(names), problems


if __name__ == '__main__':
    count, problems = audit(Path(__file__).resolve().parents[1])
    if problems:
        print('\n'.join(problems), file=sys.stderr)
        sys.exit(1)
    print(f'Navigation passed: {count} pages and templates include Mella in their opening navigation.')
