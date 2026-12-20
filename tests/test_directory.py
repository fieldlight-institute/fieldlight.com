import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest

SITE=Path(__file__).resolve().parents[1]
render=runpy.run_path(str(SITE/'scripts/build-directory.py'))

class DirectoryTests(unittest.TestCase):
    def test_withdraw_and_restore(self):
        with TemporaryDirectory() as tmp:
            site=Path(tmp)
            folder=site/'directory'
            folder.mkdir()
            (site/'mella').mkdir()
            (site/'mella/index.html').write_text((SITE/'mella/index.html').read_text())
            source=folder/'people.json'
            person=dict(id='mella',name='Mella',kind='Intelligence',about='<script>bad()</script>',work=['/mella/#pocket'],contact='/mella/')
            for entries in ([person],[],[person]):
                source.write_text(json.dumps(dict(version=1,entries=entries)))
                render['build'](site)
                self.assertEqual((folder/'mella/index.html').exists(),bool(entries))
                html=(folder/'index.html').read_text()
                self.assertNotIn('<script>bad()',html)
                self.assertEqual('data-profile=' in html,bool(entries))
            for extra in [dict(contact='https://example.org'),dict(work=['file:///x']),dict(secret='x')]:
                with self.assertRaises(ValueError):
                    render['validate'](dict(version=1,entries=[dict(person,**extra)]))

    def test_work_links(self):
        for work in render['READINGS']:
            path,_,anchor=work.partition('#')
            page=(SITE/path.lstrip('/')/'index.html').read_text()
            if anchor:self.assertIn('id="'+anchor+'"',page)
