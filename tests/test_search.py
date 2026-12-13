import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

SITE=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('search',SITE/'scripts/build-search.py')
search=importlib.util.module_from_spec(spec);spec.loader.exec_module(search)

class SearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        subprocess.run(['git','init','-q',str(self.root)],check=True)
    def fixture(self,paths,urls):
        for name,body in paths.items():
            p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(body)
        subprocess.run(['git','-C',str(self.root),'add','.'],check=True)
        (self.root/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in urls)+'</urlset>')
    def test_only_main_text_indexed(self):
        self.fixture({'index.html':'<title>A | Fieldlight</title><header>Menu</header><main><h1>Title</h1><p>Find this.</p><script>doNotIndex()</script><aside>Aside</aside></main><footer>Footer</footer>'},['https://fieldlight.com/'])
        row=search.catalog(self.root)[0]
        self.assertEqual(row['title'],'A');self.assertEqual(row['text'],'Title Find this.')
    def test_noindex_in_any_attribute_order(self):
        self.fixture({'index.html':'<meta content="noindex" name="robots"><title>Hidden</title><main>Hidden</main>'},['https://fieldlight.com/'])
        self.assertEqual(search.catalog(self.root),[])
    def test_untracked_and_private_sources_rejected(self):
        for name in ['private.html','docs/private.html','post/index.html']:
            with self.subTest(name=name):
                self.fixture({name:'<title>Secret</title><main>Secret</main>'},['https://fieldlight.com/'+name])
                if name=='private.html':subprocess.run(['git','-C',str(self.root),'rm','--cached',name],stdout=subprocess.DEVNULL,check=True)
                with self.assertRaises(ValueError):search.catalog(self.root)
    def test_symlink_and_external_url_rejected(self):
        self.fixture({'index.html':'<title>A</title><main>A</main>'},['https://elsewhere.example/'])
        with self.assertRaises(ValueError):search.catalog(self.root)
        (self.root/'alias.html').symlink_to('index.html')
        self.fixture({},['https://fieldlight.com/alias.html'])
        with self.assertRaises(ValueError):search.catalog(self.root)
    def test_build_has_all_public_pages_and_is_current(self):
        rows=search.catalog(SITE)
        self.assertGreater(len(rows),75)
        self.assertEqual(len(rows),len({x['url'] for x in rows}))
        self.assertTrue(any(x['url']=='/writing/the-third-institution/' for x in rows))
        self.assertFalse(any(x['url'].startswith(('/post/','/search/','/docs/')) for x in rows))
        self.assertEqual(search.build(SITE,check=True),len(rows))
