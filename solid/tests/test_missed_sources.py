import json
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "file_metrics.py"


class MissedSourcesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def scan(self, *args):
        output = subprocess.check_output(
            [sys.executable, "-B", str(SCRIPT), "--json", "--review", "--top", "0", *args],
            cwd=self.root, encoding="utf-8",
        )
        return json.loads(output)

    def names(self, filename, content):
        self.write(filename, content)
        row = self.scan(filename)["files"][0]
        self.assertIsNone(row["function_note"])
        return [f["name"] for f in row["functions"]]

    def test_packages_folders_are_scanned(self):
        self.write("packages/core/a.ts", "export const a = 1;\n")
        self.write("Packages/tool/T.cs", "class T {}\n")
        self.assertEqual(self.scan(".")["files_scanned"], 2)

    def test_git_reports_changed_files_it_skips(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        self.write("build/tool.py", "x = 1\n")
        self.write("build/readme.txt", "filtered by extension, not worth a note")
        report = self.scan("--git-changed")
        self.assertIn("build/tool.py", report["note"] or "")
        self.assertNotIn("readme.txt", report["note"] or "")
        explicit = self.scan("--git-changed", "build/tool.py")
        self.assertIsNone(explicit["note"])

    def test_vietnamese_names_and_division(self):
        cases = {
            "a.cs": "class A {\n  void Đổi() {\n  }\n}\n",
            "b.js": (
                "const đổi = (độ, phí) => {\n"
                "  return độ / 2 + phí / 4;\n"
                "};\n"
                "function Ước() {\n}\n"
            ),
            "c.gd": "func đi():\n\tpass\n",
            "d.go": "func Đọc() {\n}\n",
            "e.lua": "local function tính_điểm()\n  return 1\nend\n",
        }
        expected = {
            "a.cs": ["Đổi"],
            "b.js": ["đổi", "Ước"],
            "c.gd": ["đi"],
            "d.go": ["Đọc"],
            "e.lua": ["tính_điểm"],
        }
        for name, source in cases.items():
            with self.subTest(name=name):
                self.assertEqual(self.names(name, source), expected[name])

    def test_vietnamese_nfd_names(self):
        cases = {
            "nfd.cs": (
                "class A {\n  void Đổi() {\n  }\n  int ƯớcLượng() {\n    return 1;\n  }\n}\n",
                ["Đổi", "ƯớcLượng"],
            ),
            "nfd.js": (
                "const đổi = (độ, phí) => {\n  return độ / 2 + phí / 4;\n};\nfunction Ẩn() {\n}\n",
                ["đổi", "Ẩn"],
            ),
        }
        for name, (source, expected) in cases.items():
            nfd = unicodedata.normalize("NFD", source)
            self.assertNotEqual(nfd, source)
            with self.subTest(name=name):
                self.assertEqual(self.names(name, nfd), expected)

    def test_quotes_and_apostrophes_in_jsx_text(self):
        snippets = (
            "Don't",
            "rock 'n roll",
            "the users' list",
            'a 5" screen',
            '5" {ok ? "{" : "x"} 7"',
            "do's {ok ? '{' : 'x'} don'ts",
        )
        for text in snippets:
            with self.subTest(text=text):
                source = (
                    "function App() {\n"
                    "  return (\n"
                    "    <div>\n"
                    f"      {{ok && <p>{text}</p>}}\n"
                    "    </div>\n"
                    "  );\n"
                    "}\n"
                )
                self.assertEqual(self.names("app.jsx", source), ["App"])

    def test_real_js_strings_still_hide_braces(self):
        source = (
            "function f(a) {\n"
            "  const s = '{';\n"
            '  const t = "}";\n'
            "  const tpl = `${ok && \"Don't {\"}`;\n"
            "  return'{' + a['}'];\n"
            "}\n"
        )
        self.assertEqual(self.names("s.js", source), ["f"])


if __name__ == "__main__":
    unittest.main()
