#!/usr/bin/env python3
"""Validate skills/*.md against the rules in skills/README.md.

On pull requests, set PR_AUTHOR (GitHub login) and CHANGED_FILES
(newline-separated paths) to require the PR author in `author` of each
added or changed skill.

Allowed use cases, modules and title prefixes are read from the README's
"## Allowed use cases", "## Allowed modules" and "## Allowed title prefixes"
lists, so the README is the single source of truth. Standard library only.
"""
import datetime
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / "skills"
README = SKILLS / "README.md"


def readme_list(text, heading):
    m = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        sys.exit(f"README.md: section '## {heading}' not found")
    return set(re.findall(r"^- `([^`]+)`\s*$", m.group(1), re.M))


def readme_prefixes(text):
    """Map each allowed title prefix to its use case (None for any use case)."""
    m = re.search(r"^## Allowed title prefixes\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        sys.exit("README.md: section '## Allowed title prefixes' not found")
    out = {}
    for p, uc in re.findall(r"^- `([^`]+)` \((.+?)\)\s*$", m.group(1), re.M):
        u = re.fullmatch(r"`([^`]+)`", uc)
        out[p] = u.group(1) if u else None
    return out


def words(s):
    """Lowercase words, camelCase split, trailing plural 's' dropped."""
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in re.findall(r"[a-z0-9]+", s.lower())]


def check_title(title, fm, prefixes, modules):
    m = re.fullmatch(r"([A-Za-z]+(?:-[A-Za-z]+)*) - (\S.*)", title)
    if not m:
        return ["Title must be 'Prefix - Name' (see README 'Skill titles')"], None
    errs, name = [], m.group(2)
    use_cases, mods = fm.get("use_cases") or [], fm.get("modules") or []
    module_keys = {}
    for mod in modules:
        k = mod.replace(" ", "")
        module_keys[k + "Module"] = mod
        if k.endswith("s"):
            module_keys[k[:-1] + "Module"] = mod
    nw = " ".join(words(name))
    for p in m.group(1).split("-"):
        if p in prefixes:
            uc = prefixes[p]
            if uc and uc not in use_cases:
                errs.append(f"Title prefix '{p}' needs use case '{uc}' in use_cases")
            check = p
        elif p in module_keys:
            if module_keys[p] not in mods:
                errs.append(f"Title prefix '{p}' needs module '{module_keys[p]}' in modules")
            check = p[: -len("Module")]
        else:
            errs.append(f"Title prefix '{p}' is not an allowed title prefix or '<Module>Module' (see README)")
            continue
        pw = " ".join(words(check))
        if re.search(rf"\b{re.escape(pw)}\b", nw):
            errs.append(f"Title name repeats its prefix '{p}'; drop the repeated word")
    return errs, name


def parse_front_matter(text):
    """Parse the YAML subset used here: scalars, string lists, and lists of flat mappings."""
    if not text.startswith("---\n"):
        return None, "missing YAML front matter at top of file"
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, "unterminated YAML front matter"
    data, key = {}, None
    for n, line in enumerate(text[4:end].splitlines(), 2):
        if not line.strip():
            continue
        top = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
        item_kv = re.match(r"^\s+-\s+([A-Za-z_]+):\s*(.*)$", line)
        item = re.match(r"^\s+-\s+(.*)$", line)
        cont = re.match(r"^\s{3,}([A-Za-z_]+):\s*(.*)$", line)
        lst = data.get(key) if key else None
        if top:
            key, val = top.group(1), top.group(2).strip()
            data[key] = val.strip("\"'") if val else []
        elif item_kv and isinstance(lst, list):
            lst.append({item_kv.group(1): item_kv.group(2).strip().strip("\"'")})
        elif item and isinstance(lst, list):
            lst.append(item.group(1).strip().strip("\"'"))
        elif cont and isinstance(lst, list) and lst and isinstance(lst[-1], dict):
            lst[-1][cont.group(1)] = cont.group(2).strip().strip("\"'")
        else:
            return None, f"front matter line {n} not understood: {line!r}"
    return data, None


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") + ".md"


LOGIN = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})"


def vtuple(v):
    return tuple(int(x) for x in v.split("."))


def check_tests(tests, current_version):
    errs, keys, last = [], {"date", "version", "model", "tokens"}, None
    if not isinstance(tests, list) or not tests or not all(isinstance(t, dict) for t in tests):
        return ["'tests' must be a non-empty list of entries with date, version, model, tokens"]
    for i, t in enumerate(tests, 1):
        where = f"tests entry {i}"
        if set(t) != keys:
            missing, extra = keys - set(t), set(t) - keys
            if missing:
                errs.append(f"{where}: missing {', '.join(sorted(missing))}")
            if extra:
                errs.append(f"{where}: unknown key(s) {', '.join(sorted(extra))}")
        try:
            d = datetime.date.fromisoformat(t.get("date", ""))
            if d > datetime.date.today():
                errs.append(f"{where}: date is in the future")
            if last and d < last:
                errs.append(f"{where}: entries must be oldest first; add new tests at the end")
            last = d
        except ValueError:
            errs.append(f"{where}: date '{t.get('date', '')}' must be YYYY-MM-DD")
        v = t.get("version", "")
        if not re.fullmatch(r"\d+\.\d+", v):
            errs.append(f"{where}: version '{v}' must be MAJOR.MINOR")
        elif isinstance(current_version, str) and re.fullmatch(r"\d+\.\d+", current_version) and vtuple(v) > vtuple(current_version):
            errs.append(f"{where}: version {v} is higher than the skill version {current_version}")
        if not t.get("model", "").strip():
            errs.append(f"{where}: model must not be empty")
        if not re.fullmatch(r"[1-9]\d*", t.get("tokens", "")):
            errs.append(f"{where}: tokens '{t.get('tokens', '')}' must be a positive whole number without separators")
    return errs


def check(path, use_cases, modules, prefixes, pr_author=None):
    errs = []
    text = path.read_text(encoding="utf-8")
    fm, err = parse_front_matter(text)
    if err:
        return [err]

    for k in ("author", "version", "use_cases"):
        if k not in fm or fm[k] in ("", []):
            errs.append(f"required field '{k}' missing or empty")
    author = fm.get("author")
    if isinstance(author, str) and author:
        logins = [a.strip() for a in author.split(",")]
        if not all(re.fullmatch(LOGIN, a) for a in logins):
            errs.append(f"author '{author}' must be GitHub login(s), comma-separated")
        elif pr_author and pr_author.lower() not in (a.lower() for a in logins):
            errs.append(f"author must include the pull request author '{pr_author}'")
    if isinstance(fm.get("version"), str) and not re.fullmatch(r"\d+\.\d+", fm["version"]):
        errs.append(f"version '{fm['version']}' must be MAJOR.MINOR, e.g. 1.0")
    for k, allowed in (("use_cases", use_cases), ("modules", modules)):
        val = fm.get(k)
        if val is None:
            continue
        if not isinstance(val, list):
            errs.append(f"'{k}' must be a list")
            continue
        for v in val:
            if v not in allowed:
                errs.append(f"{k} value '{v}' not in README allowed list")
    if "tests" in fm:
        errs += check_tests(fm["tests"], fm.get("version"))
    status = fm.get("status")
    if status is not None:
        if status not in ("draft", "production"):
            errs.append(f"status '{status}' must be 'draft' or 'production'")
        elif status == "production" and not fm.get("tests"):
            errs.append("status 'production' requires at least one 'tests' entry")
    unknown = set(fm) - {"author", "version", "status", "modules", "use_cases", "tests"}
    if unknown:
        errs.append(f"unknown front matter field(s): {', '.join(sorted(unknown))}")

    t = re.search(r"^# Title\n+```text\n(.+?)\n```", text, re.M)
    if not t:
        errs.append("'# Title' with a ```text block not found")
    else:
        title = t.group(1).strip()
        terrs, name = check_title(title, fm, prefixes, modules)
        errs += terrs
        if name and path.name != slug(name):
            errs.append(f"filename must be '{slug(name)}' to match the Title's name part")
    if not re.search(r"^## Description\n+```text\n.+?\n```", text, re.M | re.S):
        errs.append("'## Description' with a ```text block not found")
    body = re.search(r"^## Skill\n+(`{3,})markdown\n(.+)\n\1\s*$", text, re.M | re.S)
    if not body:
        errs.append("'## Skill' with a closed ```markdown block at end of file not found")
    else:
        bv = re.match(r"# ([^\n]+)\n\nSkill version: (\S+)\n", body.group(2))
        if not bv:
            errs.append("'## Skill' block must start with '# <title>', a blank line, then 'Skill version: X.Y'")
        else:
            if t and bv.group(1).strip() != t.group(1).strip():
                errs.append(f"'## Skill' heading '# {bv.group(1).strip()}' must match the Title '{t.group(1).strip()}'")
            if bv.group(2) != fm.get("version"):
                errs.append(f"'Skill version: {bv.group(2)}' in the skill body does not match front matter version '{fm.get('version')}'")
    pos = [text.find(h) for h in ("\n# Title", "\n## Description", "\n## Skill")]
    if -1 not in pos and pos != sorted(pos):
        errs.append("sections must appear in order: Title, Description, Skill")
    return errs


def main():
    rt = README.read_text(encoding="utf-8")
    use_cases, modules = readme_list(rt, "Allowed use cases"), readme_list(rt, "Allowed modules")
    prefixes = readme_prefixes(rt)
    files = sorted(p for p in SKILLS.glob("*.md") if p.name != "README.md")
    pr_author = os.environ.get("PR_AUTHOR", "").strip() or None
    changed = {Path(c).name for c in os.environ.get("CHANGED_FILES", "").split() if c.startswith("skills/")}
    failed = 0
    for p in files:
        errs = check(p, use_cases, modules, prefixes, pr_author if p.name in changed else None)
        if errs:
            failed += 1
            for e in errs:
                print(f"::error file=skills/{p.name}::{e}")
                print(f"skills/{p.name}: {e}", file=sys.stderr)
    print(f"{len(files)} skill(s) checked, {failed} with errors")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
