# Agent Evaluation Bench

Evaluate exact match, token F1, tool allowlists and latency on recorded agent cases.

## Quick start

Python 3.10+; no third-party runtime dependencies. From this directory:

```sh
python app.py
python -m unittest discover -v
```

The optional positional argument is a JSON file matching `example.json`. Output is JSON on stdout.

## Scope & limitations

Offline deterministic reference implementation. No hosted model, external tool execution or production readiness claim.

## Sample input

```json
{
  "cases": [
    {
      "id": "a",
      "actual": "hello world",
      "expected": "hello",
      "allowed_tools": [
        "read"
      ],
      "used_tools": [
        "read"
      ]
    }
  ]
}
```

## License

MIT. See LICENSE.


## Project ownership

Govind Singh Kushwah — GOVIND AI LABS. Early-stage independent reference implementation; AI-assisted development.
