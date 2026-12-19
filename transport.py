"""Private length-prefixed RPC to one rootless Podman container per environment."""
import json
import os
import select
import shutil
import struct
import subprocess
import time
import uuid

MAX_FRAME = 8 * 1024 * 1024
IMAGE = "localhost/hermes-just-bash:0.1.0"


def _host_env():
    return {k: os.environ[k] for k in ("PATH", "HOME", "XDG_RUNTIME_DIR", "USER", "LOGNAME") if k in os.environ}


class FramedTransport:
    """Transport for trusted launcher argv; never accepts argv from a guest."""
    def __init__(self, argv):
        self.proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, env=_host_env(), bufsize=0)
        self.closed = False
        os.set_blocking(self.proc.stdin.fileno(), False)
        os.set_blocking(self.proc.stdout.fileno(), False)

    def _transfer(self, fd, data, size, deadline):
        result = bytearray()
        offset = 0
        while offset < size:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("RPC deadline")
            if data is None:
                if not select.select([fd], [], [], remaining)[0]:
                    raise TimeoutError("RPC read deadline")
                chunk = os.read(fd, size - offset)
                if not chunk:
                    raise EOFError("RPC closed")
                result.extend(chunk)
                offset += len(chunk)
            else:
                if not select.select([], [fd], [], remaining)[1]:
                    raise TimeoutError("RPC write deadline")
                offset += os.write(fd, data[offset:])
        return bytes(result)

    def request(self, method, params, timeout):
        if self.closed:
            raise RuntimeError("closed transport")
        request_id = uuid.uuid4().hex
        payload = json.dumps({"id": request_id, "method": method, "params": params},
                             ensure_ascii=True, allow_nan=False).encode()
        if len(payload) > MAX_FRAME:
            raise ValueError("RPC frame too large")
        deadline = time.monotonic() + timeout
        packet = struct.pack(">I", len(payload)) + payload
        self._transfer(self.proc.stdin.fileno(), packet, len(packet), deadline)
        size = struct.unpack(">I", self._transfer(self.proc.stdout.fileno(), None, 4, deadline))[0]
        if not 0 < size <= MAX_FRAME:
            raise RuntimeError("invalid response size")
        reply = json.loads(self._transfer(self.proc.stdout.fileno(), None, size, deadline))
        if reply.get("id") != request_id or not isinstance(reply.get("result"), dict):
            raise RuntimeError("invalid RPC response")
        return reply["result"]

    def close(self):
        if not self.closed:
            self.closed = True
            try:
                if self.proc.poll() is None:
                    self.proc.kill()
                self.proc.wait(timeout=3)
            finally:
                self.proc.stdin.close()
                self.proc.stdout.close()


class PodmanTransport(FramedTransport):
    def __init__(self):
        podman = shutil.which("podman")
        if not podman:
            raise RuntimeError("rootless Podman is required")
        self.podman = podman
        rootless = subprocess.run([podman, "info", "--format", "{{.Host.Security.Rootless}}"],
                                  env=_host_env(), capture_output=True, text=True, timeout=10, check=True)
        if rootless.stdout.strip() != "true":
            raise RuntimeError("rootless Podman required")
        self.name = "hermes-jb-" + uuid.uuid4().hex
        super().__init__([podman, "run", "--rm", "-i", "--name", self.name,
                          "--pull=never", "--network=none", "--read-only", "--cap-drop=ALL",
                          "--security-opt=no-new-privileges", "--pids-limit=64",
                          "--memory=512m", "--memory-swap=512m", "--cpus=1",
                          "--user=10001:10001", IMAGE])

    def close(self):
        try:
            super().close()
        finally:
            # Kill the actual container, not just its client process. No guest-derived arguments.
            result = subprocess.run([self.podman, "rm", "-f", "--ignore", self.name],
                                    env=_host_env(), stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, timeout=10)
            if result.returncode:
                raise RuntimeError("could not confirm container cleanup; inspect Podman")
