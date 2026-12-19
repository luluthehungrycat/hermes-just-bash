import { Bash } from "just-bash";

const commands = [
  "echo","printf","cat","ls","mkdir","mktemp","rmdir","touch","rm","cp","mv",
  "chmod","pwd","readlink","head","tail","wc","stat","grep","fgrep","egrep",
  "rg","sed","awk","sort","uniq","comm","cut","paste","tr","rev","nl","fold",
  "tee","find","basename","dirname","tree","du","env","printenv","xargs",
  "true","false","bash","sh","jq","base64","diff","date","sleep","timeout",
  "seq","expr","sha256sum","file","which","od"
];

export function createEngine() {
  const bash = new Bash({
    cwd: "/workspace",
    env: { HOME: "/workspace", PATH: "/usr/bin:/bin", TMPDIR: "/tmp" },
    commands,
    python: false, javascript: false, defenseInDepth: true,
    executionLimitProfile: "hardened",
    executionLimits: {
      maxSourceBytes: 1024 * 1024, maxInputBytes: 4 * 1024 * 1024,
      maxOutputSize: 1024 * 1024, maxFileSystemBytes: 64 * 1024 * 1024,
      maxExecutionTimeMs: 30000
    }
  });
  const ready = bash.fs.mkdir("/workspace", { recursive: true })
    .then(() => bash.fs.mkdir("/tmp", { recursive: true }));

  return async function dispatch(method, params) {
    await ready;
    if (method === "hello") return { protocol: 1, profile: "restricted" };
    if (method !== "execute" || !params || typeof params.command !== "string" ||
        typeof params.cwd !== "string" || !params.cwd.startsWith("/") ||
        (params.stdin != null && typeof params.stdin !== "string") ||
        !Number.isInteger(params.timeout_ms) || params.timeout_ms < 100 || params.timeout_ms > 30000) {
      return { stdout: "", stderr: "unsupported or invalid request\n", exit_code: 125 };
    }
    const fail = { stdout: "", stderr: "invalid virtual working directory\n", exit_code: 126 };
    try {
      if (!(await bash.fs.stat(params.cwd)).isDirectory) return fail;
    } catch { return fail; }
    const result = await bash.exec(params.command, {
      cwd: params.cwd, stdin: params.stdin ?? undefined, rawScript: true,
      signal: AbortSignal.timeout(params.timeout_ms)
    });
    return { stdout: result.stdout, stderr: result.stderr, exit_code: result.exitCode };
  };
}
