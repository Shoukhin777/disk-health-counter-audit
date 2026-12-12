# Created and owned by Shoukhin.
import unittest
from tool import audit
def disk(i="a",**c):return dict(id=i,counters=c)
def run(a,b):return audit(dict(before=dict(at=0,disks=a),after=dict(at=10,disks=b)))
class Tests(unittest.TestCase):
    def test_delta(self):self.assertEqual(run([disk(x=1)],[disk(x=5)])["disks"][0]["counters"][0]["delta"],4)
    def test_decreased(self):
        r=run([disk(x=5)],[disk(x=1)]);self.assertEqual(r["decreased_count"],1);self.assertIsNone(r["disks"][0]["counters"][0]["delta"])
    def test_unchanged(self):self.assertEqual(run([disk(x=1)],[disk(x=1)])["increased_count"],0)
    def test_missing_new(self):self.assertEqual([x["status"] for x in run([disk(x=1)],[disk(y=2)])["disks"][0]["counters"]],["missing","new"])
    def test_inventory(self):
        r=run([disk("a")],[disk("b")]);self.assertEqual((r["added_disks"],r["removed_disks"]),(["b"],["a"]))
    def test_large(self):self.assertEqual(run([disk(x=0)],[disk(x=2**64-1)])["disks"][0]["counters"][0]["delta"],2**64-1)
    def test_empty(self):self.assertEqual(run([],[])["disks"],[])
    def test_invalid(self):
        for rows in ([disk(x=True)],[disk(x=-1)],[disk(),disk()]):
            with self.assertRaises(ValueError):run(rows,[])
