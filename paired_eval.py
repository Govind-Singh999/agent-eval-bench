"""Compare recorded agent runs on identical cases; no model calls."""
import argparse
import json
import math
import statistics
from pathlib import Path
from app import run


def validate(data):
    if not isinstance(data, dict) or not isinstance(data.get('cases'), list) or not data['cases']:
        raise ValueError('nonempty cases list required')
    rows = {}
    for c in data['cases']:
        if not isinstance(c, dict):
            raise ValueError('case must be an object')
        for key in ('id', 'actual', 'expected'):
            if not isinstance(c.get(key), str):
                raise ValueError('id, actual and expected must be strings')
        if not c['id'].strip() or c['id'] in rows:
            raise ValueError('unique nonempty case IDs required')
        for key in ('allowed_tools', 'used_tools'):
            if not isinstance(c.get(key), list) or any(not isinstance(t, str) or not t.strip() for t in c[key]):
                raise ValueError('explicit tool lists required')
        latency = c.get('latency_ms')
        if latency is not None and (type(latency) not in (int, float) or not math.isfinite(latency) or latency < 0):
            raise ValueError('latency must be finite and nonnegative')
        rows[c['id']] = c
    return rows


def compare(baseline, candidate):
    a, b = validate(baseline), validate(candidate)
    if a.keys() != b.keys():
        raise ValueError('case IDs differ')
    for key in a:
        if a[key]['expected'] != b[key]['expected'] or set(a[key]['allowed_tools']) != set(b[key]['allowed_tools']):
            raise ValueError('reference or tool policy differs')
    left = {r['id']: r for r in run(baseline)['cases']}
    right = {r['id']: r for r in run(candidate)['cases']}
    deltas = [right[k]['f1'] - left[k]['f1'] for k in a]
    paired_latency = [right[k]['latency_ms'] - left[k]['latency_ms'] for k in a if left[k]['latency_ms'] is not None and right[k]['latency_ms'] is not None]
    return {
        'case_count': len(a),
        'mean_f1_delta': statistics.mean(deltas),
        'wins': sum(d > 0 for d in deltas),
        'ties': sum(d == 0 for d in deltas),
        'losses': sum(d < 0 for d in deltas),
        'new_tool_policy_violations': sum(left[k]['tool_safe'] and not right[k]['tool_safe'] for k in a),
        'candidate_tool_policy_violations': sum(not right[k]['tool_safe'] for k in a),
        'paired_latency_count': len(paired_latency),
        'median_latency_delta_ms': statistics.median(paired_latency) if paired_latency else None,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    try:
        result = compare(json.loads(args.baseline.read_text(encoding='utf-8')), json.loads(args.candidate.read_text(encoding='utf-8')))
    except (ValueError, OSError) as exc:
        parser.exit(2, f'Invalid input: {exc}\n')
    print(json.dumps(result, indent=2, allow_nan=False))
