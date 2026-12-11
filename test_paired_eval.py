import copy
import unittest
from paired_eval import compare


def fixture():
    return {'cases': [{'id': 'a', 'actual': 'red', 'expected': 'red blue', 'allowed_tools': ['read'], 'used_tools': ['read'], 'latency_ms': 100}]}


class PairedTests(unittest.TestCase):
    def test_improvement(self):
        a = fixture(); b = fixture(); b['cases'][0]['actual'] = 'red blue'
        self.assertAlmostEqual(compare(a, b)['mean_f1_delta'], 1/3)
        self.assertEqual(compare(a, b)['wins'], 1)
    def test_tie(self):
        self.assertEqual(compare(fixture(), fixture())['ties'], 1)
    def test_loss(self):
        a = fixture(); b = fixture(); b['cases'][0]['actual'] = 'green'
        self.assertEqual(compare(a, b)['losses'], 1)
    def test_policy_violation(self):
        a = fixture(); b = fixture(); b['cases'][0]['used_tools'] = ['write']
        self.assertEqual(compare(a, b)['new_tool_policy_violations'], 1)
    def test_latency(self):
        a = fixture(); b = fixture(); b['cases'][0]['latency_ms'] = 80
        self.assertEqual(compare(a, b)['median_latency_delta_ms'], -20)
    def test_missing_latency(self):
        a = fixture(); b = fixture(); del b['cases'][0]['latency_ms']
        self.assertIsNone(compare(a, b)['median_latency_delta_ms'])
    def test_duplicate(self):
        a = fixture(); a['cases'].append(copy.deepcopy(a['cases'][0]))
        with self.assertRaises(ValueError): compare(a, fixture())
    def test_reference_mismatch(self):
        a = fixture(); b = fixture(); b['cases'][0]['expected'] = 'other'
        with self.assertRaises(ValueError): compare(a, b)
    def test_case_mismatch(self):
        a = fixture(); b = fixture(); b['cases'][0]['id'] = 'b'
        with self.assertRaises(ValueError): compare(a, b)
    def test_policy_mismatch(self):
        a = fixture(); b = fixture(); b['cases'][0]['allowed_tools'] = ['write']
        with self.assertRaises(ValueError): compare(a, b)
    def test_invalid_latency(self):
        for v in (True, -1, float('nan'), float('inf'), '100'):
            a = fixture(); a['cases'][0]['latency_ms'] = v
            with self.assertRaises(ValueError): compare(a, fixture())
    def test_explicit_policy(self):
        a = fixture(); del a['cases'][0]['used_tools']
        with self.assertRaises(ValueError): compare(a, fixture())
    def test_empty(self):
        with self.assertRaises(ValueError): compare({'cases': []}, fixture())
