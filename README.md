# Hermes Just Bash

An experimental terminal-environment plugin for [Hermes Agent](https://github.com/NousResearch/hermes-agent) powered by [just-bash](https://github.com/vercel-labs/just-bash), a TypeScript Bash interpreter with a virtual filesystem.

**Status: feasibility prototype (0.1.0, unreleased). Trusted inputs only.** A passing unit test is not a security certification. The Hermes integration and rootless Podman deployment have not yet been exercised end to end.

## Why

Give research, personal-assistant, supervisory and data-processing agents a useful computing environment without automatically giving them a Linux machine. A virtual shell can manipulate documents, structured data and task state; native development workloads should remain in a separate native sandbox.

## What exists

- A Hermes terminal environment provider named `just_bash`.
- One isolated service process/container and one in-memory filesystem per environment.
- Private length-prefixed RPC over stdin/stdout, a restricted command set, bounded requests and a deadline.
- A rootless Podman launcher with no explicit host mounts, no network, read-only root and resource caps.
- Local service and adapter tests and a CI workflow. See [CHANGELOG](CHANGELOG.md) for actual validation evidence.

Not yet supported: persistent shell cwd/variables/functions, background jobs, real PTYs, native programs, package managers, Hermes `execute_code`, WASM Python/JS/SQLite, shared or durable workspaces, hosted scopes, MCP bridges. Some Hermes file-tool operations require Python or GNU-specific semantics and are not yet proven compatible.

## Architecture

```mermaid
flowchart TD
    A[Hermes tool dispatch and approvals] --> B[Python TerminalEnvironment adapter]
    B -->|Private framed RPC| D
    subgraph C[Rootless Podman container]
      D[Node service] --> E[just-bash interpreter]
      E --> F[InMemoryFs]
    end
    E -. Future gated bridge .-> G[Capability broker]
```

See [SPEC](SPEC.md) for the architecture and contract, [SECURITY](SECURITY.md) for threats and deployment restrictions, and [ROADMAP](ROADMAP.md) for release gates.

## Development

Requires Node 24 (tested), npm and Python 3.12+ (CI target). On a trusted development machine:

```sh
cd service
npm ci --ignore-scripts --no-audit --no-fund
npm test
cd ..
python -m unittest discover -s tests -v
```

The Python tests launch Node directly as a **test fixture only**; the actual provider does not offer a native fallback. Do not feed untrusted input into that test fixture.

### Experimental installation (not yet a validated deployment)

The following is a proposed manual smoke-test procedure, not a supported production installation.

1. Use a disposable Linux host or VM with rootless Podman, working cgroup limits and Hermes at the audited revision. Use a dedicated test profile with no sensitive credentials or external MCP, native code, delegation, process, desktop/browser, skills or cron access. Verify the actual exposed tool list; terminal restrictions do not constrain other tools. Disable automatic/background execution and use only trusted foreground test scripts.
2. Build the image locally from repository root:

   ```sh
   podman build -f deployment/Containerfile -t localhost/hermes-just-bash:0.1.0 .
   ```

3. Place this checkout under the dedicated profile's plugins directory as `hermes-just-bash`. For a default Hermes home that directory is `~/.hermes/plugins/`; use the actual profile home for isolated testing. Enable the plugin and set the backend using Hermes' plugin/config commands:

   ```sh
   export HERMES_JUST_BASH_EXPERIMENTAL=1
   hermes plugins enable hermes-just-bash
   hermes config set terminal.backend just_bash
   ```

4. In the test profile config, set `terminal.cwd: /workspace`, `terminal.container_persistent: false`, and `terminal.timeout: 30`. Confirm that approval guards remain enabled. The adapter deliberately rejects other initial paths and image overrides; availability checks only opt-in and Podman presence.
5. In a trusted smoke test, write, read and search a virtual file across calls, verify error codes, close the session and inspect container cleanup. If Hermes exposes unsupported tools, do not rely on the backend as a security boundary.

The image tag is operator-controlled; the prototype refuses to pull images at runtime. Pin an audited image digest before deployment. No production trust claim is made for the mutable build base image.

## Project documents

| File | Purpose |
| --- | --- |
| [SPEC.md](SPEC.md) | Vision, source grounding, normative contract and design |
| [ROADMAP.md](ROADMAP.md) | Incremental milestones and acceptance gates |
| [SECURITY.md](SECURITY.md) | Threat model, controls, gaps and reporting |
| [AGENTS.md](AGENTS.md) | Contributor and agent instructions |
| [CLAUDE.md](CLAUDE.md) | Git symlink to AGENTS.md |
| [CHANGELOG.md](CHANGELOG.md) | Unreleased changes and evidence |

## License

A repository license has not yet been selected by the owner. Upstream packages retain their respective licenses. Do not assume this project's code is licensed for redistribution until a license is explicitly adopted.
