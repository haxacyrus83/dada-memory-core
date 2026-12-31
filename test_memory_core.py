import unittest,sqlite3
from memory_core import Memory
A="2020-01-01T00:00:00Z";B="2020-01-02T00:00:00Z"
class TestMemory(unittest.TestCase):
 def setUp(self):self.m=Memory(":memory:")
 def tearDown(self):self.m.close()
 def test_empty(self):self.assertEqual(self.m.verify()["records"],0)
 def test_isolation(self):
  self.m.append("a","1","DECISION",A,{"label":"WAIT"});self.m.append("b","1","DECISION",A,{"label":"UP"});self.assertEqual(len(self.m.recall("a",B)),1);self.assertEqual(self.m.recall("a",B)[0]["evidence"]["label"],"WAIT")
 def test_asof(self):
  self.m.append("a","1","DECISION",A,{});self.m.append("a","2","OUTCOME",B,{});self.assertEqual(len(self.m.recall("a",A)),1)
 def test_duplicate(self):
  h=self.m.append("a","1","DECISION",A,{});self.assertEqual(h,self.m.append("a","1","DECISION",A,{}));self.assertEqual(self.m.verify()["records"],1)
 def test_conflict(self):
  self.m.append("a","1","DECISION",A,{})
  with self.assertRaises(ValueError):self.m.append("a","1","DECISION",A,{"different":True})
 def test_append_only(self):
  self.m.append("a","1","DECISION",A,{})
  with self.assertRaises(sqlite3.IntegrityError):self.m.db.execute("DELETE FROM events")
  with self.assertRaises(sqlite3.IntegrityError):self.m.db.execute("UPDATE events SET role='b'")
 def test_future(self):
  with self.assertRaises(ValueError):self.m.append("a","1","OUTCOME","2999-01-01T00:00:00Z",{})
 def test_timezone(self):
  with self.assertRaises(ValueError):self.m.append("a","1","OUTCOME","2020-01-01T00:00:00",{})
 def test_tampering(self):
  self.m.append("a","1","DECISION",A,{})
  self.m.db.execute("DROP TRIGGER events_no_update");self.m.db.execute("UPDATE events SET evidence='false'")
  with self.assertRaises(ValueError):self.m.verify()
 def test_abstention(self):
  self.m.append("a","1","ABSTENTION",A,{"reason":"insufficient evidence"});self.assertEqual(self.m.recall("a",B)[0]["kind"],"ABSTENTION")
if __name__=="__main__":unittest.main(verbosity=2)
