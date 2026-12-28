"""Shared helpers for scripts/docs-control/."""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import posixpath
import re
import sqlite3
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import urlparse

HTTP_DECORATORS = {
    "Get": "GET",
    "Post": "POST",
    "Put": "PUT",
    "Patch": "PATCH",
    "Delete": "DELETE",
    "Options": "OPTIONS",
    "Head": "HEAD",
}

EXCLUDED_DIRS = {
    ".git",
    ".github",
    ".claude",
    ".idea",
    "node_modules",
    "dist",
    "tmp",
    "var",
    "_archives",
    "private-docs",
}

INCLUDED_TOP_LEVEL = {
    "BareCount-Customer-Portal",
    "barecount-devhub",
    "bc-admin",
    "bc-ai",
    "bc-core",
    "bc-core-dashboard",
    "bc-core-runtime",
    "bc-pg-mcp",
    "bc-portal",
    "bc-qa",
    "bc-sdg",
    "bc-seed",
    "bc-website",
    "github-mcp",
    "platform-infra-stack",
    "Web-BareCount",
}

EXCLUDED_TOP_LEVEL = {
    "Archived",
    "bc-docs-safe-delete",
    "bc-docs-v3",
    "bc-docs-v4",
}

SKIP_DIRS = {
    ".angular",
    ".cache",
    ".git",
    ".gradle",
    ".hg",
    ".next",
    ".svn",
    ".turbo",
    ".venv",
    "__pycache__",
    "coverage",
    "data",
    "dist",
    "build",
    "logs",
    "node_modules",
    "out",
    "target",
    "tmp",
    "uploads",
    "venv",
}

SERVED_COPY_DIRS = {"private-docs"}

SKIP_EXTENSIONS = {
    ".7z",
    ".bin",
    ".bmp",
    ".class",
    ".dll",
    ".exe",
    ".gif",
    ".ico",
    ".jar",
    ".jpg",
    ".jpeg",
    ".lock",
    ".mp4",
    ".pdf",
    ".png",
    ".pyc",
    ".sqlite",
    ".zip",
}

MAX_FILE_BYTES = 1_000_000

CLASS_RE = re.compile(r"\bexport\s+class\s+([A-Za-z0-9_]+)")


def within(child: Path, parent: Path) -> bool:
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_commit(core_root: Path) -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(core_root), "rev-parse", "--short", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        return "unknown"


def markdown_escape(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def markdown_escape_pipes(value: object) -> str:
    return str(value).replace("|", "\\|")


def write_table(lines: list[str], headers: list[str], rows: list[tuple[object, ...]]) -> None:
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("|" + "|".join("---" for _ in headers) + "|")
    for row in rows:
        lines.append("| " + " | ".join(markdown_escape(value) for value in row) + " |")


def clip(value: str, limit: int = 220) -> str:
    value = " ".join(value.strip().split())
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


def class_identifier_from_text(text: str, target_type: str) -> str | None:
    matches = CLASS_RE.findall(text)
    if not matches:
        return None
    preferred_suffix = {
        "controller": "Controller",
        "service": "Service",
        "module": "Module",
    }.get(target_type)
    if preferred_suffix:
        for name in matches:
            if name.endswith(preferred_suffix):
                return name
    return matches[-1]


def finish_inventory_run(
    conn: sqlite3.Connection,
    run_id: int,
    status: str,
    summary: str | dict[str, object],
    error: str | None = None,
) -> None:
    summary_json = summary if isinstance(summary, str) else json.dumps(summary, sort_keys=True)
    conn.execute(
        """
        UPDATE inventory_runs
        SET completed_at = CURRENT_TIMESTAMP,
            status = ?,
            summary_json = ?,
            error_text = ?
        WHERE run_id = ?
        """,
        (status, summary_json, error, run_id),
    )


def latest_run_id(conn: sqlite3.Connection) -> int:
    row = conn.execute(
        "SELECT run_id FROM inventory_runs WHERE run_kind='source_inventory' AND status='completed' ORDER BY run_id DESC LIMIT 1"
    ).fetchone()
    if not row:
        raise SystemExit("no completed source inventory run found")
    return int(row[0])


def latest_audit_run(conn: sqlite3.Connection) -> int:
    row = conn.execute(
        "SELECT MAX(run_id) FROM inventory_runs WHERE tool_name = 'audit_target_docs.py'"
    ).fetchone()
    if row is None or row[0] is None:
        raise SystemExit("no audit_target_docs.py run found; run docs:audit first")
    return int(row[0])


def upsert_target_document_row(
    conn: sqlite3.Connection,
    canonical_path: str,
    title: str,
    document_kind: str,
    authority: str,
    lifecycle_status: str,
    reader_visibility: str,
    current_truth: int,
    source_doc_id: int | None,
    *,
    source_sha256: str | None = None,
    include_source_sha256: bool = False,
    update_source_fields: bool = False,
) -> None:
    columns = [
        "canonical_path",
        "title",
        "document_kind",
        "authority",
        "lifecycle_status",
        "reader_visibility",
        "current_truth",
        "source_doc_id",
    ]
    values: list[object] = [
        canonical_path,
        title,
        document_kind,
        authority,
        lifecycle_status,
        reader_visibility,
        current_truth,
        source_doc_id,
    ]
    if include_source_sha256:
        columns.append("source_sha256")
        values.append(source_sha256)
    updates = [
        "title = excluded.title",
        "document_kind = excluded.document_kind",
        "authority = excluded.authority",
        "lifecycle_status = excluded.lifecycle_status",
        "reader_visibility = excluded.reader_visibility",
        "current_truth = excluded.current_truth",
    ]
    if update_source_fields:
        updates.append("source_doc_id = excluded.source_doc_id")
        if include_source_sha256:
            updates.append("source_sha256 = excluded.source_sha256")
    updates.append("updated_at = CURRENT_TIMESTAMP")
    placeholders = ", ".join("?" for _ in columns)
    conn.execute(
        f"INSERT INTO target_documents({', '.join(columns)}) VALUES ({placeholders}) "
        f"ON CONFLICT(canonical_path) DO UPDATE SET {', '.join(updates)}",
        values,
    )


def parse_core_root_args(description: str | None, default_core_root: Path) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--core-root", type=Path, default=default_core_root)
    return parser.parse_args()


def resolve_core_root(core_root_arg: Path) -> Path:
    core_root = core_root_arg.resolve()
    if not core_root.exists():
        raise SystemExit(f"bc-core root not found: {core_root}")
    return core_root


def parse_apply_args(description: str | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--apply", action="store_true", help="write changes to Markdown files")
    return parser.parse_args()


def clean_link(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("<") and raw.endswith(">"):
        raw = raw[1:-1].strip()
    return raw


def split_fragment(target: str) -> tuple[str, str]:
    if "#" not in target:
        return target, ""
    path, fragment = target.split("#", 1)
    return path, "#" + fragment


def normalize_posix(path: str) -> str:
    normalized = posixpath.normpath(path.replace("\\", "/"))
    return "" if normalized == "." else normalized


def relative_link(from_canonical: str, to_canonical: str, fragment: str) -> str:
    from_parent = posixpath.dirname(from_canonical)
    rel = posixpath.relpath(to_canonical, from_parent or ".")
    return rel + fragment


def code_text(label: str, target: str) -> str:
    value = label.strip() or target.strip()
    if value.startswith("`") and value.endswith("`") and len(value) >= 2:
        value = value[1:-1]
    value = value.replace("`", "'")
    return f"`{value}`"


def is_external_or_special(target: str, include_data: bool = True) -> bool:
    parsed = urlparse(target)
    schemes = {"http", "https", "mailto", "tel", "mcp", "app"}
    if include_data:
        schemes.add("data")
    return parsed.scheme in schemes


def append_missing_files_section(
    lines: list[str],
    heading: str,
    missing_files: list[str],
    limit: int = 80,
) -> None:
    if not missing_files:
        return
    lines.extend(["", f"## {heading}", ""])
    for path in missing_files[:limit]:
        lines.append(f"- `{path}`")


def write_markdown_report(report_path: Path, lines: list[str]) -> None:
    """Write the report of an acting run. A dry run prints it and writes no file."""
    if _dry_depth[0]:
        print("\n".join(lines))
        return
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {report_path}")


# RL-56 (RUL-78c5f2): a dry run runs with no write capability.
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
_CHANGES = frozenset(("os.mkdir", "os.rmdir", "os.remove", "os.rename", "os.truncate", "os.chmod", "os.link",
                      "os.symlink", "os.system", "shutil.copyfile", "shutil.rmtree"))
_dry_depth = [0]
_hooked = [False]


class DryRunWrite(PermissionError):
    """A dry run tried to write."""


def _refuse_writes(event: str, args: tuple) -> None:
    if not _dry_depth[0]:
        return
    writes = (
        (event == "open" and bool((args[2] or 0) & _WRITE_FLAGS) and str(args[0]) != os.devnull)
        or (event == "sqlite3.connect" and "mode=ro" not in str(args[0]) and str(args[0]) != ":memory:")
        or (event == "subprocess.Popen" and not _is_git_read(args[1]))
        or event in _CHANGES
    )
    if writes:
        raise DryRunWrite(f"a dry run cannot write (RL-56): {event} {args[0] if args else ''}")


def _is_git_read(argv: object) -> bool:
    words = [str(a) for a in argv] if isinstance(argv, (list, tuple)) else []
    rest = words[3:] if words[1:2] == ["-C"] else words[1:]
    return words[:1] == ["git"] and rest[:1] in (["rev-parse"], ["log"], ["show"], ["ls-files"])


@contextlib.contextmanager
def dry_run(on: bool) -> Iterator[None]:
    """When `on`, refuse every file write, directory change, writable database and child command but a git read."""
    if not on:
        yield
        return
    if not _hooked[0]:
        sys.addaudithook(_refuse_writes)  # a hook cannot be removed: it does nothing outside this block
        _hooked[0] = True
    _dry_depth[0] += 1
    try:
        yield
    finally:
        _dry_depth[0] -= 1


def connect_db(path: Path) -> sqlite3.Connection:
    """The control database: read-only in a dry run."""
    if _dry_depth[0]:
        return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)
    return sqlite3.connect(path)


def reference_class(path: Path) -> str:
    parts = {part.lower() for part in path.parts}
    name = path.name.lower()
    if ".claude" in parts or name == "claude.md":
        return "claude_handoff_or_memory"
    if parts.intersection(SERVED_COPY_DIRS):
        return "served_docs_copy"
    if parts.intersection({"docs", "documentation", "reports"}):
        return "documentation_or_report"
    if path.suffix.lower() in {
        ".sql", ".ts", ".tsx", ".js", ".jsx", ".json", ".yaml", ".yml", ".toml", ".ps1", ".py", ".md",
    }:
        return "code_or_config"
    return "other"


def scan_roots(projects_root: Path) -> list[Path]:
    return [
        path
        for path in sorted(projects_root.iterdir(), key=lambda item: item.name.lower())
        if path.is_dir() and path.name in INCLUDED_TOP_LEVEL and path.name not in EXCLUDED_TOP_LEVEL
    ]


def walk_text_files(root: Path, skip_dirs: set[str] | frozenset[str] = SKIP_DIRS) -> Iterator[Path]:
    for current_root, dirs, files in os.walk(root):
        dirs[:] = [directory for directory in dirs if directory not in skip_dirs]
        for filename in files:
            path = Path(current_root) / filename
            if path.suffix.lower() in SKIP_EXTENSIONS:
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
            except OSError:
                continue
            yield path
