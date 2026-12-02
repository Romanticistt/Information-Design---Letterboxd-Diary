"""The data the page ships: complete, anonymous, and the public copy really has no reviews.

    python3 -m unittest discover -s scripts/tests -v
"""
import json, os, re, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, 'src', 'data.json')
ROOMS = {'living', 'kitchen', 'basement', 'garage', 'bedroom', 'study', 'nursery', 'attic'}


class DataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.load(open(DATA, encoding='utf-8'))

    def test_every_entry_is_complete(self):
        for f in self.data['films']:
            self.assertIn(f['g'], ROOMS, f['t'])
            self.assertRegex(f['d'], r'^\d{4}-\d{2}-\d{2}$')
            self.assertTrue(f['r'] is None or 0.5 <= f['r'] <= 5, f['t'])
            self.assertTrue(f['avg'] is None or 0 < f['avg'] <= 5, f['t'])

    def test_people_are_anonymous(self):
        for f in self.data['films']:
            for t in f['tags']:
                self.assertRegex(t, r'^(cinema|p\d+)$')

    def test_public_copy_has_no_reviews_and_nothing_else_changes(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'data.json')
            subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts', 'public_data.py'), DATA, out], check=True, capture_output=True)
            pub = json.load(open(out, encoding='utf-8'))
        self.assertEqual(len(pub['films']), len(self.data['films']))
        self.assertTrue(all(f['rev'] == '' for f in pub['films']))
        strip = lambda fs: [{k: v for k, v in f.items() if k != 'rev'} for f in fs]
        self.assertEqual(strip(pub['films']), strip(self.data['films']))
        self.assertEqual(pub['watchlist'], self.data['watchlist'])


if __name__ == '__main__':
    unittest.main()
