"""RL-56 (RUL-78c5f2): no script here has a dry-run mode or name. Documents and data are not scanned."""
from __future__ import annotations

import ast
import json
import pathlib
import re
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SELF = pathlib.Path(__file__).resolve().relative_to(ROOT).as_posix()
CODE = re.compile(r"\.(py|sh|zsh|js|mjs|cjs|ts|ya?ml)$|(^|/)package\.json$")
DRY_RUN = re.compile(r"dry[-_ ]?run", re.IGNORECASE)
# The scripts that change files: without --apply each must stop at its argument check.
ACTING = ("normalize_legacy_roots", "normalize_local_links", "repair_missing_links", "rewrite_migrated_links",
          "generate_source_references", "review_undecided", "sanitize_source_system_volatility", "sweep_frontmatter")


def naming(files: dict[str, str]) -> list[str]:
    """Paths whose name or text names a dry run. The workflow step that runs this check names it: that line is no mode."""
    def body(text: str) -> str:
        return "\n".join(line for line in text.split("\n") if "No dry-run mode or name" not in line and "test_rl56_" not in line)
    return sorted(p for p, text in files.items() if p != SELF and (DRY_RUN.search(p) or DRY_RUN.search(body(text))))


def scripts() -> dict[str, str]:
    listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, text=True, check=True).stdout
    paths = [p for p in listed.split("\0") if CODE.search(p) and (ROOT / p).is_file()]
    return {p: (ROOT / p).read_text(encoding="utf-8", errors="replace") for p in paths}


# ---- The closed set of act verbs, flags and switches (RL-56 p6, p12). ----
# Every script that takes input or holds a verb, flag or switch is listed in REGISTER with exactly the verbs, flags and environment
# switches it reads today. A new flag, verb, switch or script, by any name, is refused until it is reviewed and added there; a name
# that only shows what an act would do is refused in the register itself. The same reading as the node checks of bc-infra,
# bc-exchange and bc-external-audit (tools/rl56-no-dry-run.check.cjs).
REGISTER = "tools/act-verbs.register.json"
SHOW_ONLY = re.compile(r"dry[-_ ]?run|preview|no[-_]?writes?(?!-fetch-head)|what[-_]?if|pretend|show[-_]?only", re.IGNORECASE)
# A write that is skipped under another word is a show-only mode too, wherever a script names it.
SHOW_ONLY_NAME = re.compile(r"no[-_]?writes?(?!-fetch-head)|what[-_]?if|show[-_]?only|pretend", re.IGNORECASE)
FLAG = re.compile(r"^--?[A-Za-z][\w-]*(?==|$)")
WORD = re.compile(r"^[A-Za-z][\w-]*$")
UPPER = re.compile(r"^[A-Z][A-Z0-9_]*$")
TYPEOF = re.compile(r"\btypeof\s+[\w$.?\[\]'\"]+\s*$")
JS_STR = re.compile(r"""(['"`])((?:\\.|(?!\1)[^\\\n])*)\1""")
PY_STR = re.compile(r"""[rRbBuUfF]{0,2}('''[\s\S]*?'''|\"\"\"[\s\S]*?\"\"\"|'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*")""")
PY_LIT = r"""[rRbBuUfF]{0,2}(?:'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*")"""
STR_AT = re.compile(r"""(['"`])(?:\\.|(?!\1)[^\\])*\1""")
SH_KEPT = set("HOME PATH PWD OLDPWD IFS OPTARG OPTIND LINENO RANDOM SECONDS BASH_SOURCE BASH_REMATCH PIPESTATUS FUNCNAME EUID UID PPID "
              "OSTYPE BASH_VERSION ZSH_VERSION REPLY MATCH".split())
TAKES_INPUT = {"js": re.compile(r"process\.argv|process\.env|\bargv\b"), "py": re.compile(r"sys\.argv|argparse|os\.environ|getenv\(|\bargv\b"),
               "sh": re.compile(r"\$\{?[1-9@*#]|getopts")}


def _tokens() -> dict[str, set[str]]:
    return {"verbs": set(), "flags": set(), "env": set()}


def _put(t: dict[str, set[str]], s: str) -> None:
    """A literal goes in as a flag (its name before any `=`) or a verb; anything else is not a mode name."""
    flag = FLAG.match(s)
    if flag:
        t["flags"].add(flag.group(0))
    elif WORD.match(s):
        t["verbs"].add(s)


def _py_text(lit: str) -> str:
    return re.sub(r"('''|\"\"\"|'|\")$", "", re.sub(r"^[rRbBuUfF]*('''|\"\"\"|'|\")", "", lit))


def _closing(text: str, at: int) -> int:
    """Index of the bracket that closes the one at `at`, skipping quoted strings; -1 when it does not close."""
    close = {"{": "}", "[": "]", "(": ")"}[text[at]]
    depth, j = 0, at
    while j < len(text):
        skip = STR_AT.match(text, j) if text[j] in "\"'`" else None
        if skip:
            j = skip.end()
            continue
        if text[j] == text[at]:
            depth += 1
        elif text[j] == close:
            depth -= 1
            if depth == 0:
                return j
        j += 1
    return -1


def _top_keys(body: str) -> list[str]:
    """The keys at the top level of an object or dict body."""
    parts, depth, start, j = [], 0, 0, 0
    while j < len(body):
        skip = STR_AT.match(body, j) if body[j] in "\"'`" else None
        if skip:
            j = skip.end()
            continue
        if body[j] in "{[(":
            depth += 1
        elif body[j] in "}])":
            depth -= 1
        elif body[j] == "," and depth == 0:
            parts.append(body[start:j])
            start = j + 1
        j += 1
    parts.append(body[start:])
    found = (re.match(r"""^(?:(['"])([^'"]+)\1|([A-Za-z_$][\w$-]*))\s*(?::|\(|,|$)""", re.sub(r"(//|#).*$", "", p, flags=re.M).strip())
             for p in parts)
    return [k for k in (m.group(2) or m.group(3) for m in found if m) if WORD.match(k)]


def _dispatch_keys(t, text: str, opener: re.Pattern, looked_up) -> None:
    """Dispatch maps: an object or dict held in a name that is looked up by a value, not by a literal."""
    for m in opener.finditer(text):
        if not looked_up(m.group(1)).search(text):
            continue
        at = m.end() - 1
        end = _closing(text, at)
        if end > at:
            t["verbs"].update(_top_keys(text[at + 1:end]))


def _member_words(t, text: str) -> None:
    """Words in an array tested by membership: inline (`[...].includes(x)`) or through the name that holds it."""
    tested = {m.group(1) or m.group(2) for m in re.finditer(r"\b([A-Za-z_$][\w$]*)\s*\.\s*(?:includes|indexOf|has|some|find)\(|new Set\(\s*([A-Za-z_$][\w$]*)", text)}
    for m in re.finditer(r"(?:\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:new Set\(\s*)?)?\[", text):
        at = m.end() - 1
        end = _closing(text, at)
        inline = m.group(1) is None and re.match(r"\s*\.\s*(?:includes|indexOf)\(", text[end + 1:end + 40]) is not None
        if end < 0 or not (inline or m.group(1) in tested):
            continue
        t["verbs"].update(s.group(2) for s in JS_STR.finditer(text[at + 1:end]) if WORD.match(s.group(2)))


def js_tokens(text: str) -> dict[str, set[str]]:
    t = _tokens()
    for m in JS_STR.finditer(text):
        if FLAG.match(m.group(2)):
            _put(t, m.group(2))
    for m in re.finditer(r"""\bcase\s+(['"`])([^'"`\n]+)\1\s*:""", text):
        _put(t, m.group(2))
    for m in re.finditer(r"""[!=]==?\s*(['"`])([A-Za-z][\w-]*)\1|(['"`])([A-Za-z][\w-]*)\3\s*[!=]==?""", text):
        if not (m.group(2) and TYPEOF.search(text[max(0, m.start() - 60):m.start()])):
            _put(t, m.group(2) or m.group(4))
    for m in re.finditer(r"""\.(?:includes|indexOf|has|startsWith)\(\s*(['"`])([A-Za-z][\w-]*)\1""", text):
        _put(t, m.group(2))
    _member_words(t, text)
    _dispatch_keys(t, text, re.compile(r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:Object\.freeze\(\s*)?\{"),
                   lambda n: re.compile(rf"""\b{re.escape(n)}\s*\[\s*(?![`'"\d])|Object\.hasOwn\(\s*{re.escape(n)}\b|\bin\s+{re.escape(n)}\b"""))
    for m in re.finditer(r"""\benv\s*(?:\.\s*([A-Za-z_]\w*)|\[\s*(['"`])([A-Za-z_]\w*)\2\s*\])""", text):
        t["env"].add(m.group(1) or m.group(3))
    for m in re.finditer(r"\{([^{}]*)\}\s*=\s*(?:process\.)?env\b", text):
        names = (re.sub(r"=.*", "", k.split(":")[0]).strip() for k in m.group(1).split(","))
        t["env"].update(n for n in names if re.match(r"^[A-Za-z_]\w*$", n))
    return t


def py_tokens(text: str) -> dict[str, set[str]]:
    t = _tokens()

    def words(s: str) -> None:
        for m in PY_STR.finditer(s):
            _put(t, _py_text(m.group(1)))

    for m in PY_STR.finditer(text):
        if FLAG.match(_py_text(m.group(1))):
            _put(t, _py_text(m.group(1)))
    for m in re.finditer(rf"add_parser\(\s*({PY_LIT})|[!=]=\s*({PY_LIT})|({PY_LIT})\s*[!=]=", text):
        words(m.group(1) or m.group(2) or m.group(3))
    for m in re.finditer(rf"^\s*case\s+({PY_LIT}(?:\s*\|\s*{PY_LIT})*)\s*(?:if\b[^:]*)?:", text, re.M):
        words(m.group(1))
    for m in re.finditer(r"(?:\bchoices\s*=\s*|\bin\s+)([\[({])", text):
        at = m.end() - 1
        end = _closing(text, at)
        if end > at:
            words(text[at + 1:end])
    _dispatch_keys(t, text, re.compile(r"^\s*([A-Za-z_]\w*)\s*(?::[^=\n]*)?=\s*\{", re.M),
                   lambda n: re.compile(rf"""\b{n}\s*(?:\[\s*(?![\d'"])|\.get\(\s*(?![\d'"]))|\bin\s+{n}\b"""))
    for m in re.finditer(rf"(?:environ\.get\(|environ\[|getenv\(|environ\.setdefault\()\s*({PY_LIT})|({PY_LIT})\s+(?:not\s+)?in\s+(?:os\.)?environ\b", text):
        t["env"].add(_py_text(m.group(1) or m.group(2)))
    return t


def _arm_words(t, seg: str) -> None:
    """The patterns of one case arm, `a|--b)`, each a flag or a verb."""
    arm = re.match(r"^\s*\(?\s*([^\s()#][^()]*?)\s*\)", seg)
    if not arm or re.search(r"^(esac|in)\b|\$\(", arm.group(1)):
        return
    for a in arm.group(1).split("|"):
        _put(t, re.sub(r"""^["']|["']$""", "", a.strip()))


def sh_tokens(text: str) -> dict[str, set[str]]:
    """Shell: case arms, test comparisons, getopts letters, defaulted expansions and upper-case names the file reads but never sets."""
    t = _tokens()
    code = "\n".join(re.sub(r"(^|\s)#.*$", r"\1", line) for line in text.split("\n"))
    depth = 0
    for line in code.split("\n"):
        depth += len(re.findall(r"(?:^|[\s;(])case\s.+?\sin(?:\s|$)", line))
        rest = re.sub(r"^.*\bcase\s.+?\sin(\s+|$)", "", line)
        for seg in re.split(r";;&?|;&", rest) if depth > 0 else []:
            _arm_words(t, seg)
        depth -= len(re.findall(r"(?:^|[\s;])esac\b", line))
    for m in re.finditer(r"""\s(?:==?|!=)\s+["']?(--?[A-Za-z][\w-]*|[A-Za-z][\w-]*)["']?(?=[\s\];)]|$)""", code, re.M):
        _put(t, m.group(1))
    for m in re.finditer(r"""\bgetopts\s+["']?:?([A-Za-z:]+)""", code):
        t["flags"].update(f"-{c}" for c in m.group(1).replace(":", ""))
    t["env"].update(n for n in re.findall(r"\$\{([A-Za-z_]\w*)(?::?[-+?=])", code) if UPPER.match(n))
    assigned = {a or b for a, b in re.findall(r"(?:^|[\s;(&|])(?:(?:export|local|declare|typeset|readonly)(?:\s+-\w+)*\s+)?([A-Za-z_]\w*)\+?=|\b(?:read(?:\s+-\w+)*|for)\s+([A-Za-z_]\w*)", code, re.M)}
    t["env"].update(n for n in re.findall(r"\$\{?([A-Z][A-Z0-9_]*)\b", code) if n not in assigned and n not in SH_KEPT)
    return t


def package_tokens(text: str) -> dict[str, set[str]]:
    """package.json: its script names are entry points."""
    t = _tokens()
    try:
        t["verbs"].update(json.loads(text).get("scripts", {}))
    except ValueError:
        t["verbs"].add("unreadable-package-json")
    return t


def language_of(path: str, text: str) -> str | None:
    if re.search(r"(^|/)package\.json$", path):
        return "package"
    if re.search(r"\.(js|cjs|mjs|ts)$", path) or re.match(r"^#!.*\bnode\b", text):
        return "js"
    if path.endswith(".py") or re.match(r"^#!.*\bpython", text):
        return "py"
    if re.search(r"\.(sh|zsh|bash)$", path) or re.match(r"^#!.*\b(ba|z|da)?sh\b", text):
        return "sh"
    return None


EXTRACT = {"js": js_tokens, "py": py_tokens, "sh": sh_tokens, "package": package_tokens}


def act_tokens(files: dict[str, str], exempt=lambda path, text: False) -> dict[str, dict[str, list[str]]]:
    """What each script reads today: the shape the register holds. Scripts with no verb, flag or switch and no input are left out,
    and so is a file this check already exempts by its recorded bytes (`exempt`): it is held by those bytes, not by the register."""
    out = {}
    for path, text in sorted(files.items()):
        lang = language_of(path, text)
        if not lang or path == SELF or _is_test(path) or exempt(path, text):
            continue
        t = {k: sorted(v) for k, v in EXTRACT[lang](text).items()}
        if any(t.values()) or (lang in TAKES_INPUT and TAKES_INPUT[lang].search(text)):
            out[path] = t
    return out


def register_findings(found: dict, register: dict) -> list[str]:
    """Every difference between what the scripts read and what the register lists, and every register name that only shows."""
    findings, listed = [], register.get("scripts", {})
    for path, t in found.items():
        if path not in listed:
            findings.append(f"{path}: not in {REGISTER} (reads {json.dumps(t)})")
            continue
        for kind in ("verbs", "flags", "env"):
            want = set(listed[path].get(kind, []))
            extra = [x for x in t[kind] if x not in want]
            gone = sorted(want - set(t[kind]))
            if extra:
                findings.append(f"{path}: {kind} not in the register: {', '.join(extra)}")
            if gone:
                findings.append(f"{path}: {kind} in the register but no longer read: {', '.join(gone)}")
    findings += [f"{p}: in {REGISTER} but not a script that reads input" for p in listed if p not in found]
    findings += [f"{p}: the register lists a show-only mode: {x}" for p, t in listed.items()
                 for k in ("verbs", "flags", "env") for x in t.get(k, []) if SHOW_ONLY.search(x)]
    return findings


def read_register() -> dict:
    return json.loads((ROOT / REGISTER).read_text("utf-8"))


def show_only_named(files: dict[str, str]) -> list[str]:
    return sorted(p for p, text in files.items() if p != SELF and not _is_test(p) and SHOW_ONLY_NAME.search(text))


def planted_register_findings() -> list[bool]:
    """Each planted breach on a registered script, and a new script, gives at least one finding."""
    base = ("ops/a/cli.mjs", "const v = process.argv[2];\nif (v === 'apply' && process.argv.includes('--force')) go();\n")
    register = {"scripts": act_tokens(dict([base]))}
    plants = ["if (process.argv.includes('--preview')) look();", "const VERBS = { apply: go, noWrite: look };\nVERBS[v]();",
              'if (process.env.NO_WRITE === "1") return;', "if (v === 'apply' && process.argv.includes('--keep')) go();"]
    results = [register_findings(act_tokens(dict([base])), register) == []]
    results += [register_findings(act_tokens({base[0]: f"{base[1]}{p}\n"}), register) != [] for p in plants]
    renamed = {"ops/a/look.mjs": "if (process.argv[2] === 'survey') console.error(plan());\n"}
    results.append(any("look.mjs: not in" in f for f in register_findings(act_tokens({**dict([base]), **renamed}), register)))
    return results


def _is_test(path: str) -> bool:
    return re.search(r"(^|/)tests?/|(^|/)test_[^/]*\.py$|\.test\.", path) is not None


EXEMPT = lambda path, text: False  # noqa: E731
REGISTER_FLOOR = 40


class Rl56(unittest.TestCase):
    def test_no_script_builds_or_names_a_dry_run(self) -> None:
        files = scripts()
        self.assertGreater(len(files), 40)
        self.assertEqual(naming(files), [])

    def test_a_planted_flag_option_name_and_path_are_refused(self) -> None:
        planted = {"a.sh": "case $1 in --dry-run) ;; esac", "b.py": "DRY_RUN = True", "c.py": "def f(dry_run=False): ...",
                   "d.py": "# a dry run of the load", "dry_run/e.py": "x = 1"}
        self.assertEqual(naming(planted), sorted(planted))

    def test_every_acting_script_requires_apply(self) -> None:
        # Read, never run: a script that lost its guard would rewrite this tree.
        for name in ACTING + ("docs_control_common",):
            calls = [n for n in ast.walk(ast.parse((ROOT / "scripts" / "docs-control" / f"{name}.py").read_text("utf-8")))
                     if isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == "--apply"]
            if not calls:  # it takes the shared parser
                self.assertIn("parse_apply_args(__doc__)", (ROOT / "scripts" / "docs-control" / f"{name}.py").read_text("utf-8"), name)
                continue
            for call in calls:
                required = {k.arg: getattr(k.value, "value", None) for k in call.keywords}.get("required")
                self.assertIs(required, True, f"{name}: --apply is not required")

    def test_every_script_reads_only_what_the_register_lists(self) -> None:
        found = act_tokens(scripts(), EXEMPT)
        self.assertGreater(len(found), REGISTER_FLOOR)
        self.assertEqual(register_findings(found, read_register()), [])

    def test_no_script_names_a_skipped_write_under_another_word(self) -> None:
        self.assertEqual(show_only_named(scripts()), [])

    def test_planted_flag_verb_switch_script_and_widened_flags_are_refused(self) -> None:
        self.assertTrue(all(planted_register_findings()))

    def test_planted_shell_and_python_forms_are_read_and_the_register_refuses_a_show_only_name(self) -> None:
        sh = sh_tokens('case "$1" in\n  --apply|-a) go ;;\n  noWrite) ;;\nesac\n[ "$2" = --keep ] && k=1\n[[ -n ${NO_WRITE:-} ]] && exit 0\ngetopts "vq:" o\n')
        self.assertEqual(sorted(sh["flags"]), ["--apply", "--keep", "-a", "-q", "-v"])
        self.assertTrue("noWrite" in sh["verbs"] and "NO_WRITE" in sh["env"])
        py = py_tokens('p.add_argument("--preview")\nsub.add_parser("survey")\nif args.mode == "noWrite": pass\nos.environ.get("NO_WRITE")\nACTS = {"apply": go}\nACTS[name]()\n')
        self.assertTrue({"--preview"} <= py["flags"] and {"survey", "noWrite", "apply"} <= py["verbs"] and "NO_WRITE" in py["env"])
        entry = {"verbs": ["apply", "noWrite"], "flags": ["--preview"], "env": ["DRY_RUN"]}
        findings = register_findings({"tools/a.sh": entry}, {"scripts": {"tools/a.sh": entry}})
        self.assertEqual(len([f for f in findings if "show-only mode" in f]), 3)
        self.assertEqual(show_only_named({"tools/b.py": "def write(f, no_write=False):\n    if no_write: return\n"}), ["tools/b.py"])


if __name__ == "__main__":
    unittest.main()
