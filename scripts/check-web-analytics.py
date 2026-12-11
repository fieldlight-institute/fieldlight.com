#!/usr/bin/env python3
"""Require the existing aggregate beacon on public reading pages only."""
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import sys

SPEC = importlib.util.spec_from_file_location('pages', Path(__file__).with_name('prepare-pages.py'))
pages = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pages)
BEACON = 'https://static.cloudflareinsights.com/beacon.min.js'
TOKEN = 'a8ece4976a604339bac4dbb72a6c5856'  # Public site identifier, not a credential.


class BeaconPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.beacons = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'script' and attrs.get('src') == BEACON:
            self.beacons.append(attrs)


def audit(site):
    count, problems = 0, []
    for name in pages.public_files(site):
        path = Path(name)
        # Author tools and exact ownership proofs are not public reading pages.
        if path.suffix != '.html' or path.parts[0] == 'post' or path.name.startswith('google'):
            continue
        count += 1
        page = BeaconPage()
        page.feed((site / name).read_text())
        if len(page.beacons) != 1:
            problems.append(f'{name}: expected one analytics beacon, found {len(page.beacons)}')
            continue
        try:
            config = json.loads(page.beacons[0].get('data-cf-beacon', ''))
        except (ValueError, TypeError):
            config = None
        if not isinstance(config, dict) or config.get('token') != TOKEN:
            problems.append(f'{name}: missing or incorrect public analytics site identifier')
    return count, problems


if __name__ == '__main__':
    count, problems = audit(Path(__file__).resolve().parents[1])
    if problems:
        print('\n'.join(problems), file=sys.stderr)
        sys.exit(1)
    print(f'Web Analytics coverage passed: {count} public reading pages, one correct beacon each.')
