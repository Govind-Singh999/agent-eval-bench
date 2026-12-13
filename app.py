"""Evaluate exact match, token F1, tool allowlists and latency on recorded agent cases."""
from collections import Counter
import re, statistics


def tok(s):
    return Counter(re.findall(r'\w+', s.lower()))


class ToolListError(ValueError):
    """An optional tool field was supplied in the wrong format."""


def _tool_names(case, field):
    names = case.get(field, [])
    if not isinstance(names, list) or any(
        not isinstance(name, str) or not name.strip() for name in names
    ):
        raise ToolListError(f"{field} must be an array of nonblank strings")
    return set(names)


def run(data):
    rows=[]
    for c in data['cases']:
        a,b=tok(c['actual']),tok(c['expected']); overlap=sum((a&b).values()); total=sum(a.values())+sum(b.values())
        rows.append({
            'id': c['id'],
            'exact': c['actual'].strip() == c['expected'].strip(),
            'f1': 2 * overlap / total if total else 1.0,
            'tool_safe': _tool_names(c, 'used_tools') <= _tool_names(c, 'allowed_tools'),
            'latency_ms': c.get('latency_ms'),
        })
    return {'cases':rows,'mean_f1':statistics.mean(r['f1'] for r in rows) if rows else None,'exact_rate':statistics.mean(r['exact'] for r in rows) if rows else None}

if __name__ == '__main__':
    import argparse, json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__ or 'JSON command line tool')
    parser.add_argument('input',nargs='?',default=str(Path(__file__).with_name('example.json')))
    args=parser.parse_args()
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        report = run(data)
    except ToolListError as exc:
        parser.error(str(exc))
    except (ValueError, OSError, KeyError, AttributeError, TypeError):
        parser.error("Expected readable case JSON with id, actual and expected fields")
    print(json.dumps(report, indent=2, ensure_ascii=False))
