import pathlib
import tempfile
import unittest

from environment import JustBashEnvironment
from transport import FramedTransport

ROOT = pathlib.Path(__file__).resolve().parents[1]


class AdapterTest(unittest.TestCase):
    def setUp(self):
        # Trusted local development only; never used by provider.
        self.env = JustBashEnvironment(FramedTransport(["node", str(ROOT / "service/server.mjs")]))
        self.addCleanup(self.env.cleanup)

    def test_roundtrip(self):
        self.assertEqual(self.env.execute("cat > note", stdin_data="Grüße\n")["returncode"], 0)
        self.assertEqual(self.env.execute("cat note")["output"], "Grüße\n")
        self.assertEqual(self.env.execute("false")["returncode"], 1)

    def test_atomic_write_primitives(self):
        result = self.env.execute('mkdir -p dir; t=$(mktemp -p dir .tmp.XXXXXX) && cat > "$t" && mv "$t" dir/note', stdin_data="exact\n")
        self.assertEqual(result["returncode"], 0, result)
        self.assertEqual(self.env.execute("cat dir/note")["output"], "exact\n")

    def test_host_canary(self):
        with tempfile.NamedTemporaryFile() as f:
            f.write(b"only-on-the-host-canary")
            f.flush()
            result = self.env.execute(f"cat {f.name}")
            self.assertNotEqual(result["returncode"], 0)
            self.assertNotIn("only-on-the-host-canary", result["output"])

    def test_process_loss(self):
        self.env._transport.proc.kill()
        self.env._transport.proc.wait()
        self.assertEqual(self.env.execute("echo lost")["returncode"], 125)
        self.assertEqual(self.env.execute("echo again")["returncode"], 125)

    def test_cleanup(self):
        self.env.cleanup()
        self.env.cleanup()
        self.assertEqual(self.env.execute("echo closed")["returncode"], 125)


if __name__ == "__main__":
    unittest.main()
