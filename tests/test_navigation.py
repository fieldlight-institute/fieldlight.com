import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location('navigation', Path(__file__).resolve().parents[1] / 'scripts/check-navigation.py')
navigation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(navigation)


class NavigationTests(unittest.TestCase):
    @staticmethod
    def search(html):
        import re
        return '<link href="/assets/site-search.css?v=1"><script src="/assets/site-search.js?v=1"></script>' + re.sub(r'</(nav|header)>', '<a href="/search/">Search</a></\\1>', html, count=1)

    def test_missing_search_stops_publication(self):
        problems = navigation.check('<header><a href="/mella/">Mella</a></header>', 'index.html')
        self.assertTrue(any('missing Search' in p for p in problems))

    def test_body_and_footer_links_do_not_hide_missing_menu(self):
        html = '<header><a href="/writing/">Writing</a></header><main><a href="/mella/">Mella</a></main><nav><a href="/mella/">Mella</a></nav>'
        self.assertIn('missing Mella', navigation.check(html, 'writing/example/index.html')[0])

    def test_nested_navigation_and_relative_link(self):
        html = '<header><a href="/">Home</a><nav><a href="../../mella/">Mella</a></nav></header>'
        self.assertEqual(navigation.check(self.search(html), 'writing/example/index.html'), [])

    def test_standalone_navigation(self):
        self.assertEqual(navigation.check(self.search('<nav><a href="/mella/">Mella</a></nav><header>Title</header>'), 'index.html'), [])

    def test_old_menu_rejected_but_body_link_allowed(self):
        html = '<header><a href="/mella/">Mella</a>{}</header>{}'
        story = '<a href="/story-worlds/">Story Worlds</a>'
        self.assertTrue(navigation.check(html.format(story, ''), 'index.html'))
        self.assertEqual(navigation.check(self.search(html.format('', story)), 'index.html'), [])

    def test_external_link_does_not_count(self):
        self.assertTrue(navigation.check('<header><a href="https://example.com/mella/">Mella</a></header>', 'index.html'))

    def test_complete_site_and_templates(self):
        count, problems = navigation.audit(Path(__file__).resolve().parents[1])
        self.assertGreater(count, 80)
        self.assertEqual(problems, [])
