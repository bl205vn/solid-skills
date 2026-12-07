#!/usr/bin/env python3
"""Report source size, indentation and optional review signals. Size never fails a run."""

from __future__ import annotations

import argparse
import ast
import json
import math
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_EXTENSIONS = {
    ".cs", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".py", ".go", ".rs", ".java", ".kt", ".cpp", ".cc", ".c", ".h", ".hpp",
    ".php", ".rb", ".swift", ".dart", ".lua", ".gd", ".sh", ".ps1", ".sql",
    ".vue", ".svelte",
}

DEFAULT_EXCLUDES = {
    ".git", "bin", "obj", "node_modules", ".venv", "venv", "__pycache__",
    "dist", "build", "out", "target", ".vs", ".idea", ".vscode", ".tools",
    ".next", ".nuxt", "coverage", "vendor", "packages",
}

TWO_SPACE_EXTENSIONS = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".rb", ".dart", ".lua", ".vue", ".svelte",
}

HASH_COMMENT_EXTENSIONS = {".py", ".sh", ".ps1", ".rb", ".gd"}
DASH_COMMENT_EXTENSIONS = {".lua", ".sql"}


def configure_utf8_stdio() -> None:
    """Ensure UTF-8 stdout/stderr on Windows consoles."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="replace")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Report advisory line and indentation metrics for source files."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        help="Files or directories to inspect (defaults to '.' when --git-changed is omitted).",
    )
    parser.add_argument(
        "--git-changed",
        action="store_true",
        help="Inspect working copies of staged, unstaged and untracked files in this repo.",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=30,
        help="Show top N longest files by code lines (0 = show all). Default: 30.",
    )
    parser.add_argument(
        "--ext",
        default="",
        help="Comma-separated extensions to include (e.g. '.cs,.py'). Overrides default list.",
    )
    parser.add_argument(
        "--exclude",
        default="",
        help="Extra file/directory names or root-relative paths to exclude, comma-separated.",
    )
    parser.add_argument(
        "--include-all",
        action="store_true",
        help="Scan all non-binary files regardless of extension.",
    )
    parser.add_argument(
        "--review",
        action="store_true",
        help="Flag file sizes (400/800 lines) and list Python function spans (60/120 lines).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON output instead of a human-readable table.",
    )
    return parser.parse_args(argv)


def build_extension_filter(ext_arg: str, include_all: bool) -> set[str] | None:
    if include_all:
        return None
    if not ext_arg.strip():
        return set(DEFAULT_EXTENSIONS)
    parsed: set[str] = set()
    for token in ext_arg.split(","):
        cleaned = token.strip().lower()
        if cleaned:
            parsed.add(cleaned if cleaned.startswith(".") else f".{cleaned}")
    return parsed or set(DEFAULT_EXTENSIONS)


def build_exclude_sets(extra_exclude: str) -> tuple[set[str], set[str]]:
    names: set[str] = set()
    subpaths: set[str] = set()
    items = list(DEFAULT_EXCLUDES)
    if extra_exclude.strip():
        items.extend(part.strip() for part in extra_exclude.split(",") if part.strip())
    for item in items:
        normalized = item.replace("\\", "/").strip("/")
        if "/" in normalized:
            subpaths.add(normalized.lower())
        elif normalized:
            names.add(normalized.lower())
    return names, subpaths


def is_excluded_relpath(rel_posix: str, exclude_names: set[str], exclude_subpaths: set[str]) -> bool:
    if not rel_posix or rel_posix == ".":
        return False
    lowered = rel_posix.lower()
    parts = [p for p in lowered.split("/") if p]
    if any(part in exclude_names for part in parts):
        return True
    return any(lowered == sub or lowered.startswith(f"{sub}/") for sub in exclude_subpaths)


def discover_git_changed(exclude_names: set[str], exclude_subpaths: set[str]) -> tuple[list[Path], str | None]:
    try:
        root_output = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], stderr=subprocess.PIPE
        )
        root = Path(os.fsdecode(root_output.rstrip(b"\r\n")))
        status_output = subprocess.check_output(
            ["git", "--no-optional-locks", "status", "--porcelain=v1", "-z", "-uall"],
            cwd=root, stderr=subprocess.PIPE,
        )
    except subprocess.CalledProcessError as exc:
        return [], exc.stderr.decode("utf-8", errors="replace").strip() or "Git status unavailable."
    except OSError as exc:
        return [], f"Git unavailable: {exc}"

    files: list[Path] = []
    records = iter(status_output.split(b"\0"))
    for record in records:
        if not record:
            continue
        status = record[:2]
        if b"R" in status or b"C" in status:
            next(records)  # With -z Git puts the destination first, then the old name.
        rel = os.fsdecode(record[3:])
        if is_excluded_relpath(rel, exclude_names, exclude_subpaths):
            continue
        candidate = Path(os.path.relpath(root / rel))
        if candidate.is_file():
            files.append(candidate)
    return files, None


def collect_target_files(
    targets: list[str],
    allowed_exts: set[str] | None,
    exclude_names: set[str],
    exclude_subpaths: set[str],
    notes: list[str],
) -> list[Path]:
    collected: list[Path] = []

    for raw in targets:
        target = Path(raw)
        if not target.exists():
            notes.append(f"Missing or inaccessible: {raw}")
            continue
        if target.is_file():
            if is_supported_extension(target, allowed_exts):
                collected.append(target)
            else:
                notes.append(f"Extension filtered: {raw}")
            continue

        for dirpath, dirnames, filenames in os.walk(target, onerror=lambda e: notes.append(str(e))):
            current = Path(dirpath)
            rel_dir = current.relative_to(target).as_posix()
            # Prune excluded subdirectories beneath the explicit scan root.
            kept_dirs: list[str] = []
            for dname in dirnames:
                sub_rel = dname if rel_dir == "." else f"{rel_dir}/{dname}"
                if not is_excluded_relpath(sub_rel, exclude_names, exclude_subpaths):
                    kept_dirs.append(dname)
            dirnames[:] = kept_dirs

            for fname in filenames:
                fpath = current / fname
                if not is_supported_extension(fpath, allowed_exts):
                    continue
                rel = fpath.relative_to(target).as_posix()
                if not is_excluded_relpath(rel, exclude_names, exclude_subpaths):
                    collected.append(fpath)
    return collected


def is_supported_extension(path: Path, allowed_exts: set[str] | None) -> bool:
    return allowed_exts is None or path.suffix.lower() in allowed_exts


def review_level(total: int, warning: int, strict: int) -> str:
    if total >= strict:
        return "strict"
    return "warning" if total >= warning else "normal"


def function_spans(path: Path, source: bytes) -> tuple[list[dict] | None, str | None]:
    if path.suffix.lower() != ".py":
        return None, "Only .py function spans are supported."
    try:
        tree = ast.parse(source, filename=str(path))
    except (SyntaxError, ValueError, RecursionError) as exc:
        return None, f"Cannot parse Python: {exc}"

    functions = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            total = node.end_lineno - node.lineno + 1
            functions.append({
                "name": node.name,
                "line": node.lineno,
                "total": total,
                "review": review_level(total, 60, 120),
            })
    return sorted(functions, key=lambda f: f["line"]), None


def compute_indent_level(line: str, ext: str) -> int:
    leading_spaces = 0
    tabs = 0
    for ch in line:
        if ch == " ":
            leading_spaces += 1
        elif ch == "\t":
            tabs += 1
        else:
            break
    width = 2 if ext in TWO_SPACE_EXTENSIONS else 4
    return tabs + (math.ceil(leading_spaces / width) if leading_spaces else 0)


def estimated_code_lines(lines: list[str], ext: str):
    """Skip blanks and common full-line comments without parsing string literals."""
    in_block_comment = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if ext in HASH_COMMENT_EXTENSIONS:
            if stripped.startswith("#"):
                continue
        elif ext in DASH_COMMENT_EXTENSIONS:
            if stripped.startswith("--"):
                continue
        else:
            if in_block_comment or stripped.startswith("/*"):
                end = stripped.find("*/", 0 if in_block_comment else 2)
                in_block_comment = end == -1
                if in_block_comment:
                    continue
                stripped = stripped[end + 2:].strip()
            if not stripped or stripped.startswith("//"):
                continue
        yield line


def analyze_file(path: Path, review: bool = False) -> dict:
    with path.open("rb") as handle:
        start = handle.read(4096)
        if b"\x00" in start:
            raise ValueError("NUL in first 4096 bytes")
        source = start + handle.read()

    text = source.decode("utf-8-sig", errors="replace")
    # Count physical CR, CRLF and LF lines, including a final unterminated line.
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines[-1] == "":
        lines.pop()
    ext = path.suffix.lower()
    code = max_indent = 0
    for line in estimated_code_lines(lines, ext):
        code += 1
        max_indent = max(max_indent, compute_indent_level(line, ext))

    row = {
        "file": path.as_posix(),
        "code": code,
        "total": len(lines),
        "blank": sum(not line.strip() for line in lines),
        "max_indent": max_indent,
    }
    if review:
        row["file_review"] = review_level(len(lines), 400, 800)
        row["functions"], row["function_note"] = function_spans(path, source)
    return row


def render_table(rows: list[dict[str, object]], shown: list[dict[str, object]], note: str | None) -> None:
    if note:
        print(f"Note: {note}")
    if not rows:
        print("No matching source files found.")
        return

    print(f"{'Code':>6}  {'Total':>6}  {'Blank':>6}  {'MaxIndent':>9}  File")
    print(f"{'-' * 6}  {'-' * 6}  {'-' * 6}  {'-' * 9}  {'-' * 40}")
    for row in shown:
        print(
            f"{row['code']:>6}  {row['total']:>6}  {row['blank']:>6}  "
            f"{row['max_indent']:>9}  {row['file']}"
        )
        if "file_review" in row:
            print(f"  File review: {row['file_review']}")
            if row["function_note"]:
                print(f"  {row['function_note']}")
            for func in row["functions"] or []:
                print(f"  L{func['line']} {func['name']}  {func['total']} lines  {func['review']}")

    total_code = sum(int(r["code"]) for r in rows)
    total_lines = sum(int(r["total"]) for r in rows)
    print(
        f"\nSummary: {len(rows)} files scanned "
        f"(showing {len(shown)}), {total_code} code lines, {total_lines} total lines."
    )
    print(
        "Advisory: Neutral metrics only — evaluate SRP and cohesion before deciding whether to split a file."
    )


def main(argv: list[str] | None = None) -> int:
    configure_utf8_stdio()
    args = parse_args(argv)
    allowed_exts = build_extension_filter(args.ext, args.include_all)
    exclude_names, exclude_subpaths = build_exclude_sets(args.exclude)

    notes: list[str] = []
    candidate_files: list[Path] = []
    if args.git_changed:
        git_files, git_note = discover_git_changed(exclude_names, exclude_subpaths)
        if git_note:
            notes.append(git_note)
        candidate_files.extend(f for f in git_files if is_supported_extension(f, allowed_exts))

    if args.paths or not args.git_changed:
        candidate_files.extend(collect_target_files(
            args.paths or ["."], allowed_exts, exclude_names, exclude_subpaths, notes
        ))

    rows = []
    seen: set[Path] = set()
    for path in candidate_files:
        try:
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                rows.append(analyze_file(path, args.review))
        except (OSError, ValueError) as exc:
            notes.append(f"Skipped {path}: {exc}")
    note = "\n".join(notes) or None
    rows.sort(key=lambda r: (int(r["code"]), int(r["total"]), str(r["file"])), reverse=True)
    shown = rows if args.top <= 0 else rows[: args.top]

    if args.json:
        payload = {
            "files_scanned": len(rows),
            "files_shown": len(shown),
            "total_code_lines": sum(int(r["code"]) for r in rows),
            "total_lines": sum(int(r["total"]) for r in rows),
            "note": note,
            "files": shown,
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        render_table(rows, shown, note)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
