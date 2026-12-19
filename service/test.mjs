import test from "node:test";
import assert from "node:assert/strict";
import { createEngine } from "./engine.mjs";

const run = (dispatch, command, options = {}) =>
  dispatch("execute", { command, cwd: "/workspace", timeout_ms: 1000, ...options });

test("filesystem survives calls but not environments", async () => {
  const a = createEngine(), b = createEngine();
  assert.equal((await run(a, "printf 'hello' > note")).exit_code, 0);
  assert.equal((await run(a, "cat note")).stdout, "hello");
  assert.notEqual((await run(b, "cat note")).exit_code, 0);
});

test("exit status, stdin and leading heredoc whitespace", async () => {
  const d = createEngine();
  assert.equal((await run(d, "false")).exit_code, 1);
  assert.equal((await run(d, "cat", {stdin: "Grüße\n"})).stdout, "Grüße\n");
  assert.equal((await run(d, "cat <<EOF\n  indented\nEOF")).stdout, "  indented\n");
});

test("unknown commands, missing cwd and disabled networking fail", async () => {
  const d = createEngine();
  for (const cmd of ["definitely-not-a-command", "curl https://example.com", "python3 -c 'print(1)'", "js-exec -c '1+1'", "sqlite3 x.db 'select 1'"])
    assert.notEqual((await run(d, cmd)).exit_code, 0, cmd);
  assert.equal((await run(d, "pwd", {cwd:"/missing"})).exit_code, 126);
});

test("working directory is explicitly scoped", async () => {
  const d = createEngine();
  await run(d, "mkdir sub; cd sub");
  assert.equal((await run(d, "pwd")).stdout.trim(), "/workspace");
  assert.equal((await run(d, "pwd", {cwd:"/workspace/sub"})).stdout.trim(), "/workspace/sub");
});

test("bounded loop returns failure and service stays available", async () => {
  const d = createEngine();
  assert.notEqual((await run(d, "while true; do :; done", {timeout_ms:100})).exit_code, 0);
  assert.equal((await run(d, "echo alive")).stdout.trim(), "alive");
});
