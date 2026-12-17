import hashlib
import os
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


class EntryTest(unittest.TestCase):
    def run_main(self, out):
        env = dict(os.environ, ENTRY_OUTPUT=out)
        return subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                              env=env, capture_output=True, text=True, timeout=30)

    def test_writes_valid_png_within_gate(self):
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "nested", "entry.png")
            r = self.run_main(out)
            self.assertEqual(r.returncode, 0, r.stderr)
            data = open(out, "rb").read()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            w, h = struct.unpack(">II", data[16:24])
            self.assertLessEqual(w, 1024)
            self.assertLessEqual(h, 1024)
            self.assertLessEqual(len(data), 1024 * 1024)

    def test_deterministic_and_matches_shipped_asset(self):
        with tempfile.TemporaryDirectory() as td:
            a, b = os.path.join(td, "a.png"), os.path.join(td, "b.png")
            self.assertEqual(self.run_main(a).returncode, 0)
            self.assertEqual(self.run_main(b).returncode, 0)
            da, db = open(a, "rb").read(), open(b, "rb").read()
            self.assertEqual(hashlib.sha256(da).hexdigest(),
                             hashlib.sha256(db).hexdigest())
            shipped = open(os.path.join(HERE, "entry.png"), "rb").read()
            self.assertEqual(da, shipped)

    def test_no_network_or_third_party_imports(self):
        src = open(os.path.join(HERE, "main.py")).read()
        for bad in ("socket", "urllib", "requests", "PIL", "subprocess", "eval(", "exec("):
            self.assertNotIn(bad, src)


if __name__ == "__main__":
    unittest.main()
