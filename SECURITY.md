# Security policy

## Status

Experimental, unreleased, trusted inputs only. **Do not use as a security boundary for hostile scripts, untrusted PRs or multiple tenants yet.** No production version or security support SLA exists. No security assurance follows merely from rootless Podman, an interpreter allowlist or passing local tests.

Report suspected issues privately to the repository owner via GitHub private vulnerability reporting if enabled; otherwise request a private contact channel without posting exploit material or secrets publicly. Include affected revision, impact, prerequisites, reproduction in an isolated test environment and affected capabilities.

## Assets, adversaries, and trust

Protect the host, credentials, Hermes profile/tool permissions, workspace ownership, service availability, and integrity of external side effects. Threat actors include malicious agent-authored input (including prompt injection in PRs/documents), malicious imported files, a compromised dependency, a compromised interpreter worker and an agent trying to exceed delegated authority. Trust the operator, Hermes/plugin code, installed Node/package dependencies, launcher and OS/container engine. External tools are individually privileged capabilities and are NOT automatically sandboxed by this plugin.

## Boundaries

1. Hermes approvals and profile tool permissions.
2. Python adapter with fixed argv and private framed pipe, no model-selected executable.
3. Independent rootless container policy and resource control.
4. just-bash AST interpreter with restricted commands, InMemoryFs and bounded execution.
5. Future tool broker (absent today), independently authorized.

Standalone just-bash restricts guest capabilities but is not an OS isolation boundary. If the interpreter escapes to Node, the process's OS authority becomes relevant. gVisor mediates kernel interaction and microVMs use a guest kernel; they are complementary to interpreter restriction, not interchangeable proofs of safety.

## Threat register

| Threat | Main mitigation | Remaining release blocker |
| --- | --- | --- |
| Host FS or env leak | InMemoryFs and no explicit mounts; no guest env forwarding | verify implicit Podman mounts, host canaries, Hermes bypass paths |
| Node/WASM escape | separate rootless container, non-root, caps dropped | audit actual policy, dependencies, OS limits; WASM disabled |
| Malicious input / parser exhaustion | upstream hardened limits, frame and input caps | fuzz, memory and disk/cgroup assertions |
| Denial of service across workspaces | per-container caps | aggregate quotas, idle/orphan reaper |
| Cross-session access | separate service per environment | verify Hermes aliasing, profile boundaries, no tenant support |
| Network exfiltration | network disabled at interpreter and container | test effective network policy, other Hermes tools |
| RPC corruption / result spoofing | private pipes, length and id checks | fuzz protocol, strict schema, output backpressure |
| Partial command replay | command errors return nonzero; on transport loss refuse further calls | end-to-end retries, request deduplication |
| Background or execute_code incompatibility | no process/stream support, Python excluded | reliable upstream gating and tool policy |
| Cleanup / orphaned container | remove fixed UUID name after child termination | crash/interruption supervisor and cleanup tests |
| Excessive tool authority | no MCP bridge | capability broker and approval context before adding |
| Dependency compromise | npm lock, no install scripts | audit dependencies, pin image digest and CI action SHAs |
| Snapshot/import abuse | not implemented | validated manifest, limits, authorization |

## Deployment conditions

Use a disposable test host, trusted inputs, dedicated profile, no sensitive credentials. Explicit HERMES_JUST_BASH_EXPERIMENTAL=1 is acknowledgement of prototype status, not an isolation guarantee. Check rootless mode, actual cgroup enforcement, no host mounts (including engine defaults), network namespace, PID/memory/CPU ceilings and no access to container engine sockets. The image tag and base image are mutable operator-controlled inputs; pin audited digests before actual deployment. A malicious image or compromised operator can bypass all intended controls. The adapter transports only guest commands via IPC; Podman launcher inherits a small operator environment and must not forward those variables into the guest.

Disable/remove incompatible Hermes capabilities and verify actual per-profile tool exposure, including code execution, process management, background requests, browser/desktop, MCP, delegation, cron, skills, media and host-side file APIs. supports_streams=false is not a universal tool gate. Local test fixture invokes Node without containment; never expose it to a model/untrusted inputs.

## Tests required before use with untrusted input

Host file and env canaries; filesystem path/symlink/encoding cases; no network/metadata access; disabled Python/JS/SQLite/archive/native commands; malformed/oversize frame; cancellation and stale responses; actual cgroup exhaustion; process kill and orphan cleanup; cross-environment and cross-profile scoping; Hermes actual file tool and approval dispatch; no unsafe retry/fallback. Run upstream security regression tests against a matching source revision and document the result and deployment policy. Unit tests alone are insufficient.

No automatic escalation, no security-by-prompt, no general host command or unrestricted MCP bridge. If a capability fails its security gate, disable it until fixed.
