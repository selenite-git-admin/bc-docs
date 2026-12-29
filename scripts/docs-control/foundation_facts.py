#!/usr/bin/env python3
"""Foundation facts (RL-61): states, kinds and counts generated from their sources, never typed.

Rule RL-61 and the M7.1 rulings A2 and B2: the lifecycle states, the six contract kinds, the contract
families' edges and the Foundation counts are stated in generated sections, and bc-docs CI refuses a
section that differs from its source. The sections are in Foundation, in the generated chapter
docs/foundation/foundation-facts.md (marked blocks); the locked chapters point to it (owner, 2026-12-26,
Q2). docs/reference/lifecycle-map.md is a level-3 rendering of the same sources.

"Live" (RL-61) is read as: the generated sections are rendered from a read-only catalog snapshot of the
live platform database (schema-facts.json) and from bc-core's state machine; CI cannot reach the live
database, so verify-heads also compares them with bc-core main and with the schema built from zero
from bc-db main, less the migrations the live ledger records as not applied (config not_applied_live).

Sources (all read here; none is a live database):
  docs-control/foundation-facts/schema-facts.json  rows of the catalog-only SELECTs in schema-facts.sql,
                                                   read on bc_platform_dev with a read-only tool
  docs-control/foundation-facts/code-facts.json    bc-core governanceMachine at a pinned commit
                                                   (scripts/docs-control/foundation_facts_code.mjs)
  docs-control/foundation-facts/config.json        the families rendered, their tables and guards
  docs-control/foundation-facts/pin.json           sha256 of each snapshot
  scripts/docs-control/audit_frontmatter.py        KIND_RULES["adr"]: the allowed decision-record statuses
  docs/foundation/*.md (read only)                 the enumerating tables that Foundation counts

Subcommands (--root DIR runs on a copy of the repository, for the tests):
  write   write the two generated files
  pin     write pin.json from the current snapshots
  verify-source --bc-core DIR
          the cross-repo check: reads governanceMachine from the bc-core checkout at the commit pinned
          in pin.json and refuses a code-facts.json that differs. Exit 0 clean, 1 drift, 2 unreadable.
  verify-heads --bc-core DIR --psql CMD
          the sources as they are now: reads governanceMachine at the bc-core checkout's HEAD and the rows of
          schema-facts.sql from the database CMD reaches (in CI, built from zero from the bc-db HEAD migrations by
          foundation_facts_zero.sh), renders the generated files from them and refuses a section that differs. So a
          state or a transition added in code or in a migration is refused until Foundation's facts follow it.
          Exit 0 clean, 1 refused, 2 a source that cannot be read.
  check-held --bc-db DIR
          refuses a config.json not_applied_live entry whose apply a bc-db window closure record shows.
  check   the CI check; writes nothing. Exit 0 clean, 1 refused (one line per finding), 2 a source
          that cannot be read or parsed.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import importlib.util
import json
import re
import shlex
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[2]
FACTS_DIR = Path("docs-control/foundation-facts")
PINNED = ("schema-facts.json", "schema-facts.sql", "code-facts.json")
FACTS_DOC = Path("docs/foundation/foundation-facts.md")
MAP_DOC = Path("docs/reference/lifecycle-map.md")
GENERATOR = "scripts/docs-control/foundation_facts.py"
BEGIN_RE = re.compile(r"^<!-- BEGIN GENERATED foundation-facts id=([a-z0-9_.-]+) -->$")
END_RE = re.compile(r"^<!-- END GENERATED foundation-facts id=([a-z0-9_.-]+) -->$")
STATES_RE = re.compile(r"'([a-z_]+)'::text")


class SourceError(Exception):
    """A source that cannot be read or parsed (exit 2)."""


# ── sources ─────────────────────────────────────────────────────────────────────────────────────

def load_json(root: Path, name: str) -> dict:
    path = root / FACTS_DIR / name
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SourceError(f"cannot read {path}: {exc}") from exc


def adr_statuses(root: Path) -> list[str]:
    path = root / "scripts/docs-control/audit_frontmatter.py"
    spec = importlib.util.spec_from_file_location("audit_frontmatter_for_facts", path)
    if spec is None or spec.loader is None:
        raise SourceError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
        statuses = sorted(module.KIND_RULES["adr"][1])
    except (OSError, AttributeError, KeyError, SyntaxError) as exc:
        raise SourceError(f"cannot read KIND_RULES['adr'] from {path}: {exc}") from exc
    if not statuses:
        raise SourceError("KIND_RULES['adr'] lists no status")
    return statuses


def section_lines(root: Path, rel: str, heading: str) -> list[str]:
    """The lines under one '## ' heading, up to the next '## ' heading."""
    path = root / rel
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise SourceError(f"cannot read {path}: {exc}") from exc
    if heading not in lines:
        raise SourceError(f"{rel}: heading '{heading}' not found")
    out: list[str] = []
    for line in lines[lines.index(heading) + 1:]:
        if line.startswith("## "):
            break
        out.append(line)
    return out


def table_rows(root: Path, rel: str, heading: str) -> list[list[str]]:
    """Body rows of the first Markdown table under a heading, as lists of cells."""
    rows: list[list[str]] = []
    started = False
    for line in section_lines(root, rel, heading):
        if line.startswith("|"):
            started = True
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif started:
            break
    body = rows[2:]
    if not body:
        raise SourceError(f"{rel}: no table rows under '{heading}'")
    return body


def subheadings(root: Path, rel: str, heading: str, skip_prefix: str | None = None) -> list[str]:
    found = [ln[4:].strip() for ln in section_lines(root, rel, heading) if ln.startswith("### ")]
    found = [h for h in found if not (skip_prefix and h.startswith(skip_prefix))]
    if not found:
        raise SourceError(f"{rel}: no '### ' heading under '{heading}'")
    return found


# ── facts ───────────────────────────────────────────────────────────────────────────────────────

def counted_from(pair: tuple[str, str]) -> str:
    return f"`{pair[0].split('/')[-1]}`, {pair[1][3:]}"


def doctrinal_counts(root: Path) -> list[tuple[str, list[str], str]]:
    """(subject, items, counted from) for each Foundation count (held row F-015)."""
    inv = ("docs/foundation/the-invariants.md", "## Invariant summary")
    obj = ("docs/foundation/the-object-model.md", "## Object inventory")
    prog = ("docs/foundation/the-object-model.md", "## Authoritative progression objects")
    proof = ("docs/foundation/the-object-model.md", "## Orthogonal proof objects")
    bnd = ("docs/foundation/the-evaluation-boundaries.md", "## Boundary inventory")
    art = ("docs/foundation/the-contract-grammar.md", "## Artifact classification")
    artifacts = table_rows(root, *art)
    return [
        ("Execution invariants", [r[0] for r in table_rows(root, *inv)], counted_from(inv)),
        ("Authoritative object types", [r[0] for r in table_rows(root, *obj)], counted_from(obj)),
        ("Progression objects", subheadings(root, *prog), counted_from(prog)),
        ("Proof objects", subheadings(root, *proof, skip_prefix="The proof chain"), counted_from(proof)),
        ("Evaluation boundaries", [r[0] for r in table_rows(root, *bnd)], counted_from(bnd)),
        ("Grammar artifacts", [r[0] for r in artifacts], counted_from(art)),
        ("Contract families active at runtime", [r[0] for r in artifacts if r[-1].startswith("Yes")],
         counted_from(art) + " (last column `Yes`)"),
    ]


def table_checks(schema_facts: dict) -> dict[str, tuple[str, list[str]]]:
    """'schema.table' -> (CHECK name, states in CHECK order)."""
    out: dict[str, tuple[str, list[str]]] = {}
    for row in schema_facts["state_checks"]:
        key = f"{row['schema_name']}.{row['table_name']}"
        states = STATES_RE.findall(row["constraint_def"])
        if not states:
            raise SourceError(f"{key}: CHECK {row['constraint_name']} enumerates no state")
        out[key] = (row["constraint_name"], states)
    return out


def db_edges(schema_facts: dict, function: str) -> list[dict]:
    schema, name = function.split(".", 1)
    rows = [r for r in schema_facts["transition_edges"]
            if r["schema_name"] == schema and r["function_name"] == name]
    if not rows:
        raise SourceError(f"no edge parsed from {function}")
    return sorted(rows, key=lambda r: r["edge_ordinal"])


def guarded_tables(schema_facts: dict, function: str) -> list[str]:
    return [f"`{r['schema_name']}.{r['table_name']}` (`{r['trigger_name']}`)"
            for r in schema_facts["transition_triggers"] if r["function_name"] == function]


def kind_codes(schema_facts: dict, config: dict) -> list[str]:
    """The contract family codes the schema's family CHECK allows, in CHECK order."""
    wanted = config["contract_kinds"]["check_constraint"]
    for row in schema_facts.get("contract_kind_checks", []):
        if f"{row['schema_name']}.{row['table_name']}.{row['constraint_name']}" == wanted:
            codes_found = STATES_RE.findall(row["kind_check_def"])
            if codes_found:
                return codes_found
            raise SourceError(f"{wanted} enumerates no contract family code")
    raise SourceError(f"contract family CHECK {wanted} not found in the catalog rows")


def load_facts(root: Path) -> dict:
    schema = load_json(root, "schema-facts.json")
    return {
        "schema": schema,
        "code": load_json(root, "code-facts.json"),
        "config": load_json(root, "config.json"),
        "checks": table_checks(schema),
        "adr": adr_statuses(root),
        "counts": doctrinal_counts(root),
        "runtime_families": [r[0] for r in table_rows(root, "docs/foundation/the-contract-grammar.md",
                                                        "## Artifact classification") if r[-1].startswith("Yes")],
    }


# ── rendering ───────────────────────────────────────────────────────────────────────────────────

def codes(states: list[str]) -> str:
    return ", ".join(f"`{s}`" for s in states)


def block(section_id: str, note: str, body: list[str]) -> list[str]:
    return [f"<!-- BEGIN GENERATED foundation-facts id={section_id} -->", f"*{note}*", "", *body,
            f"<!-- END GENERATED foundation-facts id={section_id} -->", ""]


def render_adr(facts: dict) -> list[str]:
    rows = ["| Status |", "|---|", *[f"| `{s}` |" for s in facts["adr"]], "",
            "Source: `KIND_RULES[\"adr\"]` in `scripts/docs-control/audit_frontmatter.py`, the check that refuses "
            "a decision record with any other status.", "", f"Statuses: {len(facts['adr'])}."]
    return block("adr.status-set", "The allowed status set of a decision record (held row F-011).", rows)


def render_counts(facts: dict) -> list[str]:
    rows = ["| Subject | Count | Counted from | Items |", "|---|---|---|---|"]
    for subject, items, source in facts["counts"]:
        rows.append(f"| {subject} | {len(items)} | {source} | {'; '.join(items)} |")
    rows += ["", "Each count is the number of rows or headings of the enumeration it names, so it cannot "
             "differ from its list."]
    return block("foundation.counts", "The Foundation counts (held row F-015).", rows)


def render_kinds(facts: dict) -> list[str]:
    spec = facts["config"]["contract_kinds"]
    rows = ["| Kind | Foundation name | Version table | States |", "|---|---|---|---|"]
    for kind in spec["kinds"]:
        check = facts["checks"].get(kind["table"])
        states = codes(check[1]) if check else "no state CHECK in the substrate"
        rows.append(f"| `{kind['code']}` | {kind['grammar_name']} | `{kind['table']}` | {states} |")
    rows += ["", f"Source: the contract family CHECK `{spec['check_constraint']}` allows "
             f"{codes(kind_codes(facts['schema'], facts['config']))}. Not a contract kind: "
             + "; ".join(f"`{n['code']}`: {n['reason']}" for n in spec["not_kinds"]), "",
             f"Contract kinds: {len(spec['kinds'])}."]
    return block("contract.kinds", "The contract kinds (RL-61; DEC-cb9d4f).", rows)


def state_rows(facts: dict, tables: list[str]) -> list[str]:
    rows = ["| Table | CHECK | States |", "|---|---|---|"]
    for table in tables:
        if table in facts["checks"]:
            name, states = facts["checks"][table]
            rows.append(f"| `{table}` | `{name}` | {codes(states)} |")
        else:
            rows.append(f"| `{table}` | no state CHECK in the substrate | none declared |")
    return rows


def union_states(facts: dict, tables: list[str]) -> list[str]:
    seen: list[str] = []
    for table in tables:
        for state in facts["checks"].get(table, ("", []))[1]:
            if state not in seen:
                seen.append(state)
    return seen


def render_states(facts: dict, family: dict) -> list[str]:
    rows = state_rows(facts, family["tables"])
    if family["transitions"]["kind"] == "code+db":
        machine = facts["code"]["contract_family_machine"]["states"]
        rows += ["", f"States of the code machine (`{facts['code']['declaration']}`, bc-core "
                 f"`{facts['code']['source_commit'][:8]}`, declaration order): {codes(machine)}.", "",
                 f"States: {len(machine)}."]
    else:
        states = union_states(facts, family["tables"])
        rows += ["", f"States: {len(states)} ({codes(states)})."]
    note = f"{family['title']}: states (held rows F-016, F-018)."
    return block(f"{family['id']}.states", note, rows)


def edge_rows(facts: dict, spec: dict) -> tuple[list[str], int, str]:
    """Table rows, edge count and source sentence of one family's transitions."""
    function = spec["function"]
    rows = ["| From | To | Disposition |", "|---|---|---|"]
    if spec["kind"] == "code+db":
        edges = facts["code"]["contract_family_machine"]["edges"]
        rows += [f"| `{e['from_state_code']}` | `{e['to_state_code']}` | open |" for e in edges]
        code = facts["code"]
        return rows, len(edges), (f"Edges from bc-core `{code['declaration']}` (`{code['source_path']}` at "
                                  f"`{code['source_commit'][:8]}`). The database guard `{function}` declares the "
                                  "same edges; the check refuses when they differ.")
    edges = db_edges(facts["schema"], function)
    for e in edges:
        disp = "hard-closed: listed, then refused" if e["hard_closed_flag"] else "open, subject to its gates"
        rows.append(f"| `{e['from_state_code']}` | `{e['to_state_code']}` | {disp} |")
    return rows, len(edges), f"Edges parsed from the database guard `{function}`."


def render_transitions(facts: dict, family: dict) -> list[str] | None:
    spec = family["transitions"]
    if spec["kind"] == "none":
        return None
    rows, count, source = edge_rows(facts, spec)
    guarded = "; ".join(guarded_tables(facts["schema"], spec["function"])) or "none"
    rows += ["", source, f"Guarded tables: {guarded}.", "", f"Edges: {count}."]
    note = f"{family['title']}: transitions (held row F-017)."
    return block(f"{family['id']}.transitions", note, rows)


def render_not_in_substrate(facts: dict) -> list[str]:
    rows = [f"- `{e['subject']}`: {e['reason']}" for e in facts["config"]["not_in_substrate"]] or ["- none"]
    return block("not-in-substrate", "Subjects with no state declaration in the substrate.", rows)


def frontmatter(facts: dict, title: str) -> list[str]:
    return ["---", f"title: {title}", "authority: generated", "status: generated",
            f"generator: {GENERATOR}", "source_repo: bc-db, bc-core, bc-docs",
            f"source_commit: {facts['code']['source_commit']}",
            f"generated_at: {facts['schema']['read_on']}", "---", ""]


def sources_paragraph(facts: dict) -> list[str]:
    schema = facts["schema"]
    return [f"Sources: the catalog snapshot of `{schema['source_database']}` read on {schema['read_on']} "
            f"(`{FACTS_DIR}/schema-facts.json`, made by the read-only queries in `schema-facts.sql`), "
            f"bc-core `{facts['code']['source_commit']}` (`code-facts.json`), the frontmatter check "
            "`scripts/docs-control/audit_frontmatter.py`, and the enumerating tables of the Foundation "
            "chapters. `pin.json` holds the sha256 of each snapshot.", ""]


def render_facts_doc(facts: dict) -> str:
    out = frontmatter(facts, "Foundation facts (generated)")
    out += ["# Foundation facts (generated)", "",
            f"GENERATED. Do not edit. Regenerate with `python {GENERATOR} write`; CI runs "
            f"`python {GENERATOR} check`, which refuses a section that differs from its source (RL-61).", ""]
    out += sources_paragraph(facts)
    out += render_adr(facts) + render_counts(facts) + render_kinds(facts)
    for family in facts["config"]["families"]:
        out += [f"## {family['title']}", ""] + render_states(facts, family)
        out += render_transitions(facts, family) or [family["transitions"]["gap_text"], ""]
    out += ["## Not in the substrate", ""] + render_not_in_substrate(facts)
    return "\n".join(out).rstrip("\n") + "\n"


def render_map_family(facts: dict, family: dict) -> list[str]:
    out = [f"## {family['title']}", "", *state_rows(facts, family["tables"]), ""]
    spec = family["transitions"]
    if spec["kind"] == "none":
        return out + [spec["gap_text"], ""]
    function = spec["function"]
    out += ["| # | From | To | Disposition |", "|---|---|---|---|"]
    for edge in db_edges(facts["schema"], function):
        disp = "hard-closed" if edge["hard_closed_flag"] else "open"
        out.append(f"| {edge['edge_ordinal']} | `{edge['from_state_code']}` | `{edge['to_state_code']}` | {disp} |")
    guarded = "; ".join(guarded_tables(facts["schema"], function)) or "none"
    out += ["", f"Guard function `{function}`; guarded tables: {guarded}."]
    if spec["kind"] == "code+db":
        out.append(f"The same edges are declared in bc-core `{facts['code']['declaration']}`.")
    return out + [""]


def render_map(facts: dict) -> str:
    out = frontmatter(facts, "Lifecycle map (generated)")
    out += ["# Lifecycle map (generated)", "",
            f"GENERATED. Do not edit. Regenerate with `python {GENERATOR} write`.", ""]
    out += sources_paragraph(facts)
    out += ["This map is a level-3 generated rendering. Foundation names the families and their states; "
            "this map states each family's states and edges from the substrate. The verbatim guard and gate "
            "bodies are in `enforcement-surface-map.md`. Map beats memory, substrate beats map.", ""]
    for family in facts["config"]["families"]:
        out += render_map_family(facts, family)
    return "\n".join(out).rstrip("\n") + "\n"


def render_all(root: Path) -> dict[Path, str]:
    facts = load_facts(root)
    return {FACTS_DOC: render_facts_doc(facts), MAP_DOC: render_map(facts)}


# ── checks ──────────────────────────────────────────────────────────────────────────────────────

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pin_findings(root: Path) -> list[str]:
    pins = load_json(root, "pin.json")
    found: list[str] = []
    for name in PINNED:
        entry = pins.get(name)
        if not entry or entry.get("sha256") != sha256(root / FACTS_DIR / name):
            found.append(f"pin: {FACTS_DIR / name} differs from pin.json (re-take the snapshot and run pin)")
    return found


def family_agreement(facts: dict, family: dict) -> list[str]:
    machine = facts["code"]["contract_family_machine"]
    code = {(e["from_state_code"], e["to_state_code"]) for e in machine["edges"]}
    db = {(e["from_state_code"], e["to_state_code"])
          for e in db_edges(facts["schema"], family["transitions"]["function"])}
    found = [f"code-db-disagree: edge {a} -> {b} only in bc-core" for a, b in sorted(code - db)]
    found += [f"code-db-disagree: edge {a} -> {b} only in the database" for a, b in sorted(db - code)]
    for table in family["tables"]:
        if table in facts["checks"] and set(facts["checks"][table][1]) != set(machine["states"]):
            found.append(f"code-db-disagree: states of {table} differ from the code machine")
    return found


def agreement_findings(facts: dict) -> list[str]:
    found: list[str] = []
    for family in facts["config"]["families"]:
        if family["transitions"]["kind"] == "code+db":
            found += family_agreement(facts, family)
    return found


def unlisted_findings(facts: dict) -> list[str]:
    listed = {t for f in facts["config"]["families"] for t in f["tables"]}
    listed |= {e["table"] for e in facts["config"]["exclusions"]}
    found: list[str] = []
    for row in facts["schema"]["state_columns"]:
        table = f"{row['schema_name']}.{row['table_name']}"
        if table not in listed:
            found.append(f"unlisted-family: {table} has a state column and is in no family or exclusion")
    return found


def kind_findings(facts: dict) -> list[str]:
    """The six contract kinds agree with the schema's family CHECK, its tables, and Foundation's grammar."""
    spec = facts["config"]["contract_kinds"]
    declared = {k["code"] for k in spec["kinds"]} | {n["code"] for n in spec["not_kinds"]}
    schema_codes = kind_codes(facts["schema"], facts["config"])
    found = [f"kind-schema-disagree: family code '{c}' is in the schema and is neither a kind nor a declared non-kind"
             for c in schema_codes if c not in declared]
    found += [f"kind-schema-disagree: '{c}' is declared and the schema's family CHECK does not allow it"
              for c in sorted(declared - set(schema_codes))]
    tables = {f"{r['schema_name']}.{r['table_name']}" for r in facts["schema"].get("contract_version_tables", [])}
    found += [f"kind-table-missing: {k['table']} ({k['code']}) is no table of the schema"
              for k in spec["kinds"] if k["table"] not in tables]
    names = {k["grammar_name"] for k in spec["kinds"]}
    foundation = set(facts["runtime_families"])
    found += [f"kind-foundation-disagree: '{n}' is a kind and not a runtime family of the-contract-grammar.md"
              for n in sorted(names - foundation)]
    found += [f"kind-foundation-disagree: the-contract-grammar.md runtime family '{n}' is not a kind"
              for n in sorted(foundation - names)]
    return found


def blocks_of(text: str) -> tuple[dict[str, list[str]], list[str]]:
    """Generated blocks by id, and marker findings."""
    blocks: dict[str, list[str]] = {}
    found: list[str] = []
    current: str | None = None
    for line in text.splitlines():
        begin, end = BEGIN_RE.match(line), END_RE.match(line)
        if begin:
            if current is not None:
                found.append(f"marker: BEGIN {begin.group(1)} inside open block {current}")
            current = begin.group(1)
            if current in blocks:
                found.append(f"marker: duplicate id {current}")
            blocks[current] = []
        elif end:
            if end.group(1) != current:
                found.append(f"marker: END {end.group(1)} without its BEGIN")
            current = None
        elif current is not None:
            blocks[current].append(line)
    if current is not None:
        found.append(f"marker: block {current} has no END")
    return blocks, found


def first_difference(a: list[str], b: list[str]) -> str:
    for i in range(max(len(a), len(b))):
        left = a[i] if i < len(a) else "<none>"
        right = b[i] if i < len(b) else "<none>"
        if left != right:
            return f"line {i + 1}: committed '{left}' / generated '{right}'"
    return "same lines, different bytes"


def drift_findings(root: Path, rendered: dict[Path, str]) -> list[str]:
    path = root / FACTS_DOC
    committed, found = blocks_of(path.read_text(encoding="utf-8") if path.is_file() else "")
    expected, _ = blocks_of(rendered[FACTS_DOC])
    found += [f"marker: id {i} is not a generated section" for i in committed if i not in expected]
    for section_id, lines in expected.items():
        if committed.get(section_id) != lines:
            found.append(f"drift id={section_id}: {first_difference(committed.get(section_id, []), lines)}")
    for rel, text in rendered.items():
        target = root / rel
        if not target.is_file() or target.read_bytes() != text.encode("utf-8"):
            found.append(f"drift file={rel}: differs from its sources (run python {GENERATOR} write)")
    if not expected:
        found.append("empty: no generated section rendered")
    return found


def run_check(root: Path) -> int:
    facts = load_facts(root)
    found = pin_findings(root) + agreement_findings(facts) + unlisted_findings(facts) + kind_findings(facts)
    rendered = render_all(root)
    if rendered != render_all(root):
        found.append("nondeterministic: two renders differ")
    found += drift_findings(root, rendered)
    for line in found:
        print(line)
    if found:
        print(f"foundation-facts: REFUSED ({len(found)} finding(s))")
        return 1
    sections = len(blocks_of(rendered[FACTS_DOC])[0])
    print(f"foundation-facts: OK ({sections} sections, {len(facts['config']['families'])} families)")
    return 0


def run_write(root: Path) -> int:
    for rel, text in render_all(root).items():
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {rel}")
    return 0


def run_pin(root: Path) -> int:
    pins = {name: {"path": str(FACTS_DIR / name), "sha256": sha256(root / FACTS_DIR / name)} for name in PINNED}
    pins["code-facts.json"]["source_commit"] = load_json(root, "code-facts.json")["source_commit"]
    (root / FACTS_DIR / "pin.json").write_text(json.dumps(pins, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {FACTS_DIR / 'pin.json'}")
    return 0


# ── cross-repo source check (CI reads bc-core at the pinned commit) ─────────────────────────────

MACHINE_RE = re.compile(r"const\s+governanceMachine\s*=\s*new\s+StateMachine<[A-Za-z]+>\(\{(.*?)\n\}\);", re.S)
MEMBER_RE = re.compile(r"^\s*([a-z_]+):\s*\[([^\]]*)\],\s*$")
TARGET_RE = re.compile(r"^\s*'([a-z_]+)'\s*$")


def parse_machine(text: str, source_path: str) -> dict:
    """Strict read of the governanceMachine object literal: refuses anything that is not
    'state: [string literals],' per line (comment lines allowed), and refuses no edge."""
    found = MACHINE_RE.search(text)
    if not found:
        raise SourceError(f"governanceMachine not found in {source_path}")
    states: list[str] = []
    edges: list[dict] = []
    for line in found.group(1).splitlines():
        if not line.strip() or line.strip().startswith("//"):
            continue
        member = MEMBER_RE.match(line)
        if not member:
            raise SourceError(f"governanceMachine has a line that is not 'state: [targets],': {line.strip()!r}")
        states.append(member.group(1))
        for target in filter(None, (t.strip() for t in member.group(2).split(","))):
            literal = TARGET_RE.match(target)
            if not literal:
                raise SourceError(f"governanceMachine.{member.group(1)} has a target that is not a string literal")
            edges.append({"from_state_code": member.group(1), "to_state_code": literal.group(1)})
    if not edges:
        raise SourceError("governanceMachine yields no edge")
    return {"states": states, "edges": edges}


def run_verify_source(root: Path, bc_core: Path) -> int:
    pin = load_json(root, "pin.json")["code-facts.json"]
    snapshot = load_json(root, "code-facts.json")
    commit = pin.get("source_commit")
    if not commit or commit != snapshot.get("source_commit"):
        raise SourceError("pin.json and code-facts.json disagree on source_commit")
    try:
        text = subprocess.run(["git", "-C", str(bc_core), "show", f"{commit}:{snapshot['source_path']}"],
                              check=True, capture_output=True).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SourceError(f"cannot read {snapshot['source_path']} at {commit} in {bc_core}: {exc}") from exc
    found = []
    if hashlib.sha256(text).hexdigest() != snapshot["source_sha256"]:
        found.append("source-drift: source_sha256 differs from the file at the pinned commit")
    if parse_machine(text.decode("utf-8"), snapshot["source_path"]) != snapshot["contract_family_machine"]:
        found.append("source-drift: contract_family_machine differs from governanceMachine at the pinned commit")
    for line in found:
        print(line)
    if found:
        print(f"foundation-facts verify-source: REFUSED ({len(found)} finding(s)) at bc-core {commit[:8]}")
        return 1
    print(f"foundation-facts verify-source: OK (bc-core {commit[:8]}, "
          f"{len(snapshot['contract_family_machine']['edges'])} edges, sha256 matches)")
    return 0


# ── the sources at their heads (RL-61: a section that differs from its source) ─────────────────────

QUERY_HEADER_RE = re.compile(r"^-- query: ([a-z_]+)$", re.M)


def held_applied_findings(root: Path, bc_db: Path) -> list[str]:
    """A not_applied_live entry must not outlive its apply: a bc-db window closure record that names the migration,
    or whose folder range covers its number, refuses the entry. CI cannot read the live ledger; these records can."""
    try:
        config = json.loads((root / FACTS_DIR / "config.json").read_text(encoding="utf-8"))
        closures = [(p.parent.name, p.read_text(encoding="utf-8"))
                    for p in sorted(bc_db.glob("docs/dbcp/*/window-closure.md"))]
    except (OSError, ValueError) as exc:
        raise SourceError(f"cannot read config.json or a window closure record: {exc}") from exc
    if not closures:
        raise SourceError(f"no docs/dbcp/*/window-closure.md under {bc_db}: the held entries cannot be checked")
    found = []
    for entry in config.get("not_applied_live", []):
        name = entry["migration"].removesuffix(".sql")
        number = int(name.split("_", 1)[0])
        for folder, text in closures:
            # bc-db folder names: one number, a two-end range (0264-0268), or a list (0249-0254-0255).
            parts = [int(p) for p in folder.split("-")] if re.fullmatch(r"\d{4}(-\d{4})*", folder) else []
            covered = number in parts or (len(parts) == 2 and parts[0] <= number <= parts[1])
            if covered or name in text:
                found.append(f"not_applied_live still holds {name}, but docs/dbcp/{folder}/window-closure.md records "
                             "its window: remove the entry and take the facts snapshot again")
                break
    return found


def catalog_queries(root: Path) -> dict[str, str]:
    """schema-facts.sql split into its named catalog reads."""
    try:
        text = (root / FACTS_DIR / "schema-facts.sql").read_text(encoding="utf-8")
    except OSError as exc:
        raise SourceError(f"cannot read schema-facts.sql: {exc}") from exc
    parts = QUERY_HEADER_RE.split(text)
    queries = {name: body.strip().rstrip(";") for name, body in zip(parts[1::2], parts[2::2])}
    if not queries:
        raise SourceError("schema-facts.sql names no '-- query:' block")
    return queries


def head_rows(root: Path, psql: list[str]) -> dict[str, list[dict]]:
    rows: dict[str, list[dict]] = {}
    for name, query in catalog_queries(root).items():
        sql = f"SELECT coalesce(json_agg(row_to_json(q)), '[]'::json) FROM (\n{query}\n) q;\n"
        try:
            done = subprocess.run(psql + ["-X", "-qAt", "-v", "ON_ERROR_STOP=1"], input=sql.encode("utf-8"),
                                  check=True, capture_output=True, timeout=120)
            rows[name] = json.loads(done.stdout)
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            raise SourceError(f"cannot read '{name}' from the database: {exc}") from exc
        if not rows[name]:
            raise SourceError(f"'{name}' returned no row: the database holds no schema to compare")
    return rows


def head_text(repo: Path, source_path: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(repo), "show", f"HEAD:{source_path}"],
                              check=True, capture_output=True).stdout.decode("utf-8")
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SourceError(f"cannot read {source_path} at HEAD of {repo}: {exc}") from exc


def head_facts(root: Path, bc_core: Path, psql: list[str]) -> dict:
    """The committed facts, with the state machine and the schema rows taken from the sources' heads."""
    facts = load_facts(root)
    code = facts["code"]
    code["contract_family_machine"] = parse_machine(head_text(bc_core, code["source_path"]), code["source_path"])
    facts["schema"].update(head_rows(root, psql))
    facts["checks"] = table_checks(facts["schema"])
    return facts


def run_verify_heads(root: Path, bc_core: Path, psql: list[str]) -> int:
    facts = head_facts(root, bc_core, psql)
    rendered = {FACTS_DOC: render_facts_doc(facts), MAP_DOC: render_map(facts)}
    found = agreement_findings(facts) + unlisted_findings(facts) + kind_findings(facts) + drift_findings(root, rendered)
    for line in found:
        print(line)
    if found:
        print(f"foundation-facts verify-heads: REFUSED ({len(found)} finding(s)). A source moved and the Foundation "
              "facts did not: take new snapshots, pin, write, and amend Foundation where it says otherwise.")
        return 1
    print(f"foundation-facts verify-heads: OK ({len(blocks_of(rendered[FACTS_DOC])[0])} sections equal their "
          "sources at head)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="RL-61 Foundation facts: write, pin, check.")
    ap.add_argument("command", choices=("write", "pin", "check", "verify-source", "verify-heads", "check-held"))
    ap.add_argument("--bc-core", type=Path, help="bc-core checkout for verify-source and verify-heads")
    ap.add_argument("--bc-db", type=Path, help="bc-db checkout for check-held")
    ap.add_argument("--psql", help="psql command and connection arguments, for verify-heads")
    ap.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    args = ap.parse_args(argv)
    actions = {"write": run_write, "pin": run_pin, "check": run_check}
    try:
        if args.command == "verify-source":
            if not args.bc_core:
                raise SourceError("verify-source needs --bc-core DIR")
            return run_verify_source(args.root.resolve(), args.bc_core.resolve())
        if args.command == "verify-heads":
            if not args.bc_core or not args.psql:
                raise SourceError("verify-heads needs --bc-core DIR and --psql CMD")
            return run_verify_heads(args.root.resolve(), args.bc_core.resolve(), shlex.split(args.psql))
        if args.command == "check-held":
            if not args.bc_db:
                raise SourceError("check-held needs --bc-db DIR")
            found = held_applied_findings(args.root.resolve(), args.bc_db.resolve())
            for line in found:
                print(f"held {line}")
            return 1 if found else 0
        return actions[args.command](args.root.resolve())
    except SourceError as exc:
        print(f"foundation-facts: source error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
