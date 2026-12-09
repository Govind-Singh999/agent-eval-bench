import unittest
from app import *

class ProjectTests(unittest.TestCase):
    def test_case_1(self):
        self.assertAlmostEqual(run({'cases':[{'id':'x','actual':'a b','expected':'a'}]})['mean_f1'],2/3)
    def test_case_2(self):
        self.assertIsNone(run({'cases':[]})['mean_f1'])
