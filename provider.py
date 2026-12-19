"""Provider for the audited Hermes TerminalEnvironment protocol."""
import os
import shutil

from agent.terminal_env_provider import TerminalEnvironmentProvider
from .environment import JustBashEnvironment
from .transport import PodmanTransport


class JustBashProvider(TerminalEnvironmentProvider):
    name = "just_bash"
    display_name = "Just Bash (experimental)"
    is_remote = True
    is_container = True
    supports_streams = False
    serves_hosted_scopes = False
    session_isolated_when_nonpersistent = True

    @property
    def skip_container_guards(self):
        return False

    @property
    def default_cwd(self):
        return "/workspace"

    @property
    def env_description(self):
        return ("an ephemeral just-bash VFS; foreground scripts only; no native "
                "executables, background jobs, Python, networking or host files; "
                "cwd and shell variables do not persist across calls")

    def is_available(self):
        # Explicit operator opt-in, not a claim that the image passes security tests.
        return os.environ.get("HERMES_JUST_BASH_EXPERIMENTAL") == "1" and bool(shutil.which("podman"))

    def setup_instructions(self):
        return ["Read README.md and SECURITY.md; build the local image, use rootless Podman, "
                "disable incompatible tools, then explicitly opt in. Trusted inputs only."]

    def create_environment(self, *, cwd, timeout, task_id="default", image=None,
                           container_config=None, **kwargs):
        if not self.is_available():
            raise RuntimeError("just-bash experimental backend is not enabled")
        if image:
            raise RuntimeError("per-task image overrides are not supported")
        if kwargs.get("scope") is not None or kwargs.get("sandbox") is not None:
            raise RuntimeError("hosted scopes are not supported")
        if cwd not in ("", "/workspace", "/", "~"):
            raise RuntimeError("initial cwd must be a virtual /workspace or /")
        return JustBashEnvironment(PodmanTransport(), cwd="/" if cwd == "/" else "/workspace", timeout=timeout)
