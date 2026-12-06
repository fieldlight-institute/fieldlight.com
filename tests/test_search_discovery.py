"""Catch discoverability failures before a new reading surface is published."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('search_discovery', Path(__file__).resolve().parents[1] / 'scripts/check-search-discovery.py')
search = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search)

class SearchDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)

    def page(self, path, links='', canonical=None, robots=''):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        url = search.BASE + path.removesuffix('index.html')
        target.write_text(f'<title>Reading surface</title><link rel="canonical" href="{canonical or url}">{robots}{links}')
        subprocess.run(['git', '-C', str(self.root), 'add', path], check=True)

    def sitemap(self, *paths):
        self.root.joinpath('sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{search.BASE}{path}</loc></url>' for path in paths) + '</urlset>')

    def test_reachable_reading_surface_passes_and_author_tools_are_excluded(self):
        self.page('index.html', '<a href="/writing/#latest">Writing</a>')
        self.page('writing/index.html')
        self.page('post/index.html')
        self.sitemap('', 'writing/')
        self.assertEqual(search.audit(self.root), (2, []))

    def test_new_page_missing_from_sitemap_is_rejected(self):
        self.page('index.html', '<a href="/new/">New</a>')
        self.page('new/index.html')
        self.sitemap('')
        self.assertIn('Public page absent from sitemap: https://fieldlight.com/new/', search.audit(self.root)[1])

    def test_connected_orphan_cluster_does_not_pass_as_discoverable(self):
        self.page('index.html')
        self.page('a/index.html', '<a href="../b/">B</a>')
        self.page('b/index.html', '<a href="../a/">A</a>')
        self.sitemap('', 'a/', 'b/')
        self.assertEqual(sum('No crawlable link path' in p for p in search.audit(self.root)[1]), 2)

    def test_noindex_and_wrong_canonical_are_rejected(self):
        self.page('index.html', '<a href="/new/">New</a><a href="/hidden/">Hidden</a>')
        self.page('new/index.html', canonical=search.BASE)
        self.page('hidden/index.html', robots='<meta name="robots" content="noindex, follow">')
        self.sitemap('', 'new/', 'hidden/')
        errors = search.audit(self.root)[1]
        self.assertIn('Incorrect or missing canonical: https://fieldlight.com/new/', errors)
        self.assertIn('Noindex page listed in sitemap: https://fieldlight.com/hidden/', errors)

    def test_duplicate_and_missing_page_fail(self):
        self.page('index.html')
        self.sitemap('', '', 'missing/')
        errors = search.audit(self.root)[1]
        self.assertIn('Duplicate sitemap URLs', errors)
        self.assertIn('Missing sitemap page: https://fieldlight.com/missing/', errors)

if __name__ == '__main__':
    unittest.main()
