# Verified JOS usage — 2 December 2026

The public npm and PyPI kernels are 2.1.1; the public npm CLI is 6.0.2.
The JOSFOX editor extension 2.1.0 is downloadable from both the Visual Studio
Marketplace and Open VSX. Open VSX publication is now verified; the November 5
observation in the earlier README is superseded.

## Reproduce the small usage demonstration

With Node.js 18 or later on a POSIX machine:

```sh
cd examples/usage
npm install --ignore-scripts
npm test
```

The dependency is pinned to the public `@josfox/jos-core` 2.1.1 release. Seven
checks demonstrate a task with evaluated success criteria, a deadline, a
prohibited command, dependency-specific failure propagation, different template
inputs, rejection of a child that widens its organization's permissions, and
tamper detection in a hash-chained execution record. All seven passed.

These are deterministic local tasks. They do not prove enforcement of arbitrary
natural-language prohibitions, live AI-provider dollar budgets, or production
hub authentication. A document requests permissions; it cannot grant itself
authority. A hash chain detects changes relative to a retained trusted head; it
is not an independently signed attestation and can be recomputed by its owner.

## Additional observed checks

| Check | Result | Scope |
| --- | --- | --- |
| Source conformance suite | 7,456 pass, 0 fail; 4 explicitly skipped | Development source, not a certification of every public artifact |
| Public npm/PyPI kernels | 22 focused checks pass | Tasks, criteria, deadlines, budgets, templates, dependency failure, inherited rules |
| Public CLI and kernel | MCP task handoff succeeds; output and ledger verified; edited ledger rejected | CLI 6.0.2 and kernel 2.1.1; local program-to-program invocation |
| Source MCP tests | 44 pass, 0 fail | Isolated test environment, no live hub |
| Antigravity IDE | `.jos` recognized as JSON; invalid `meta.name` produces a schema diagnostic | Editor 1.107.0, published extension 2.1.0 |
| Go interoperability repair | Five documents match JS/Python IDs before and after sealing; five tampered documents rejected | Unreleased fix in [jos-go PR 1](https://github.com/josfox-jos/jos-go/pull/1), not the existing tagged release |

The installed Antigravity IDE's product configuration uses
`https://open-vsx.org/vscode/gallery`. A VS Code test launch did not produce a
test receipt; no VS Code host-session pass is claimed here.

## Publication references

- [npm kernel](https://www.npmjs.com/package/@josfox/jos-core)
- [PyPI kernel](https://pypi.org/project/jos-core/2.1.1/)
- [npm CLI](https://www.npmjs.com/package/@josfox/jos)
- [Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=JOSFOX.josfox-jos)
- [Open VSX metadata](https://open-vsx.org/api/JOSFOX/josfox-jos/2.1.0)
- [Go source](https://github.com/josfox-jos/jos-go)

The distribution names differ: npm is `@josfox/jos-core`; PyPI is `jos-core`.
Registry publication alone does not establish compatibility with every editor.

## Python choice for the hub

Import `jos_core` into a persistent Python process. On a 193-byte task document,
Python 3.12.7 on macOS arm64, seven repeats of 1,000 warm calls gave median times:
parse 6.09 microseconds, normalize 5.18 microseconds, artifact ID 30.85 microseconds,
validate 268.26 microseconds. Imports, process startup, execution, network calls
and model calls are excluded. These are observations on one machine, not SLAs.

All four additional PyPI packages exist at 0.1.0, but their downloaded wheels
do not establish the larger capabilities sometimes attributed to them:

- `dotjos`: CLI forwarding and a small stdio MCP wrapper. No native ctypes FFI
  was found. Its MCP validator calls `validate` on a function imported as
  `normalize`; the published wrapper needs correction. Its claimed JCS sealing
  uses `json.dumps(sort_keys=True)`, which is not RFC 8785 canonicalization.
- `josctl`: substantially the same wrapper under another name. The wheel does
  not implement a desired-state controller, vault-reference resolver or quorum gate.
- `foxtana`: HTTP/MCP forwarding to cloud context and run endpoints. The wheel
  does not implement local context crystals, SmartOptimizer or AthenaGate.
- `josfox`: version/help entry point that directs users to Foxtana. The wheel
  does not implement a zero-knowledge vault or crystal-cache client.

Use the proven core directly first; qualify and repair adapters before making
them part of a production hub's trust boundary.
