# Changelog

## Unreleased — 0.1.0 feasibility prototype (2026-12-19)

### Added
- Experimental standalone Hermes terminal provider, direct environment adapter and private framed subprocess transport.
- Fixed restricted just-bash command profile, in-memory workspace, upstream hardened limits and pinned just-bash 3.6.5 dependency.
- Rootless Podman launcher and development Containerfile; no host fallback.
- Service and adapter tests, development CI, contributor instructions and architecture/security/roadmap docs.

### Known limitations
- Trusted-input prototype only; no end-to-end Hermes or Podman test yet.
- No persistent cwd/variables, background/PTY, execute_code integration, WASM runtimes, network, tools bridge, or durable workspaces.
- Hermes tool gating, external enforcement, cancellation, crash cleanup, resource accounting and compatibility require further validation.
- No published release; license selection remains with the repository owner.

### Validation evidence (initial commit)
- Node v24.24.0: 5/5 service tests passed with installed just-bash 3.6.5.
- Python adapter tests: 5/5 passed against the actual Node service via private framed pipes (trusted local fixture, not Podman).
- Python source files compiled and CLAUDE.md resolves to AGENTS.md locally.
- Not run: live Hermes provider registration, Podman deployment, full upstream security suites, hostile-workload tests, performance benchmarks.
