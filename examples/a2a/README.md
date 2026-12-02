# A .jos task carried over A2A

This runnable reference demonstrates a program sending a `.jos` task to another
program and retrieving its result. It uses the official Python A2A SDK 0.3.26,
the A2A **0.3.0 JSON-RPC binding**, and the published Python `jos-core` 2.1.1.
The version is deliberately pinned; this is not a claim of A2A 1.x conformance.

## Reproduce

Use Python 3.10+ on a POSIX machine with `echo` available:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python verify.py --out ./evidence
```

The verifier starts a separate receiver process on an ephemeral loopback port,
creates a random bearer token, uses the official SDK client to discover the agent
card, sends a message, retrieves the task, validates its ledger, and shuts down
the receiver. Credentials are not included in the saved evidence.

## Wire representation

The outer request is standard A2A JSON-RPC `message/send` over HTTP. Its message
contains a standard A2A `FilePart`, with `file.mimeType` set to
`application/vnd.jos+json` and `file.bytes` holding the base64-encoded UTF-8
contents of [hello.jos](hello.jos). The payload is a JOS document, not prose asking
an LLM to imitate one. No custom `/a2a/tasks/send` envelope is required.

The receiver decodes and strictly parses the document, validates it, compares
its artifact identifier to a server-side allowlist, and executes it through the
in-process JOS kernel. It returns a completed A2A Task with an artifact containing
the result, JOS run identifier, receipts and hash-chained ledger. `tasks/get`
retrieves that same task. HTTP authentication and permission to execute are
separate from the declaration inside the uploaded document.

## Observed result — 2 December 2026

- Agent discovery succeeded at `/.well-known/agent-card.json`.
- `message/send` returned task `4327df3a-8feb-4e55-a03b-c62c45566d0d`, state `completed`.
- The JOS run was `run_01M8WA6ZPN1VW0ER1ZKNVMYG6A`, exit code 0, output `JOS_A2A_OK`.
- `tasks/get` returned the same task and its result artifact.
- The client independently verified the returned ledger.
- Unauthenticated request: HTTP 401. Wrong MIME type, invalid JOS, and an
  unapproved document: JSON-RPC errors. No arbitrary submitted command was run.

The captured [protocol transcript](observed.json) includes the card, request,
result, retrieval and negative cases. The kernel duration of this single task
was 7 ms; that is not a latency guarantee or an AI benchmark.

## Scope

This is a loopback reference receiver, not a production ALAIA or JOSFOX deployment.
It accepts only the shipped task, uses a single ephemeral credential, and stores
A2A tasks in memory. It does not call an AI model, provide tenant isolation,
implement Google sign-in, or establish hub billing. The test is scoped
interoperability evidence, not a full A2A conformance certification. Deploying
it publicly requires a production authentication, authorization, TLS and storage
design rather than exposing this loopback runner.

## References

- [A2A 0.3.0 specification](https://a2a-protocol.org/v0.3.0/specification/):
  FilePart, FileWithBytes, `message/send`, and `tasks/get`.
- [Official Python A2A SDK](https://github.com/a2aproject/a2a-python).
- [JOS specification](https://github.com/josfox-jos/jos-spec/tree/v2.0.0).

Suggested usage statement: “A reference A2A receiver accepts task descriptions
as `application/vnd.jos+json` file parts, runs an authorized task through the JOS
kernel, and returns its result and execution record as an A2A task artifact.”
