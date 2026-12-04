# JOS Omni — public distribution documentation

JOS Omni documents platform-specific JOSFOX distributions and their availability. This repository is a public documentation hub; it does not contain the complete implementation monorepo.

## Start here

1. Read the [.jos specification](https://github.com/josfox-jos/jos-spec).
2. Select a target below and check its state and available download.
3. Follow only installation steps for published artifacts. Development targets without downloads are explicitly marked unavailable.

## Current verified distributions

- **Editor extensions (`2.1.0`):** [JOSFOX – JOS Open Standard 2.1.0 on VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=JOSFOX.josfox-jos) and [Open VSX](https://open-vsx.org/api/JOSFOX/josfox-jos/2.1.0) both served downloadable VSIX artifacts on 2026-12-02. The published Open VSX extension recognized `.jos` files and reported a schema type error in an isolated Antigravity IDE 1.107.0 test. This supersedes the November 5 Open VSX observation; it does not certify every editor host.
- **Browser extensions (`2.1.0`):** [JOSFOX - JOS Open Standard on Chrome Web Store](https://chromewebstore.google.com/detail/josfox-jos-open-standard/ioolbcjbbjgcbpknppikkoilaacdmmaf) and [JOSFOX - JOS Open Standard on Microsoft Edge Add-ons](https://microsoftedge.microsoft.com/addons/detail/josfox-jos-open-standar/heolgikognnajkjbdjpmdgphhjgceddi) returned HTTP 200 public store listings on 2026-12-03. Both ship the offline `.jos` validator in the toolbar popup plus `Open Hub` / `Settings` (accepting `https://` hubs and loopback `http://127.0.0.1` / `http://localhost` hubs).
- **Package registries (`2.1.1` / `6.0.2`):** [@josfox/jos-core on npm](https://www.npmjs.com/package/@josfox/jos-core), [jos-core on PyPI](https://pypi.org/project/jos-core/2.1.1/), and [@josfox/jos CLI on npm](https://www.npmjs.com/package/@josfox/jos).

See [verified usage and limitations](docs/usage-evidence-2026-12-02.md), [A2A native JOS exchange](examples/a2a/README.md), and the [reproducible usage checks](examples/usage/check.cjs).

## Development coverage

31 Omni platforms are reported by the product catalog. A build and hello test were reported for the other 30; original receipts and real-host sessions have not been independently verified in this documentation revision. JosHubMac is an additional alpha-development application, outside that count. A documentation channel such as Stack Overflow is not a binary plugin.

Shared plugin definitions do not prove identical policy enforcement on every host. Every target must document actual capabilities, limitations, source/artifact version, test evidence and distribution links before claiming availability.

## Support and contribution

Use this repository's issues to report documentation or distribution-link problems. Never attach credentials. Implementation source, licensing and security reporting information will be added when bound to a release; no source license or store approval is implied by this documentation.

## Ecosystem navigation

The links below describe the role of each public repository. Development documentation is not a claim that an artifact or host integration has shipped.

- [josfox-ai/jos-format-spec](https://github.com/josfox-ai/jos-format-spec) — historical draft.
- [josfox-ai/josfoxai-deep-link](https://github.com/josfox-ai/josfoxai-deep-link) — deep-link helper, distribution under development.
- [josfox-ai/A2A.jos](https://github.com/josfox-ai/A2A.jos) — A2A protocol interoperability fork.
- [josfox-ai/.jos-a2a-js](https://github.com/josfox-ai/.jos-a2a-js) — A2A JavaScript interoperability fork.
- [josfox-jos/jos](https://github.com/josfox-jos/jos) — community entry point; onboarding under development.
- [josfox-jos/jos-spec](https://github.com/josfox-jos/jos-spec) — normative specification and conformance material.
- [josfox-jos/jos.mx](https://github.com/josfox-jos/jos.mx) — landing source; deployed domain may differ.
- [josfox-jos/josfoxai-deep-link](https://github.com/josfox-jos/josfoxai-deep-link) — reserved helper identity.
