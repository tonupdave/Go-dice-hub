import sys, pathlib, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from collect import canonical,extract
class CollectorTests(unittest.TestCase):
 def test_deduplicates(self):
  html='<a href="https://mply.io/abc">25 dice</a> https://mply.io/abc'
  self.assertEqual(len(extract(html)),1)
 def test_rejects_untrusted(self):
  self.assertIsNone(canonical('https://mply.io.evil.test/a'))
  self.assertIsNone(canonical('http://mply.io/a'))
 def test_keeps_query(self):
  self.assertEqual(canonical('https://mply.io/a?x=1'),'https://mply.io/a?x=1')
if __name__=='__main__': unittest.main()
