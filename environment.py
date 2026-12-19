"""Run-to-completion adapter; never resolves a guest path on the host."""
import threading


class JustBashEnvironment:
    uses_host_filesystem = False
    cleanup_stops_processes = True
    env_type = "just_bash"

    def __init__(self, transport, *, cwd="/workspace", timeout=30):
        self._transport = transport
        self._lock = threading.RLock()
        self.cwd = cwd
        self.timeout = timeout
        self._closed = False
        self._cleanup_confirmed = False
        try:
            hello = transport.request("hello", {}, 10)
            if hello != {"protocol": 1, "profile": "restricted"}:
                raise RuntimeError("incompatible just-bash service")
        except Exception:
            transport.close()
            raise

    def get_temp_dir(self):
        return "/tmp"

    def execute(self, command, cwd="", *, timeout=None, stdin_data=None,
                rewrite_compound_background=True, bounded_capture=False,
                yield_handler=None, allow_cwd_fallback=False):
        with self._lock:
            if self._closed:
                return {"output": "just-bash workspace is lost or closed", "returncode": 125}
            try:
                seconds = min(30, max(0.1, float(self.timeout if timeout is None else timeout)))
                result = self._transport.request("execute", {
                    "command": command, "cwd": cwd or self.cwd,
                    "stdin": stdin_data, "timeout_ms": int(seconds * 1000)
                }, seconds + 2)
                if (type(result.get("exit_code")) is not int or
                    not isinstance(result.get("stdout"), str) or
                    not isinstance(result.get("stderr"), str)):
                    raise RuntimeError("invalid service response")
                # Hermes consumes merged text; ordering between streams is not preserved.
                return {"output": result["stdout"] + result["stderr"],
                        "returncode": result["exit_code"]}
            except Exception:
                # A partially completed mutation must not be replayed automatically.
                try:
                    self.cleanup()
                except Exception:
                    return {"output": "just-bash transport failed; workspace lost; cleanup unconfirmed; inspect Podman",
                            "returncode": 125}
                return {"output": "just-bash transport failed; workspace lost; execution outcome uncertain",
                        "returncode": 125}

    def cleanup(self):
        with self._lock:
            self._closed = True
            if not self._cleanup_confirmed:
                self._transport.close()
                self._cleanup_confirmed = True
