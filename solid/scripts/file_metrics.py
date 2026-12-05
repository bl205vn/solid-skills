#!/usr/bin/env python3
"""Neutral multi-language file size and complexity metrics helper for the solid skill.

Metric values never cause a failing exit. Reports Code, Total, Blank and MaxIndent
so the agent or developer can judge SRP/cohesion instead of enforcing rigid line limits.
"""

from __future__ import annotations

import argparse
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
    "Stardew_decompilers", "graphify-out", "doc/source_code",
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
        help="Inspect modified/untracked files from 'git status --porcelain'.",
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
        help="Comma-separated extra directory names or relative subpaths to exclude.",
    )
    parser.add_argument(
        "--include-all",
        action="store_true",
        help="Scan all non-binary files regardless of extension.",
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
) -> list[Path]:
    collected: list[Path] = []
    seen: set[Path] = set()

    for raw in targets:
        target = Path(raw)
        if not target.exists():
            continue
        if target.is_file():
            resolved = target.resolve()
            if resolved not in seen and is_supported_extension(target, allowed_exts):
                seen.add(resolved)
                collected.append(target)
            continue

        root_resolved = target.resolve()
        for dirpath, dirnames, filenames in os.walk(target):
            current = Path(dirpath)
            rel_dir = current.resolve().relative_to(root_resolved).as_posix()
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
                resolved = fpath.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    collected.append(fpath)
    return collected


def is_supported_extension(path: Path, allowed_exts: set[str] | None) -> bool:
    return allowed_exts is None or path.suffix.lower() in allowed_exts


def is_binary_file(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            chunk = handle.read(4096)
        return b"\x00" in chunk
    except OSError:
        return True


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


def analyze_file(path: Path) -> dict[str, object] | None:
    if is_binary_file(path):
        return None
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None

    lines = text.splitlines()
    ext = path.suffix.lower()
    use_hash = ext in HASH_COMMENT_EXTENSIONS
    use_dash = ext in DASH_COMMENT_EXTENSIONS
    use_c_style = not use_hash and not use_dash

    total = len(lines)
    blank = 0
    code = 0
    max_indent = 0
    in_block_comment = False

    for line in lines:
        stripped = line.strip()
        if not stripped:
            blank += 1
            continue

        if use_hash:
            if stripped.startswith("#"):
                continue
        elif use_dash:
            if stripped.startswith("--"):
                continue
        elif use_c_style:
            if in_block_comment:
                end_idx = stripped.find("*/")
                if end_idx == -1:
                    continue
                in_block_comment = False
                remainder = stripped[end_idx + 2:].strip()
                if not remainder or remainder.startswith("//"):
                    continue
            else:
                if stripped.startswith("//"):
                    continue
                if stripped.startswith("/*"):
                    end_idx = stripped.find("*/", 2)
                    if end_idx == -1:
                        in_block_comment = True
                        continue
                    remainder = stripped[end_idx + 2:].strip()
                    if not remainder or remainder.startswith("//"):
                        continue

        code += 1
        indent_level = compute_indent_level(line, ext)
        if indent_level > max_indent:
            max_indent = indent_level

    return {
        "file": path.as_posix(),
        "code": code,
        "total": total,
        "blank": blank,
        "max_indent": max_indent,
    }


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

    note: str | None = None
    candidate_files: list[Path] = []
    if args.git_changed:
        git_files, git_note = discover_git_changed(exclude_names, exclude_subpaths)
        note = git_note
        candidate_files.extend(f for f in git_files if is_supported_extension(f, allowed_exts))

    if args.paths:
        candidate_files.extend(collect_target_files(args.paths, allowed_exts, exclude_names, exclude_subpaths))
    elif not args.git_changed:
        candidate_files.extend(collect_target_files(["."], allowed_exts, exclude_names, exclude_subpaths))

    deduped: list[Path] = []
    seen: set[Path] = set()
    for p in candidate_files:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            deduped.append(p)

    rows = [m for p in deduped if (m := analyze_file(p)) is not None]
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
