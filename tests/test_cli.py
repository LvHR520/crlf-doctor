import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from crlf_doctor import cli  # noqa: E402

LF = b"a\nb\nc\n"
CRLF = b"a\r\nb\r\nc\r\n"
MIXED = b"a\r\nb\nc\n"


class CrlfDoctorTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, data):
        p = self.dir / name
        p.write_bytes(data)
        return p

    def run_cli(self, *argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(list(argv))
        return code, buf.getvalue()

    # --- analyze ---
    def test_lf_only(self):
        p = self.write("a.vbs", LF)
        self.assertEqual(cli.analyze(p), (cli.LF_ONLY, 0, 3))

    def test_crlf_is_ok(self):
        p = self.write("a.ps1", CRLF)
        self.assertEqual(cli.analyze(p), (cli.OK, 3, 0))

    def test_mixed(self):
        p = self.write("a.bat", MIXED)
        status, crlf, bare = cli.analyze(p)
        self.assertEqual(status, cli.MIXED)
        self.assertEqual((crlf, bare), (1, 2))

    def test_binary_is_skipped(self):
        p = self.write("a.vbs", b"\x00\x01\x02")
        self.assertEqual(cli.analyze(p)[0], cli.SKIPPED)

    # --- check ---
    def test_check_fails_on_broken(self):
        self.write("a.vbs", LF)
        code, out = self.run_cli("check", str(self.dir))
        self.assertEqual(code, 1)
        self.assertIn("FAIL", out)

    def test_check_passes_on_clean(self):
        self.write("a.vbs", CRLF)
        code, out = self.run_cli("check", str(self.dir))
        self.assertEqual(code, 0)
        self.assertIn("all good", out)

    def test_check_ignores_other_extensions(self):
        self.write("a.md", LF)
        code, _ = self.run_cli("check", str(self.dir))
        self.assertEqual(code, 0)

    # --- fix ---
    def test_fix_rewrites_file(self):
        p = self.write("a.vbs", LF)
        code, out = self.run_cli("fix", str(self.dir))
        self.assertEqual(code, 0)
        self.assertEqual(p.read_bytes(), CRLF)
        self.assertIn("fixed", out)

    def test_fix_is_idempotent(self):
        p = self.write("a.vbs", CRLF)
        code, _ = self.run_cli("fix", str(self.dir))
        self.assertEqual(code, 0)
        self.assertEqual(p.read_bytes(), CRLF)

    # --- 参数处理 ---
    def test_missing_path_exits_2(self):
        code, _ = self.run_cli("check", str(self.dir / "nope"))
        self.assertEqual(code, 2)

    def test_custom_extension(self):
        self.write("a.txt", LF)
        code, _ = self.run_cli("check", str(self.dir), "--ext", ".txt")
        self.assertEqual(code, 1)

    def test_no_command_returns_2(self):
        code, _ = self.run_cli()
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()