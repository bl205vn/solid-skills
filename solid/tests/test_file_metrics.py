import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "file_metrics.py"


class MetricsCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def scan(self, *args, cwd=None):
        output = subprocess.check_output(
            [sys.executable, "-B", str(SCRIPT), "--json", *args],
            cwd=cwd or self.root, encoding="utf-8",
        )
        return json.loads(output)

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def test_counts_and_filters(self):
        self.write("demo.py", "# comment\nif ready:\n    send()\n\n")
        self.write("lib.js", "/* comment */\nsend(\n        value\n);\n")
        self.write("build/generated.py", "generated")
        self.write("node_modules/ignored.py", "ignored")
        self.write("notes.txt", "notes")
        (self.root / "binary.js").write_bytes(b"\x00binary")
        report = self.scan(".", "demo.py", "--top", "1")
        self.assertEqual((report["files_scanned"], report["files_shown"]), (2, 1))
        self.assertEqual((report["total_code_lines"], report["total_lines"]), (5, 8))
        self.assertEqual(report["files"][0],
                         dict(file="lib.js", code=3, total=4, blank=0, max_indent=4))
        self.assertEqual(self.scan("--ext", "py")["files"],
                         [dict(file="demo.py", code=2, total=4, blank=1, max_indent=1)])
        self.assertEqual(self.scan("--include-all")["files_scanned"], 3)

    def test_project_specific_folders_are_opt_in_exclusions(self):
        folders = ["Stardew_decompilers", "graphify-out", "doc/source_code"]
        for folder in folders:
            self.write(folder + "/sample.py", "pass")
        self.assertEqual(self.scan(".")["files_scanned"], 3)
        self.assertEqual(self.scan("--exclude", ",".join(folders), ".")["files_scanned"], 0)

    def test_indent_is_formatting(self):
        self.write("nested.js", "if (a) { if (b) { if (c) { go(); } } }")
        self.assertEqual(self.scan(".")["files"][0]["max_indent"], 0)

    def test_custom_exclusions_and_table(self):
        self.write("keep/keep.py", "pass\n")
        self.write("skip/item.py", "pass\n")
        self.write("lib/generated/skip.py", "pass\n")
        self.write("lib/keep.py", "pass\n")
        args = ["--exclude", "skip,lib/generated", "."]
        report = self.scan(*args)
        self.assertEqual({row["file"] for row in report["files"]},
                         {"keep/keep.py", "lib/keep.py"})
        table = subprocess.check_output([sys.executable, "-B", str(SCRIPT), *args],
                                        cwd=self.root, encoding="utf-8")
        self.assertIn("2 files scanned", table)
        self.assertIn("MaxIndent", table)

    def test_git_unavailable_for_directory(self):
        # Stop Git from discovering a parent checkout when TMPDIR is inside one.
        with patch.dict(os.environ, GIT_CEILING_DIRECTORIES=str(self.root.parent)):
            report = self.scan("--git-changed")
        self.assertEqual(report["files_scanned"], 0)
        self.assertTrue(report["note"])

    def test_git_changed_paths(self):
        self.git("init", "-q")
        self.git("config", "core.quotePath", "true")
        self.write("src/old.py", "old = 1\n")
        self.write("src/tracked.py", "x = 1\n")
        gone = self.write("gone.py", "gone\n")
        self.write("steady.py", "steady\n")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
        self.assertEqual(self.scan("--git-changed")["files_scanned"], 0)
        self.git("mv", "src/old.py", "src/đã đổi.py")
        self.write("src/tracked.py", "x = 2\n")
        self.write("tệp mới.py", "new = True\n")
        self.write("build/skip.py", "skip\n")
        gone.unlink()
        expected = {self.root / p for p in ("src/đã đổi.py", "src/tracked.py", "tệp mới.py")}
        for cwd in (self.root, self.root / "src"):
            with self.subTest(cwd=cwd):
                report = self.scan("--git-changed", "--top", "0", cwd=cwd)
                self.assertIsNone(report["note"])
                self.assertEqual({(cwd / f["file"]).resolve() for f in report["files"]}, expected)


if __name__ == "__main__":
    unittest.main()
