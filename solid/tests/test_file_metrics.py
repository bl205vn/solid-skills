import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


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

    def scan(self, *args, cwd=None, env=None):
        output = subprocess.check_output(
            [sys.executable, "-B", str(SCRIPT), "--json", *args],
            cwd=cwd or self.root, env=env, encoding="utf-8",
        )
        return json.loads(output)

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, stdout=subprocess.DEVNULL)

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

    def test_file_review_uses_total_including_blanks_and_comments(self):
        levels = {399: "normal", 400: "warning", 799: "warning", 800: "strict"}
        for size in levels:
            self.write(f"{size}.py", "# header\n" + "\n" * (size - 2) + "pass")
        rows = self.scan("--review", "--top", "0")["files"]
        self.assertEqual({r["total"]: r["file_review"] for r in rows}, levels)
        for row in rows:
            self.assertEqual(row["code"], 1)
            self.assertEqual(row["functions"], [])
            self.assertIsNone(row["function_note"])

    def test_function_review_boundaries_and_text_output(self):
        levels = {59: "normal", 60: "warning", 119: "warning", 120: "strict"}
        source = ""
        expected = []
        for size, level in levels.items():
            name = f"process_{size}"
            expected.append(dict(name=name, line=source.count("\n") + 1, total=size, review=level))
            source += f"def {name}():\n" + "    pass\n" * (size - 1) + "\n"
        self.write("sample.py", source)
        self.assertEqual(self.scan("--review")["files"][0]["functions"], expected)
        table = subprocess.check_output([sys.executable, "-B", str(SCRIPT), "--review"],
                                        cwd=self.root, encoding="utf-8")
        self.assertIn("process_120", table)
        self.assertIn("strict", table.lower())
        self.assertIn("warning", table.lower())

    def test_decorated_async_method_and_nested_function(self):
        source = ("class Client:\r\n    @staticmethod\r\n    async def load():\r\n"
                  "        def read():\r\n            return 0\r\n\r\n        return read()")
        (self.root / "client.py").write_bytes(source.encode("utf-8-sig"))
        row = self.scan("--review")["files"][0]
        self.assertEqual(row["total"], 7)
        self.assertEqual(row["functions"], [
            dict(name="load", line=3, total=5, review="normal"),
            dict(name="read", line=4, total=2, review="normal"),
        ])

    def test_unsupported_language_and_invalid_python_keep_file_metrics(self):
        self.write("broken.py", "def unfinished(\n")
        self.write("query.sql", "SELECT 1;\n")
        rows = self.scan("--review")["files"]
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(row["total"], 1)
            self.assertIsNone(row["functions"])
            self.assertIsNone(row["function_method"])
            self.assertTrue(row["function_note"])

    def test_explicit_skipped_path_is_reported_alongside_valid_file(self):
        self.write("valid.py", "pass")
        self.write("filtered.txt", "text")
        (self.root / "binary.py").write_bytes(b"\x00")
        for name in ("missing.py", "filtered.txt", "binary.py"):
            with self.subTest(name=name):
                report = self.scan("valid.py", name)
                self.assertEqual([r["file"] for r in report["files"]], ["valid.py"])
                self.assertIn(name, report["note"] or "")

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
        env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(self.root.parent))
        report = self.scan("--git-changed", env=env)
        self.assertEqual(report["files_scanned"], 0)
        self.assertTrue(report["note"])

    def test_directory_and_git_exclude_the_same_files(self):
        self.git("init", "-q")
        self.write("src/generated.py", "pass")
        self.write("src/omit.py", "pass")
        self.write("src/keep.py", "pass")
        for mode in (".", "--git-changed"):
            with self.subTest(mode=mode):
                args = ["--exclude", "generated.py,src/omit.py", mode]
                rows = self.scan(*args)["files"]
                self.assertEqual([r["file"] for r in rows], ["src/keep.py"])
                self.assertEqual(self.scan(*args, "src/omit.py")["files_scanned"], 2)

    def test_git_uses_working_copy_and_merges_explicit_paths(self):
        self.git("init", "-q")
        self.write(".gitignore", "ignored.py\n")
        self.write("ignored.py", "pass")
        self.write("staged.py", "a = 1\n")
        self.write("both.py", "b = 1\n")
        self.git("add", "staged.py", "both.py")
        self.write("both.py", "b = 2\nc = 3\n")
        self.write("skip/test.py", "pass")
        self.write("other.js", "run()")
        args = ["--git-changed", "--exclude", "skip", "--ext", "py", "--top", "0"]
        report = self.scan(*args, "both.py")
        self.assertEqual(report["files_scanned"], 2)
        self.assertEqual({r["file"]: r["total"] for r in report["files"]},
                         {"both.py": 2, "staged.py": 1})
        self.assertEqual(self.scan(*args, "ignored.py")["files_scanned"], 3)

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
                self.assertIn("build/skip.py", report["note"] or "")
                self.assertEqual({(cwd / f["file"]).resolve() for f in report["files"]}, expected)


if __name__ == "__main__":
    unittest.main()
