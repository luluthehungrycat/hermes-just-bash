# Roadmap

The project ships incremental evidence-backed slices, not feature-complete claims. A completed checkbox requires recorded evidence. Prioritize security and actual Hermes productivity over emulating every Bash option.

## 0 — Feasibility prototype

- [x] Source review of terminal registration, file tools, execution, process and just-bash interfaces.
- [x] Standalone provider and direct environment adapter.
- [x] Pinned npm dependency, restricted interpreter, private framed RPC and development tests.
- [x] Proposed rootless Podman launcher and container build.
- [ ] Validate actual registration/availability, terminal dispatch, config, setup and teardown in the pinned Hermes release.
- [ ] Build and run container; inspect effective flags, ownership, memory, CPU and network policy.
- [ ] Verify explicit removal on teardown.

Gate: actual trusted Hermes CLI session through the backend; not yet satisfied.

## 1 — Functional MVP

- [ ] Exercise Hermes read_file, write_file, patch modes, search_files; verify newline/BOM/Unicode/binary, quoting, limits, missing paths, stale writes and SHA-256 verification.
- [ ] Prove actual provider error mapping, stdin and no host fallback.
- [ ] Define cwd semantics and accurate observation using supported upstream interfaces; no guest-controlled PWD.
- [ ] Introduce capability-aware refusals for background/process, execute_code, desktop and incompatible tools with upstream cooperation if necessary.
- [ ] Add independent watchdog, interrupt handling, deduplication, bounded concurrency and orphan cleanup. Test restart/loss explicitly.
- [ ] Test session/child/profile routing and cleanup; lifecycle must not reuse stale handles.

Gate: useful foreground and supported file-tool workflows; documented refusals; no silent host fallback.

## 2 — Security validation

- [ ] Complete SECURITY.md adversarial suite and upstream security regressions.
- [ ] Verify actual approval layer and no host-side fast path in every enabled Hermes tool.
- [ ] Validate actual denial of host FS, secrets, network, cross-scope handles, native subprocesses, resource exhaustion and malformed frames.
- [ ] Dependency audit, image and CI pinning, review crash/orphan behavior.
- [ ] Independent security review and documented limits; do not claim guarantees.
- [ ] Define production deployment guide and release criteria.

Gate: no unresolved critical/high findings on enabled features and demonstrated external containment. Only then consider untrusted-document workflows.

## 3 — Computational profiles

- [ ] Add optional CPython WASM and QuickJS separately, never ambient Node or native Python.
- [ ] Validate shared VFS, bridge cancellation, worker memory and output limits; add optional SQLite with query quotas.
- [ ] Compare stateless backend-aware execute_code vs separate virtual-code tool; avoid fake detached kernels and file-RPC deadlocks.
- [ ] Select capability profile schema with explicit defaults and no automatic escalation.
- [ ] Benchmark cold/warm latency, RSS, completion success, token usage, unsupported calls and concurrent capacity against Podman.

Gate: useful data processing without expanding unintended authority.

## 4 — Tool broker

- [ ] Design authenticated agent identity and resource/argument-scoped capabilities.
- [ ] Expose a small read-only tool allowlist through custom commands or JS invokeTool.
- [ ] Enforce quotas, approvals, cancellation, audit logs, nested-call safety and no host creds.
- [ ] Add write operations only with explicit authorization and idempotency; deny remote shell and arbitrary MCP dispatch by default.
- [ ] Test confused-deputy, unauthorized repository, cross-agent and replay attempts.

## 5 — Persistence and advanced operation

- [ ] Validated workspace snapshot/restore; ownership, TTL, version and quotas.
- [ ] Virtual jobs with honest execution handles if upstream supports capability-aware process dispatch.
- [ ] Evaluate gVisor/Kata/krun launchers, ARM64 and constrained platforms.
- [ ] Hosted scopes only after implementing the full required interface and passing Hermes scope conformance.
- [ ] Trial AI Terrarium / restricted Nightshift on disposable environments, then assess general adoption.

## Open decisions

Configuration namespace and plugin API versioning; upstream capability flags; accurate cwd metadata; filesystem direct-operation extension; cancellation protocol; session vs agent ownership; license selection by owner; secure image distribution. No exact delivery dates are assumed.
