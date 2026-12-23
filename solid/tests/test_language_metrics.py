import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "file_metrics.py"


class LanguageMetricsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def scan(self, *args):
        output = subprocess.check_output(
            [sys.executable, "-B", str(SCRIPT), "--json", "--review", "--top", "0", *args],
            cwd=self.root, encoding="utf-8",
        )
        return json.loads(output)

    def row(self, name, content, *extra_args):
        self.write(name, content)
        rows = self.scan(name, *extra_args)["files"]
        self.assertEqual(len(rows), 1)
        return rows[0]

    def spans(self, name, content, *extra_args):
        row = self.row(name, content, *extra_args)
        self.assertEqual(row["function_method"], "heuristic")
        self.assertIsNone(row["function_note"])
        return [(f["name"], f["line"], f["total"]) for f in row["functions"]]

    def test_java_methods_constructors_lambdas_and_control_blocks(self):
        source = (
            "package demo;\n"
            "public class OrderService {\n"
            "    private final String fake = \"void nope() { }\";\n"
            "    /* void commented() { } */\n"
            "    public OrderService(int cap) {\n"
            "        if (cap > 0) {\n"
            "            Runnable r = () -> {\n"
            "                System.out.println(cap);\n"
            "            };\n"
            "        }\n"
            "    }\n"
            "    public <T> T load(String id) throws Exception {\n"
            "        switch (id) {\n"
            "            case \"a\" -> {\n"
            "                return null;\n"
            "            }\n"
            "            default -> {\n"
            "                return null;\n"
            "            }\n"
            "        }\n"
            "    }\n"
            "}\n"
        )
        self.assertEqual(
            self.spans("OrderService.java", source),
            [("OrderService", 5, 7), ("r", 7, 3), ("load", 12, 10)],
        )

    def test_javascript_and_typescript_functions_arrows_and_strings(self):
        source = (
            "// comment\n"
            "export async function fetchItems(url: string): Promise<void> {\n"
            "  const rx = /function fake() { return 1; }/g;\n"
            "  const msg = `hello ${items.map(x => {\n"
            "    return x + 1;\n"
            "  })}`;\n"
            "}\n"
            "const handler = (req: Request, res: Response): void => {\n"
            "  if (req) {\n"
            "    res.send('{}');\n"
            "  }\n"
            "};\n"
            "class Store {\n"
            "  #load(id: number) {\n"
            "    return id;\n"
            "  }\n"
            "}\n"
        )
        self.assertEqual(
            self.spans("app.ts", source),
            [
                ("fetchItems", 2, 6),
                ("handler", 8, 5),
                ("#load", 14, 3),
            ],
        )

    def test_cpp_methods_raw_strings_preprocessor_and_lambdas(self):
        source = (
            "#define GUARD(x) if (x) { return; }\n"
            "namespace core {\n"
            "class Parser {\n"
            "public:\n"
            "    ~Parser() {\n"
            "        auto raw = R\"(void fake() {\n"
            "        })\";\n"
            "    }\n"
            "};\n"
            "int Parser::parse(const char* s) {\n"
            "    auto fn = [&](int v) -> int {\n"
            "        return v + 1;\n"
            "    };\n"
            "    return fn(1);\n"
            "}\n"
            "}\n"
        )
        self.assertEqual(
            self.spans("parser.cpp", source),
            [("~Parser", 5, 4), ("Parser::parse", 10, 6), ("fn", 11, 3)],
        )

    def test_csharp_methods_verbatim_strings_and_lambdas(self):
        source = (
            "public class Billing {\n"
            "    public async Task<int> ComputeAsync(int x) {\n"
            "        var s = @\"void Fake() {\n"
            "        }\";\n"
            "        Func<int, int> step = (n) => {\n"
            "            return n * 2;\n"
            "        };\n"
            "        using (var d = Open()) {\n"
            "            return step(x);\n"
            "        }\n"
            "    }\n"
            "}\n"
        )
        self.assertEqual(
            self.spans("Billing.cs", source),
            [("ComputeAsync", 2, 10), ("step", 5, 3)],
        )

    def test_go_rust_kotlin_and_php_keyword_functions(self):
        go_src = (
            "package main\n"
            "func (s *Server) Start(\n"
            "    port int,\n"
            ") error {\n"
            "    raw := `func fake() {\n"
            "    }`\n"
            "    return nil\n"
            "}\n"
        )
        self.assertEqual(self.spans("server.go", go_src), [("Start", 2, 7)])

        rust_src = (
            "pub fn run<'a>(input: &'a str) -> Result<(), Error> {\n"
            "    let s = r#\"fn fake() { }\"#;\n"
            "    let step = |x: i32| {\n"
            "        x + 1\n"
            "    };\n"
            "    Ok(())\n"
            "}\n"
        )
        self.assertEqual(
            self.spans("lib.rs", rust_src),
            [("run", 1, 7), ("step", 3, 3)],
        )

        kt_src = (
            "class Repo {\n"
            "    suspend fun String.fetch(limit: Int): List<String> {\n"
            "        return emptyList()\n"
            "    }\n"
            "}\n"
        )
        self.assertEqual(self.spans("Repo.kt", kt_src), [("fetch", 2, 3)])

        php_src = (
            "<div>not php function fake() {}</div>\n"
            "<?php\n"
            "function load_user($id) {\n"
            "    return $id;\n"
            "}\n"
            "?>\n"
        )
        self.assertEqual(self.spans("view.php", php_src), [("load_user", 3, 3)])

    def test_ruby_lua_and_gdscript_spans(self):
        rb_src = (
            "class Worker\n"
            "  def perform(item)\n"
            "    if item\n"
            "      puts item\n"
            "    end\n"
            "  rescue StandardError\n"
            "    nil\n"
            "  end\n"
            "end\n"
        )
        self.assertEqual(self.spans("worker.rb", rb_src), [("perform", 2, 7)])

        lua_src = (
            "--[[\n"
            "function ignored()\n"
            "end\n"
            "]]\n"
            "local function tick(dt)\n"
            "  if dt > 0 then\n"
            "    step(dt)\n"
            "  end\n"
            "end\n"
        )
        self.assertEqual(self.spans("game.lua", lua_src), [("tick", 5, 5)])

        gd_src = (
            "extends Node\n\n"
            "func _ready(\n"
            "    arg: int\n"
            ") -> void:\n"
            "    var x := arg + 1\n"
            "    print(x)\n\n"
            "static func helper():\n"
            "    return 1\n"
        )
        self.assertEqual(
            self.spans("player.gd", gd_src),
            [("_ready", 3, 5), ("helper", 9, 2)],
        )

    def test_html_and_vue_measure_embedded_script_only(self):
        html_src = (
            "<!doctype html>\n"
            "<!-- comment -->\n"
            "<div onclick=\"notAFunctionBlock\">function text() {}</div>\n"
            "<script>\n"
            "  function initApp() {\n"
            "    const ok = true;\n"
            "    return ok;\n"
            "  }\n"
            "</script>\n"
        )
        row = self.row("index.html", html_src)
        self.assertEqual((row["total"], row["code"]), (9, 8))
        self.assertEqual(row["function_method"], "heuristic")
        self.assertEqual(
            [(f["name"], f["line"], f["total"]) for f in row["functions"]],
            [("initApp", 5, 4)],
        )

        vue_src = (
            "<template>\n"
            "  <button>Click</button>\n"
            "</template>\n"
            "<script setup lang=\"ts\">\n"
            "function save() {\n"
            "  return 1;\n"
            "}\n"
            "</script>\n"
        )
        self.assertEqual(self.spans("Form.vue", vue_src), [("save", 5, 3)])

    def test_css_and_data_formats_report_code_lines_and_no_functions(self):
        cases = [
            ("site.css", "/* header */\n.btn {\n  color: red;\n}\n", (), 4, 3),
            ("config.json", "{\n  \"a\": 1,\n  \"b\": \"// not comment\"\n}\n", ("--include-all",), 4, 4),
            ("data.csv", "id,name\n1,Alice\n\n2,Bob\n", ("--include-all",), 4, 3),
            ("app.ini", "; comment\n# comment\n[db]\nhost = localhost ; inline\n", ("--include-all",), 4, 2),
            (".env.local", "# secret\nAPI_KEY=abc#123\n\nPORT=8080\n", ("--include-all",), 4, 2),
            ("map.tmx", "<!-- tiled -->\n<map version=\"1.10\">\n  <layer id=\"1\"/>\n</map>\n",
             ("--ext", "tmx"), 4, 3),
            ("Makefile", "# build\nall:\n\techo ok\n", ("--include-all",), 3, 2),
        ]
        for name, content, flags, total, code in cases:
            with self.subTest(name=name):
                row = self.row(name, content, *flags)
                self.assertEqual((row["total"], row["code"]), (total, code))
                self.assertEqual(row["functions"], [])
                self.assertEqual(row["function_method"], "none")
                self.assertIsNone(row["function_note"])

    def test_unbalanced_braces_keep_valid_spans_and_set_note(self):
        source = (
            "int ok() {\n"
            "    return 1;\n"
            "}\n"
            "int broken() {\n"
            "    return 2;\n"
        )
        row = self.row("partial.c", source)
        self.assertEqual(row["function_method"], "heuristic")
        self.assertIn("Unbalanced", row["function_note"])
        self.assertEqual([f["name"] for f in row["functions"]], ["ok"])


if __name__ == "__main__":
    unittest.main()
