import { createEngine } from "./engine.mjs";
const MAX_FRAME = 8 * 1024 * 1024;
const dispatch = createEngine();
let pending = Buffer.alloc(0);

function writeFrame(value) {
  const body = Buffer.from(JSON.stringify(value));
  if (body.length > MAX_FRAME) throw new Error("response too large");
  const header = Buffer.alloc(4);
  header.writeUInt32BE(body.length);
  process.stdout.write(Buffer.concat([header, body]));
}

try {
  for await (const chunk of process.stdin) {
    pending = Buffer.concat([pending, chunk]);
    while (pending.length >= 4) {
      const length = pending.readUInt32BE();
      if (!length || length > MAX_FRAME) throw new Error("invalid frame size");
      if (pending.length < length + 4) break;
      const request = JSON.parse(pending.subarray(4, length + 4).toString("utf8"));
      pending = pending.subarray(length + 4);
      if (typeof request.id !== "string" || request.id.length > 64) throw new Error("bad id");
      const result = await dispatch(request.method, request.params);
      writeFrame({ id: request.id, result });
    }
  }
  if (pending.length) throw new Error("incomplete frame");
} catch {
  // Do not leak host paths or replay an ambiguous request.
  process.exitCode = 1;
}
