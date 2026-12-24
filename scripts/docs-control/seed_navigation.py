#!/usr/bin/env python3
"""Write docs/NAVIGATION.md from the structure declared here and each document's frontmatter.

The structure below is the one place that says which documents a human reader
is shown, in which section, and which documents sit under another. A label is
the document's frontmatter title (its first heading when there is none). Inside
a list, documents are ordered by frontmatter `order`; a document without one
follows, in the sequence declared here.

  python scripts/docs-control/seed_navigation.py           write NAVIGATION.md
  python scripts/docs-control/seed_navigation.py --check   refuse (exit 1) when
      NAVIGATION.md differs from what would be written, when a declared document
      is missing, or when a document in a reader folder is neither declared here
      nor excluded here by name.

The file needs no database. Where the control database exists
(docs-control/docs-control.db, git-ignored), a write also seeds its
reader_nav_items table from the same structure.
"""
from __future__ import annotations

import os
import re
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Paths are env-overridable so a rescan/reseed can be proven in isolation
# (against a copy of docs-control.db) without mutating the live control DB or
# the committed NAVIGATION.md. Unset env → the canonical in-repo paths.
DOCS_ROOT = Path(os.environ.get("DOCS_CONTROL_DOCS_ROOT", ROOT / "docs"))
DB_PATH = Path(os.environ.get("DOCS_CONTROL_DB", ROOT / "docs-control" / "docs-control.db"))
NAV_DOC_PATH = Path(os.environ.get("DOCS_CONTROL_NAV_DOC", DOCS_ROOT / "NAVIGATION.md"))
REPORT_PATH = Path(os.environ.get("DOCS_CONTROL_NAV_REPORT", ROOT / "docs-control" / "reports" / "navigation-report.md"))

# An entry is a path relative to docs/, or (path, [paths shown under it]).
Entry = "str | tuple[str, list[str]]"

PRIMARY_SECTIONS: list[tuple[str, str, list]] = [
    (
        "overview",
        "Overview",
        [
            "overview/platform-overview.md",
            "overview/structural-differentiators.md",
            "overview/audited-metrics-differentiator.md",
            "overview/platform-db-foundation.md",
            "overview/platform-readiness.md",
        ],
    ),
    (
        "foundation",
        "Foundation",
        [
            "foundation/foundation-overview.md",
            "foundation/the-problem.md",
            "foundation/the-solution.md",
            "foundation/the-invariants.md",
            "foundation/the-object-model.md",
            "foundation/the-contract-grammar.md",
            "foundation/the-evaluation-boundaries.md",
            "foundation/the-authority-model.md",
            "foundation/the-dual-layer-interaction-model.md",
            "foundation/the-governed-selection.md",
        ],
    ),
    (
        "operating_model",
        "Operating Model",
        [
            "operating-model/operating-model-overview.md",
            "operating-model/sources-and-the-catalog.md",
            "operating-model/business-vocabulary.md",
            "operating-model/contract-chain-assembly.md",
            "operating-model/quality-gates-and-chain-integrity.md",
            "operating-model/connectors-and-readers.md",
            "operating-model/the-runtime-ecosystem.md",
            "operating-model/admission-and-observation.md",
            "operating-model/source-change-classification.md",
            "operating-model/canonical-evaluation.md",
            "operating-model/metric-directory.md",
            "operating-model/gl-vocabulary-enrichment-design.md",
            "operating-model/finance-core-vocabulary-manifest.md",
            "operating-model/metric-management-system.md",
            "operating-model/metric-management-system-recovery-track.md",
            "operating-model/metric-evaluation.md",
            "operating-model/metric-catalog.md",
            "operating-model/action-evaluation.md",
            "operating-model/evidence-and-lineage.md",
            "operating-model/tenancy-and-binding.md",
            "operating-model/tenant-extensions-and-overrides.md",
            "operating-model/tenant-entitlement-enforcement.md",
            "operating-model/fiscal-time-and-temporal-gates.md",
            "operating-model/chain-completeness-and-verdict.md",
            "operating-model/metric-lifecycle.md",
            "operating-model/mcf-legacy-bridge.md",
        ],
    ),
    (
        "implementation",
        "Implementation",
        [
            "implementation/implementation-overview.md",
            "implementation/architecture.md",
            "implementation/backend-services.md",
            "implementation/internal-modules.md",
            "implementation/auxiliary-services.md",
            "implementation/infrastructure.md",
            "implementation/data-model-and-schema.md",
            "implementation/api-surface.md",
            "implementation/source-variability-and-field-provenance.md",
            "implementation/frontend-experience.md",
            "implementation/notifications-and-webhooks.md",
            "implementation/metric-catalog-and-source-reference.md",
            "implementation/audit-and-activity-logging.md",
            "implementation/synthetic-data-and-testing.md",
            "implementation/product-specification.md",
            "implementation/platform-db-foundation-requirements.md",
            "implementation/tenant-onboarding.md",
            "implementation/business-concept-registry.md",
            (
                "implementation/demo-estate-simulator-requirements.md",
                [
                    "implementation/demo-estate-program-status.md",
                    "implementation/demo-estate-max-coverage-rescope.md",
                    "implementation/demo-estate-metric-coverage.md",
                    "implementation/demo-estate-module-coverage.md",
                ],
            ),
            "implementation/platform-readiness-program.md",
            "implementation/tenant-readiness-program.md",
            (
                "implementation/structural-integrity-program.md",
                [
                    "implementation/structural-integrity-packages/SI-B-1-doctrine-without-adr.md",
                    "implementation/structural-integrity-packages/SI-D-1-doc-number-reconciliation.md",
                    "implementation/structural-integrity-packages/doc-integrity-register.md",
                ],
            ),
        ],
    ),
    (
        "ai",
        "AI",
        [
            "ai/ai-overview.md",
            "ai/ai-architecture.md",
            "ai/bedrock-and-inference-profiles.md",
            "ai/ai-agents.md",
            "ai/ai-gates.md",
            "ai/ai-trust-and-verification.md",
            "ai/ai-usage-visibility.md",
        ],
    ),
    (
        "development",
        "Development",
        [
            "development/development-overview.md",
            "development/devhub.md",
            "development/the-controller-operating-model.md",
            "development/decision-and-change-procedure.md",
            "development/build-and-release.md",
            "development/continuous-integration.md",
            "development/quality-assurance.md",
            "development/metric-readiness-toolkit.md",
            "development/documentation-system.md",
            "development/developer-experience.md",
            "development/dev-workstation-mac-mini.md",
            "development/lessons-platform-readiness-umbrella.md",
            (
                "development/platform-refactor-program.md",
                [
                    "development/platform-refactor-program/terms.md",
                    "development/platform-refactor-program/how-the-work-is-done.md",
                    "development/platform-refactor-program/rulings.md",
                    "development/platform-refactor-program/functions-in-brief.md",
                    "development/platform-refactor-program/functions-shared-services-operations-development.md",
                    "development/platform-refactor-program/stitch-contracts.md",
                    "development/platform-refactor-program/the-thread.md",
                    "development/platform-refactor-program/definition-operations.md",
                    "development/platform-refactor-program/definition-ai-services.md",
                    "development/platform-refactor-program/definition-vocabulary.md",
                    "development/platform-refactor-program/definition-observation-contracts.md",
                    "development/platform-refactor-program/functions-authoring-lanes.md",
                    "development/platform-refactor-program/functions-runtime-delivery-support.md",
                    "development/platform-refactor-program/evidence.md",
                    "development/platform-refactor-program/chapters.md",
                    "development/platform-refactor-program/repositories.md",
                ],
            ),
        ],
    ),
    (
        "guide",
        "Guide",
        [
            "guide/operations.md",
            "guide/ai-services.md",
        ],
    ),
    (
        "onboarding",
        "Onboarding",
        [
            "onboarding/onboarding-overview.md",
            "onboarding/source-registration.md",
            "onboarding/seed-catalog-management.md",
            "onboarding/onboard-one-metric-to-the-metric-catalog.md",
            "onboarding/business-field-and-business-object-onboarding.md",
            "onboarding/add-a-directory-family-and-group.md",
            "onboarding/add-a-directory-member.md",
            "onboarding/author-and-approve-a-metric-contract.md",
            "onboarding/link-a-directory-member-to-its-contract.md",
            "onboarding/prove-a-metric-version-on-the-demo-world.md",
            "onboarding/certify-and-activate-a-metric-version.md",
            "onboarding/canonical-field-seeding.md",
            "onboarding/source-and-admission-contract-creation.md",
            "onboarding/observation-contract-creation.md",
            "onboarding/canonical-contract-creation.md",
            "onboarding/reader-creation.md",
            "onboarding/metric-workstream.md",
            "onboarding/multi-standard-onboarding.md",
            "onboarding/tenant-onboarding.md",
            "onboarding/tenant-metric-binding.md",
        ],
    ),
    (
        "operations",
        "Operations",
        [
            "operations/operations-overview.md",
            "operations/tenant-lifecycle-and-subscription.md",
            "operations/demo-operations.md",
            "operations/odoo-enterprise-subscription.md",
            "operations/deployment-topology.md",
            "operations/security-operations.md",
            "operations/upgrade-and-migration.md",
            "operations/evaluation-evidence-dbcp-application.md",
            "operations/serve-moves-and-live-windows.md",
            "operations/observability-and-telemetry.md",
            "operations/performance-and-scale.md",
            "operations/incident-and-change-management.md",
            "operations/support-and-escalation.md",
            "operations/runtime-runbook.md",
            "operations/runtime-operations.md",
            "operations/mac-auditor-operations.md",
        ],
    ),
    (
        "compliance",
        "Compliance",
        [
            "compliance/compliance-overview.md",
            "compliance/infosec-and-access-control.md",
            "compliance/risk-and-vendor-management.md",
            "compliance/iso-27001-conformance.md",
            "compliance/soc-2-conformance.md",
            "compliance/privacy-and-the-immutable-fact.md",
        ],
    ),
]

# Reference: documents shown directly under "## Reference", then its sections.
REFERENCE_TOP = [
    "reference/glossary/README.md",
    "reference/vocabulary.md",
    "reference/platform-workflow-catalog.md",
    "reference/mfg-in-world-known-limitations.md",
]
REFERENCE_GENERATED = [
    "reference/api/README.md",
    "reference/schemas/README.md",
    "reference/code-index/README.md",
    "reference/data-dictionary/README.md",
    "reference/foundation-facts.md",
    "reference/lifecycle-map.md",
    "reference/enforcement-surface-map.md",
]
# Sections filled from a folder, every document in it, ordered by path.
REFERENCE_FOLDER_SECTIONS = [
    ("Code Index", "reference/code-index"),
    ("Data Dictionary", "reference/data-dictionary"),
    ("Technical Notes", "reference/technical-notes"),
    ("Runbooks", "reference/runbooks"),
]
SOURCE_SYSTEMS = "reference/source-systems"

# A label that is not the document's frontmatter title.
LABELS = {
    "implementation/product-specification.md": "Product Specification",
    "onboarding/link-a-directory-member-to-its-contract.md": "Link a directory member to its contract",
    "onboarding/metric-workstream.md": "Metric Workstream Playbook (superseded)",
    "reference/code-index/README.md": "Code Index",
}

# The folders a human reader is shown. Every .md file in them is declared above
# or excluded below; --check refuses any other.
READER_FOLDERS = [
    "overview",
    "foundation",
    "operating-model",
    "implementation",
    "ai",
    "development",
    "guide",
    "onboarding",
    "operations",
    "compliance",
    "reference",
]
# Excluded from reader navigation, each with its reason. A key ending in "/" is a folder.
EXCLUDED = {
    "reference/source-systems/_template/": "the docket template, not a source system",
    "implementation/platform-readiness-evidence-2026-09-19.md": "a dated evidence manifest (status evidence); evidence is not reader navigation",
}

KEY_RE = re.compile(r"^([A-Za-z_][\w-]*):\s*(.*)$")
H1_RE = re.compile(r"^# (.+)$", re.M)
ORDER_RE = re.compile(r"^(-?\d+(?:\.\d+)?)\s*(?:#.*)?$")


class NavigationError(Exception):
    """A declared document is missing, or a reader document is not placed."""


def frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Top-level scalars of the frontmatter block, and the text after it."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    fm: dict[str, str] = {}
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return fm, "\n".join(lines[index + 1 :])
        match = KEY_RE.match(line)
        if not match:
            continue
        raw = match.group(2).strip()
        # A value is kept whole: a title may hold " #" ("... for PR #11)").
        if raw[:1] in ("\"", "'") and raw.count(raw[0]) >= 2:
            raw = raw[1 : raw.rindex(raw[0])]
        fm[match.group(1)] = raw
    return {}, text


class Tree:
    """Reads titles and orders from the docs tree, once per document."""

    def __init__(self, docs_root: Path) -> None:
        self.docs_root = docs_root
        self.cache: dict[str, tuple[str, float | None]] = {}

    def read(self, rel: str) -> tuple[str, float | None]:
        if rel not in self.cache:
            path = self.docs_root / rel
            if not path.is_file():
                raise NavigationError(f"declared document is missing: docs/{rel}")
            fm, body = frontmatter(path.read_text(encoding="utf-8"))
            heading = H1_RE.search(body)
            title = fm.get("title") or (heading.group(1).strip() if heading else "")
            if not title:
                raise NavigationError(f"document has neither a frontmatter title nor a first heading: docs/{rel}")
            number = ORDER_RE.match(fm.get("order", ""))
            order = float(number.group(1)) if number else None
            self.cache[rel] = (title, order)
        return self.cache[rel]

    def label(self, rel: str) -> str:
        return LABELS.get(rel) or self.read(rel)[0]

    def ordered(self, rels: list[str]) -> list[str]:
        """By frontmatter order; a document without one follows, in the given sequence."""
        def key(item: tuple[int, str]) -> tuple[int, float, int]:
            order = self.read(item[1])[1]
            return (0, order, item[0]) if order is not None else (1, 0.0, item[0])
        return [rel for _index, rel in sorted(enumerate(rels), key=key)]

    def folder(self, rel_folder: str, recursive: bool = True) -> list[str]:
        base = self.docs_root / rel_folder
        found = base.rglob("*.md") if recursive else base.glob("*.md")
        return sorted(path.relative_to(self.docs_root).as_posix() for path in found)


def excluded(rel: str) -> bool:
    return any(rel == key or (key.endswith("/") and rel.startswith(key)) for key in EXCLUDED)


# A node is (label, path relative to docs/ or None, children).
Node = tuple


def child_label(tree: Tree, parent: str, child: str) -> str:
    """A page of a set drops the set's own name: "Odoo ERP — Catalog" is shown as "Catalog"."""
    label = tree.label(child)
    prefix = tree.label(parent) + " — "
    return label[len(prefix) :] if label.startswith(prefix) and child not in LABELS else label


def primary_nodes(tree: Tree, entries: list) -> list[Node]:
    children_of = {entry[0]: entry[1] for entry in entries if isinstance(entry, tuple)}
    paths = [entry[0] if isinstance(entry, tuple) else entry for entry in entries]
    nodes = []
    for rel in tree.ordered(paths):
        children = [
            (child_label(tree, rel, child), child, [])
            for child in tree.ordered(children_of.get(rel, []))
        ]
        nodes.append((tree.label(rel), rel, children))
    return nodes


def source_system_nodes(tree: Tree) -> list[Node]:
    """The index first; then each source system by path, a docket folder with its pages under it."""
    index = f"{SOURCE_SYSTEMS}/index.md"
    nodes = [(tree.label(index), index, [])]
    dockets: dict[str, list[str]] = {}
    for rel in tree.folder(SOURCE_SYSTEMS):
        if rel == index or excluded(rel):
            continue
        parts = rel[len(SOURCE_SYSTEMS) + 1 :].split("/")
        if len(parts) == 1:
            dockets[rel] = []
        elif parts[1] == "index.md":
            dockets.setdefault(rel, [])
    for rel in tree.folder(SOURCE_SYSTEMS):
        parent = f"{rel.rsplit('/', 1)[0]}/index.md"
        if parent in dockets and rel != parent and rel.count("/") == 3:
            dockets[parent].append(rel)
    for rel in sorted(dockets):
        children = [(child_label(tree, rel, child), child, []) for child in dockets[rel]]
        nodes.append((tree.label(rel), rel, children))
    return nodes


def build(tree: Tree) -> dict:
    """The whole navigation: primary sections, and reference top items and sections."""
    primary = [(key, label, primary_nodes(tree, entries)) for key, label, entries in PRIMARY_SECTIONS]
    reference_sections = [("Generated References", [(tree.label(rel), rel, []) for rel in REFERENCE_GENERATED])]
    declared = set(REFERENCE_TOP) | set(REFERENCE_GENERATED)
    for label, folder in REFERENCE_FOLDER_SECTIONS:
        rels = [rel for rel in tree.folder(folder) if rel not in declared]
        reference_sections.append((label, [(tree.label(rel), rel, []) for rel in rels]))
    reference_sections.append(("Source Systems", source_system_nodes(tree)))
    return {
        "primary": primary,
        "reference_top": [(tree.label(rel), rel, []) for rel in REFERENCE_TOP],
        "reference_sections": reference_sections,
    }


def node_lines(nodes: list[Node], indent: str = "") -> list[str]:
    lines = []
    for label, rel, children in nodes:
        lines.append(f"{indent}- [{label}]({rel})")
        lines.extend(node_lines(children, indent + "  "))
    return lines


def render(nav: dict) -> str:
    lines = [
        "# Navigation",
        "",
        "Written by `scripts/docs-control/seed_navigation.py` from the structure it declares and each document's frontmatter. Do not edit this file by hand: change the script and run it.",
        "",
        "## Primary Reader Flow",
        "",
    ]
    for _key, label, nodes in nav["primary"]:
        lines.extend([f"### {label}", ""])
        lines.extend(node_lines(nodes))
        lines.append("")
    lines.extend(["## Reference", ""])
    lines.extend(node_lines(nav["reference_top"]))
    lines.append("")
    for label, nodes in nav["reference_sections"]:
        lines.extend([f"### {label}", ""])
        lines.extend(node_lines(nodes))
        lines.append("")
    lines.extend(
        [
            "## Governance And Evidence",
            "",
            "Governance records (`governance/`), evidence (`evidence/`) and the archive (`archive/`) are preserved in the repository and are intentionally left out of the reader flow.",
        ]
    )
    return "\n".join(lines) + "\n"


def listed_paths(nav: dict) -> list[str]:
    def walk(nodes: list[Node]) -> list[str]:
        out = []
        for _label, rel, children in nodes:
            out.append(rel)
            out.extend(walk(children))
        return out
    paths = []
    for _key, _label, nodes in nav["primary"]:
        paths.extend(walk(nodes))
    paths.extend(walk(nav["reference_top"]))
    for _label, nodes in nav["reference_sections"]:
        paths.extend(walk(nodes))
    return paths


def coverage_problems(tree: Tree, nav: dict) -> list[str]:
    """Every reader document is placed exactly once or excluded by name."""
    problems = []
    listed = listed_paths(nav)
    for rel, count in Counter(listed).items():
        if count > 1:
            problems.append(f"listed {count} times: docs/{rel}")
        if excluded(rel):
            problems.append(f"both listed and excluded: docs/{rel}")
        if any(char in tree.label(rel) for char in "[]\n"):
            problems.append(f"label cannot be written as a link text: docs/{rel}")
    placed = set(listed)
    scanned = 0
    for folder in READER_FOLDERS:
        for rel in tree.folder(folder):
            scanned += 1
            if rel not in placed and not excluded(rel):
                problems.append(
                    f"not in navigation: docs/{rel} (declare it in scripts/docs-control/seed_navigation.py, "
                    "or add it to EXCLUDED there with the reason)"
                )
    if scanned == 0:
        problems.append(f"no reader document found under {tree.docs_root}: nothing was checked")
    return problems


def navigation_text(docs_root: Path) -> str:
    """The text of NAVIGATION.md for this tree; raises NavigationError on any problem."""
    tree = Tree(docs_root)
    nav = build(tree)
    problems = coverage_problems(tree, nav)
    if problems:
        raise NavigationError("\n".join(problems))
    return render(nav)


# ---------------------------------------------------------------------------
# The control database (optional): reader_nav_items from the same structure.
# ---------------------------------------------------------------------------


def collection_ids(conn: sqlite3.Connection) -> dict[str, int]:
    return {
        row["collection_key"]: int(row["collection_id"])
        for row in conn.execute("SELECT collection_id, collection_key FROM reader_collections")
    }


def target(conn: sqlite3.Connection, canonical_path: str) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT target_doc_id, title, canonical_path FROM target_documents WHERE canonical_path = ?",
        (canonical_path,),
    ).fetchone()


def all_targets(conn: sqlite3.Connection, prefix: str, document_kind: str | None = None) -> list[sqlite3.Row]:
    params: list[object] = [f"{prefix}%"]
    kind_clause = ""
    if document_kind:
        kind_clause = " AND document_kind = ?"
        params.append(document_kind)
    return conn.execute(
        f"""
        SELECT target_doc_id, title, canonical_path, document_kind
        FROM target_documents
        WHERE canonical_path LIKE ?
          {kind_clause}
        ORDER BY canonical_path
        """,
        params,
    ).fetchall()


def add_item(
    conn: sqlite3.Connection,
    collections: dict[str, int],
    collection_key: str,
    label: str,
    sort_order: int,
    target_doc_id: int | None = None,
    parent_nav_item_id: int | None = None,
    visibility: str = "visible",
    notes: str | None = None,
) -> int:
    cursor = conn.execute(
        """
        INSERT INTO reader_nav_items(
          collection_id,
          parent_nav_item_id,
          target_doc_id,
          label,
          sort_order,
          visibility,
          notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            collections[collection_key],
            parent_nav_item_id,
            target_doc_id,
            label,
            sort_order,
            visibility,
            notes,
        ),
    )
    return int(cursor.lastrowid)


def seed_nodes(
    conn: sqlite3.Connection,
    collections: dict[str, int],
    collection_key: str,
    nodes: list[Node],
    counts: Counter[str],
    parent_nav_item_id: int | None = None,
) -> None:
    """One item per node; a document the database does not hold is recorded as planned."""
    for index, (label, rel, children) in enumerate(nodes, start=1):
        row = target(conn, f"docs/{rel}") if rel else None
        visibility = "visible" if row or not rel else "planned"
        item_id = add_item(
            conn,
            collections,
            collection_key,
            label,
            index * 10,
            target_doc_id=int(row["target_doc_id"]) if row else None,
            parent_nav_item_id=parent_nav_item_id,
            visibility=visibility,
            notes=None if visibility == "visible" else f"Not in target_documents: docs/{rel}",
        )
        counts[visibility] += 1
        seed_nodes(conn, collections, collection_key, children, counts, item_id)


def seed_reader(conn: sqlite3.Connection, collections: dict[str, int], nav: dict) -> Counter[str]:
    counts: Counter[str] = Counter()
    for collection_key, label, nodes in nav["primary"]:
        if collection_key not in collections:
            print(f"control database has no reader collection '{collection_key}': {label} is not seeded")
            continue
        seed_nodes(conn, collections, collection_key, nodes, counts)
    sections = [(label, None, nodes) for label, nodes in nav["reference_sections"]]
    seed_nodes(conn, collections, "reference", nav["reference_top"] + sections, counts)
    return counts


def seed_governance(conn: sqlite3.Connection, collections: dict[str, int]) -> Counter[str]:
    counts: Counter[str] = Counter()
    adr_parent = add_item(conn, collections, "governance", "ADRs", 10)
    errata_parent = add_item(conn, collections, "governance", "Errata", 20)
    for index, row in enumerate(all_targets(conn, "docs/governance/adrs/"), start=1):
        visibility = "visible" if row["canonical_path"].endswith("/README.md") else "hidden"
        add_item(
            conn,
            collections,
            "governance",
            row["title"],
            index * 10,
            target_doc_id=int(row["target_doc_id"]),
            parent_nav_item_id=adr_parent,
            visibility=visibility,
        )
        counts[visibility] += 1
    for index, row in enumerate(all_targets(conn, "docs/governance/errata/"), start=1):
        add_item(
            conn,
            collections,
            "governance",
            row["title"],
            index * 10,
            target_doc_id=int(row["target_doc_id"]),
            parent_nav_item_id=errata_parent,
            visibility="hidden",
        )
        counts["hidden"] += 1
    return counts


def seed_evidence(conn: sqlite3.Connection, collections: dict[str, int]) -> Counter[str]:
    counts: Counter[str] = Counter()
    groups = [
        ("DBCPs", "docs/evidence/dbcp/"),
        ("Closeouts", "docs/evidence/closeouts/"),
        ("Audits", "docs/evidence/audits/"),
        ("Ledgers", "docs/evidence/ledgers/"),
        ("Work Records", "docs/evidence/work-records/"),
    ]
    for group_index, (label, prefix) in enumerate(groups, start=1):
        parent = add_item(conn, collections, "evidence", label, group_index * 10)
        for index, row in enumerate(all_targets(conn, prefix), start=1):
            add_item(
                conn,
                collections,
                "evidence",
                row["title"],
                index * 10,
                target_doc_id=int(row["target_doc_id"]),
                parent_nav_item_id=parent,
                visibility="hidden",
            )
            counts["hidden"] += 1
    return counts


def planned_rows(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(
        """
        SELECT rc.collection_key, ni.label, ni.notes
        FROM reader_nav_items ni
        JOIN reader_collections rc ON rc.collection_id = ni.collection_id
        WHERE ni.visibility = 'planned'
        ORDER BY rc.sort_order, ni.sort_order
        """
    ).fetchall()


def write_report(conn: sqlite3.Connection, counts: Counter[str]) -> None:
    lines = [
        "# Navigation Seed Report",
        "",
        f"Generated: `{datetime.now(timezone.utc).isoformat()}`",
        "",
        "## Item Visibility",
        "",
        "| Visibility | Items |",
        "|---|---|",
    ]
    for key, count in sorted(counts.items()):
        lines.append(f"| {key} | {count} |")
    lines.extend(["", "## Collection Counts", "", "| Collection | Items |", "|---|---|"])
    for row in conn.execute(
        """
        SELECT rc.collection_key, COUNT(ni.nav_item_id)
        FROM reader_collections rc
        LEFT JOIN reader_nav_items ni ON ni.collection_id = rc.collection_id
        GROUP BY rc.collection_key
        ORDER BY rc.sort_order
        """
    ):
        lines.append(f"| {row[0]} | {row[1]} |")
    planned = planned_rows(conn)
    if planned:
        lines.extend(["", "## Planned Items", "", "| Collection | Item | Note |", "|---|---|---|"])
        for row in planned:
            note = str(row["notes"] or "").replace("|", "\\|")
            lines.append(f"| {row['collection_key']} | {row['label']} | {note} |")
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def seed_database(nav: dict) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        collections = collection_ids(conn)
        conn.execute("DELETE FROM reader_nav_items")
        counts: Counter[str] = Counter()
        counts.update(seed_reader(conn, collections, nav))
        counts.update(seed_governance(conn, collections))
        counts.update(seed_evidence(conn, collections))
        write_report(conn, counts)
        conn.commit()
    print(f"seeded navigation: {dict(counts)}")
    print(f"wrote {REPORT_PATH}")


def check() -> int:
    try:
        expected = navigation_text(DOCS_ROOT)
    except NavigationError as error:
        print(f"navigation check REFUSED:\n{error}", file=sys.stderr)
        return 1
    actual = NAV_DOC_PATH.read_text(encoding="utf-8") if NAV_DOC_PATH.is_file() else ""
    if actual != expected:
        print(
            f"navigation check REFUSED: {NAV_DOC_PATH} is not what scripts/docs-control/seed_navigation.py writes. "
            "Run the script and commit the result (a title, an order or the declared structure changed, or the file was edited by hand).",
            file=sys.stderr,
        )
        return 1
    print(f"navigation check passed: {NAV_DOC_PATH} matches, {expected.count('](')} documents listed")
    return 0


def main(argv: list[str]) -> int:
    if argv not in ([], ["--check"]):
        print("usage: seed_navigation.py [--check]", file=sys.stderr)
        return 2
    if argv == ["--check"]:
        return check()
    tree = Tree(DOCS_ROOT)
    try:
        nav = build(tree)
        problems = coverage_problems(tree, nav)
        if problems:
            raise NavigationError("\n".join(problems))
    except NavigationError as error:
        print(f"navigation REFUSED, nothing written:\n{error}", file=sys.stderr)
        return 1
    NAV_DOC_PATH.write_text(render(nav), encoding="utf-8")
    print(f"wrote {NAV_DOC_PATH}")
    if DB_PATH.exists():
        seed_database(nav)
    else:
        print(f"no control database at {DB_PATH}: reader_nav_items not seeded (NAVIGATION.md does not need it)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
