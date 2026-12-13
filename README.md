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

## Read the result

The sample compares `hello world` with `hello`. The strings differ, but they share one
token. Token F1 is twice the overlap divided by the total number of tokens,
so the score is 2/3. The recorded tool `read` appears in the allowed list.

To try a different outcome, copy `example.json` and change `used_tools` to
`["write"]`. Run `python app.py your-copy.json`. The text score stays the same
and `tool_safe` becomes false. This field only compares recorded names.
The evaluator never runs a tool.

Both `allowed_tools` and `used_tools` accept JSON arrays of nonblank strings.
An omitted list counts as empty. Names are case-sensitive and repetitions
do not affect the subset check. A malformed list stops the command with exit
code 2 before it prints any scores.

## License

MIT. See LICENSE.


## Project ownership

Govind Singh Kushwah — GOVIND AI LABS. Early-stage independent reference implementation; AI-assisted development.
