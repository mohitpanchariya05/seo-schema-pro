import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from seo_schema_pro.cli import main


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class TestCLI(unittest.TestCase):
    def test_list(self):
        code, out, _ = run(["list"])
        self.assertEqual(code, 0)
        for name in ("Organization", "FAQPage", "Review"):
            self.assertIn(name, out)
        code, out, _ = run(["list", "--json"])
        self.assertEqual(len(json.loads(out)), 10)

    def test_generate_flags_and_html(self):
        code, out, _ = run(["generate", "--type", "Organization",
                            "--name", "Vector Insight Global",
                            "--url", "https://www.vectorinsightglobal.com"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["@type"], "Organization")
        code, out, _ = run(["generate", "--type", "Person", "--name", "Mohit",
                            "--html"])
        self.assertIn('type="application/ld+json"', out)

    def test_generate_invalid_fails_without_force(self):
        code, _, err = run(["generate", "--type", "WebSite", "--name", "X"])
        self.assertEqual(code, 1)
        self.assertIn("url", err)
        code, out, _ = run(["generate", "--type", "WebSite", "--name", "X",
                            "--force"])
        self.assertEqual(code, 0)

    def test_bulk_graph_and_validate_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "bulk.json"
            config.write_text(json.dumps({"schemas": [
                {"type": "Person", "fields": {"name": "Mohit Panchariya"}},
                {"type": "Organization", "fields": {"name": "VIG"}}]}))
            code, out, _ = run(["generate", "--bulk", "--graph",
                                "--input", str(config)])
            self.assertEqual(code, 0)
            self.assertEqual(len(json.loads(out)["@graph"]), 2)
            generated = Path(tmp) / "out.json"
            generated.write_text(out)
            code, out, _ = run(["validate", "--input", str(generated)])
            self.assertEqual((code, "VALID" in out), (0, True))

    def test_validate_invalid_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"@type": "Product", "name": "B"}))
            code, out, _ = run(["validate", "--input", str(bad), "--json"])
            self.assertEqual(code, 1)
            self.assertFalse(json.loads(out)["valid"])


if __name__ == "__main__":
    unittest.main()
