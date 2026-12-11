# Paired recorded-run evaluation

Run from the repository root with Python 3.10+:

```sh
python -m unittest discover -v
python paired_eval.py baseline.json candidate.json
```

Both JSON files must contain a nonempty `cases` list with identical unique case IDs, reference answers and allowed-tool sets. Each case records actual answer, used tools and optional latency_ms. These are recorded inputs, not authenticated execution traces.

For a synthetic demonstration, create inputs using the included test fixture:

```sh
python -c "import json; from pathlib import Path; from test_paired_eval import fixture; a=fixture(); b=fixture(); b['cases'][0].update(actual='red blue',latency_ms=80); Path('baseline.json').write_text(json.dumps(a)); Path('candidate.json').write_text(json.dumps(b))"
python paired_eval.py baseline.json candidate.json
```

## Verification

Linux, Python 3.13.5: 15 unit tests passed (2 unchanged baseline tests, 13 new tests), no failures. Synthetic CLI demonstration: 1 case, mean token F1 delta +0.33333333333333337, 1 win, 0 losses, 0 new tool-policy violations, median recorded latency delta -20 ms. These fictional latency inputs are not measured model performance.

Tested Git blob hashes:
- app.py: c5cc0dc581dc93f83edc21b14a0137be635861f8
- test_app.py: 251be7aa593f77792375735ad72fdbf8d5377680
- paired_eval.py: 5617959fe0fbc0f2789be3bd7486e0f7898b1917
- test_paired_eval.py: 45d87d1b34ab88603af53735e2e916dd05029f33

All four were retrieved from this branch and matched to the local tested blobs. The original MIT license is unchanged. New module is independently authored with AI assistance, with no external code or model dependency.

## Boundaries

Token overlap is not semantic correctness. Tool names are reported observations, not verified policies or enforcement. No model inference, live tool execution, statistical significance, enterprise performance, privacy certification or security guarantee is established. Use synthetic fixtures; do not publish private traces, prompts, or business data. No proprietary software is included.
