import unittest
from page_refs import canonical_page_ref,page_filename,page_from_filename,page_sort_key

class PageReferenceTests(unittest.TestCase):
 def test_integer_and_decimal_reader_filenames(self):
  self.assertEqual(page_filename("4"),"004")
  self.assertEqual(page_filename("17.1"),"17.1")
  self.assertEqual(page_from_filename("004"),"4")
  self.assertEqual(page_from_filename("17.1"),"17.1")
 def test_natural_page_order(self):
  values=["17.10","17.2","17","17.1","18"]
  self.assertEqual(sorted(values,key=page_sort_key),["17","17.1","17.2","17.10","18"])
 def test_rejects_noncanonical_page_refs(self):
  for value in ("017","17.01","0","17/1",""):
   with self.assertRaises(ValueError): canonical_page_ref(value)
  with self.assertRaises(ValueError): page_from_filename("17")
if __name__=="__main__": unittest.main()
