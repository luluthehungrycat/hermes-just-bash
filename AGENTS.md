# Agent and contributor instructions

## Product direction

Build a capability-restricted, harness-integrated virtual workspace for Hermes Agent, not a clone of a general Linux container. Prefer small verifiable changes and upstream extension points over monkey-patching Hermes.

Read SPEC.md and SECURITY.md before editing runtime or policy code; ROADMAP.md defines the release gates. Update CHANGELOG.md with evidence, not aspirational claims. CLAUDE.md must remain a genuine symlink to this file (Git mode 120000).

## Safety invariants

- Treat agent commands, files, tool results and imported data as untrusted. Never execute them as host shell, Node source or Python code.
- No silent host fallback, host-path mounts, credential forwarding, container engine socket, arbitrary URL fetching, dynamic tool discovery or agent-controlled launcher arguments.
- Preserve Hermes approvals; never enable skip_container_guards merely because the environment is disposable.
- All guest file operations must target the same virtual FS. Never turn on uses_host_filesystem.
- Use explicit capabilities; unsupported operations fail closed, not success-shaped stubs.
- Outer process/OS containment is mandatory for the provider. Development tests may use the trusted local fixture; never expose it to untrusted agents.
- Keep process ownership, per-request budgets, cancellation, cleanup, and uncertain outcomes explicit. Do not silently retry partially executed commands.
- No hosted/multi-tenant claims until genuine cross-scope tests pass. No auto-escalation to native execution.
- A safe terminal does not automatically make skills, MCP, cron, delegation or all Hermes tools safe.

## Workflow

1. Verify current upstream interfaces, checking pinned source references in SPEC.md; inspect actual code, not just documentation. Do not change upstream repos without separate approval.
2. Make changes in small slices; add tests for normal and failure paths. Prefer real integration tests over mocks that hide boundary failures.
3. Run `cd service && npm ci --ignore-scripts --no-audit --no-fund && npm test`, then `python -m unittest discover -s tests -v` from root.
4. For security-sensitive changes, review the threat model, inspect effective container policy and run sandbox acceptance tests on a disposable machine. Report tests not executed.
5. Keep dependency versions pinned and lockfile committed; inspect dependency changes and image digests. Do not commit credentials, node_modules, logs, workspace snapshots or downloaded upstream repositories.
6. Do not present compatibility or security as verified without evidence. If an unsafe behavior is discovered, disable the affected capability before expanding functionality.

## Layout

- Root Python files implement the provider, environment contract and framed transport.
- service/ owns the virtual FS, command registry and interpreter execution.
- deployment/ contains the development container build.
- tests/ and service/test.mjs exercise the current prototype.
- .github/workflows/test.yml is a development check, not a full security gate.

Use focused review/fix loops; unresolved high-impact security issues block the affected milestone. Keep architecture decisions and assumptions documented.
