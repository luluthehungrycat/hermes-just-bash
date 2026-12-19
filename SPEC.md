# Technical specification

Status: draft v0.1, 2026-12-19. Normative words MUST/MUST NOT express intended requirements, not proof of implementation.

## 1. Vision and scope

Hermes agents should receive a computing environment proportional to their responsibility. Provide ordinary Bash scripts, composable text/data tooling and a consistent virtual FS for research, coordination, task triage and assistants. Native software development, desktop sessions and OS administration belong in a separate user-authorized backend. Never automatically escalate.

The initial slice is a foreground, restricted, ephemeral, single-environment prototype. It is not a production sandbox, multi-tenant offering, full Bash emulation, Git client or native Python alternative.

## 2. Source grounding

Reviewed 2026-12-19:
- [Hermes ed5af249](https://github.com/NousResearch/hermes-agent/commit/ed5af249856f55241b3e25f670b7101242764bc4)
- [TerminalEnvironment and provider](https://github.com/NousResearch/hermes-agent/blob/ed5af249856f55241b3e25f670b7101242764bc4/agent/terminal_env_provider.py)
- [Provider developer guide](https://github.com/NousResearch/hermes-agent/blob/ed5af249856f55241b3e25f670b7101242764bc4/apps/docs/content/en/developer-guide/terminal-environment-plugin.md)
- [Backend factory](https://github.com/NousResearch/hermes-agent/blob/ed5af249856f55241b3e25f670b7101242764bc4/terminal_backends/backends.py)
- [File operations](https://github.com/NousResearch/hermes-agent/blob/ed5af249856f55241b3e25f670b7101242764bc4/tools/builtin/files/operations.py), [search](https://github.com/NousResearch/hermes-agent/blob/ed5af249856f55241b3e25f670b7101242764bc4/tools/builtin/files/search.py)
- [Remote execute_code](https://github.com/NousResearch/hermes-agent/blob/ed5af249856f55241b3e25f670b7101242764bc4/tools/code_execution_tool.py#L610-L814), [detached kernel](https://github.com/NousResearch/hermes-agent/blob/ed5af249856f55241b3e25f670b7101242764bc4/tools/code_kernel_remote.py#L235-L295)
- [Process registry](https://github.com/NousResearch/hermes-agent/blob/ed5af249856f55241b3e25f670b7101242764bc4/terminal_backends/process_registry.py), [lifecycle](https://github.com/NousResearch/hermes-agent/blob/ed5af249856f55241b3e25f670b7101242764bc4/terminal_backends/lifecycle.py), [hosted scopes](https://github.com/NousResearch/hermes-agent/blob/ed5af249856f55241b3e25f670b7101242764bc4/terminal_backends/hosted_scope.py)
- [just-bash d24d395c](https://github.com/vercel-labs/just-bash/commit/d24d395cb311cf79f074dbe87a8bacffc9b804f9), [Bash API](https://github.com/vercel-labs/just-bash/blob/d24d395cb311cf79f074dbe87a8bacffc9b804f9/packages/just-bash/src/Bash.ts), [limits](https://github.com/vercel-labs/just-bash/blob/d24d395cb311cf79f074dbe87a8bacffc9b804f9/packages/just-bash/src/limits.ts), [threat model](https://github.com/vercel-labs/just-bash/blob/d24d395cb311cf79f074dbe87a8bacffc9b804f9/THREAT_MODEL.md).

Context7 and gh-grep supplemented the source review. The npm dependency is 3.6.5 (also the package version at the audited source revision); equivalence of the published tarball and every source line is not established.

Verified upstream: registration via register_terminal_environment_provider; current execute result uses returncode, output; non-host file tools dispatch via environment execute; separate interpreter state per exec and retained VFS; optional WASM CPython, QuickJS, custom commands and tool invocation. These facts do not establish end-to-end compatibility.

## 3. Architecture and responsibilities

```mermaid
flowchart LR
  H[Hermes tools] --> A[Provider / adapter]
  A -->|length-prefixed RPC| S[Node service in rootless container]
  S --> J[just-bash]
  J --> V[(Virtual filesystem)]
  J -. future .-> B[Scoped tool broker]
```

- Provider registers as just_bash with is_remote/is_container true, skip_container_guards false, supports_streams/serves_hosted_scopes false, session_isolated_when_nonpersistent true.
- Direct TerminalEnvironment implementation avoids native Bash wrappers and subprocess assumptions from BaseEnvironment/ScriptBackend.
- Python controls launcher arguments, process lifecycle and transport. Node controls execution and VFS. No second workspace authority. A container per environment is the proposed hard containment layer; a local development test fixture is not equivalent.
- Fixed local image tag and fixed launcher policy; no per-task image or hosted identity overrides. Rootless check is a prerequisite, not a security proof.
- No generic host command, real host FS bridge, mounts, credentials or tools. Do not pass container_config wholesale into Podman.

## 4. Protocol v1

One private bidirectional pipe pair, one service per environment, serial execution. UTF-8 JSON with four-byte unsigned big-endian byte length. Maximum 8 MiB per frame. Request and response carry identical opaque request id. Only methods hello and execute exist. EOF releases process; malformed frames terminate service.

Request example:

```json
{"id":"abc","method":"execute","params":{"command":"cat memo","cwd":"/workspace","stdin":null,"timeout_ms":1000}}
```

Response:

```json
{"id":"abc","result":{"stdout":"text","stderr":"","exit_code":0}}
```

Translate to Hermes output/returncode. Output merges stdout then stderr, not temporal ordering. A command failure returns its interpreter code; 125 represents adapter refusal/loss, 126 invalid virtual cwd. No success on missing or malformed response. Neither caller-controlled output nor file contents are control frames. No authentication handshake is required for private inherited pipes; no network endpoint exists. Future broker transports require explicit authentication/authorization.

## 5. Lifecycle and shell semantics

A provider-created environment owns one Node/container process and one Bash instance. Files persist across calls until cleanup. Default cwd /workspace and scratch /tmp inside VFS. Each call gets explicit cwd and fresh shell state; cd/export/functions/aliases do not persist across calls. No fabricated cwd_observed marker. Missing explicit cwd is refused. Future cwd state must be obtained from trusted interpreter metadata, not guest-controlled PWD.

Serialization protects individual calls, not multi-call read/edit/write transactions. Hermes may alias children into one environment; distinct actual environment instances, not arbitrary task IDs, define the current isolation boundary. Validate task/profile routing before multi-agent production use. No durable storage. On timeout, interpreter limit or transport abort distinguish known result from ambiguous partial mutation. On transport loss close the environment and attempt container removal; do not silently restore/replay. Cleanup failure must be visible. Future idempotency ledger and external supervisor are required before side-effectful bridges.

## 6. Capability matrix

| Feature | v0.1 prototype | Future |
| --- | --- | --- |
| Foreground Bash, pipes, redirects | service-tested subset | compatibility suite |
| read/write/patch/search | shell primitives tested; Hermes path unverified | end-to-end file tools, atomicity |
| GNU utility flags | subset only | parity fixtures |
| Python-dependent delete and UTF-16 | unsupported | explicit VFS operations or opt-in WASM |
| execute_code | incompatible; operator must disable | provider capability / stateless code API |
| Background/process/PTY | no native support; Hermes pre-dispatch gating unresolved | honest virtual jobs if useful |
| SQLite, Python, JS | excluded from profile | opt-in with hard containment |
| Network, MCP, custom commands | disabled / absent | scoped broker, no generic network |
| Snapshots | absent | validated import/export with quotas |
| Hosted scopes | refused | separate security design and conformance |

Hermes remote execute_code expects detached kernel/PID or per-call file RPC polling; serialized execution risks deadlock with polling. No fake PID, local fallback or secret token shortcut. Background registry assumes OS processes and log/exit files. supports_streams=false does not disable every background entry point. Before broader use add upstream capability-aware tool gating or prove an equally reliable profile policy. File tools use shell flags, binary encodings, stdin, atomic moves, hashing, and Python in some paths; command names alone are not parity evidence.

## 7. Resource and deployment policy

Prototype: restricted command allowlist, no host FS/fetch/extension hooks, Python/JS false, SQLite/archive commands omitted, upstream hardened profile; 1 MiB source/output, 4 MiB interpreter input, 64 MiB retained VFS, per-call <=30 seconds. Framing accounts for JSON expansion separately and can reject oversized payloads earlier. Podman cap: 512 MiB memory/swap combined, 1 CPU, 64 processes; no network, no explicit volumes, non-root UID, read-only root, no capabilities, no-new-privileges. These are configuration requests; validate effective policy, implicit engine mounts, cgroups and cleanup on target systems.

Interpreter cancellation is cooperative. A Python-side deadline terminates the client and requests actual container removal. No guarantee of immediate cancellation on user interrupt or cleanup on hard crash. Quotas do not mathematically bound every allocation or OS resource. Add independent supervisor, aggregate concurrency quotas, explicit cancellation RPC and startup/idle reaping before production.

## 8. Future capabilities and authorization

Python/JS run inside WASM, not host runtimes; SQLite offers local structured state. Enable independently with tests, bounded bridge traffic and external hard memory caps. Persistent shell functions or interpreter variables are not implied. For a tool broker, bind request identity outside guest data; intersect session capabilities with an explicit allowlist; validate schemas, resource IDs, operation permissions, quotas, timeouts and approvals. Do not pass raw credentials; never call a tool with greater authority simply because it was reachable through MCP. Keep nested requests non-deadlocking and cancel safely, with auditable idempotency for mutations.

Snapshots: typed manifest, canonical virtual paths, byte/file limits, validated metadata, reject traversal/symlinks/special files unless explicitly designed; version and hash, atomic restore, no default persistence. Strong ownership and expiry controls required.

## 9. Acceptance criteria

See ROADMAP.md for milestone-specific gates. The release claim must match evidence: source review != smoke tests != Hermes end-to-end != security validation. See SECURITY.md for residual risk.
