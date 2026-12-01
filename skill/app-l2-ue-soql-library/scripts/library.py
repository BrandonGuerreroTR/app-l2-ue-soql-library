#!/usr/bin/env python3
"""SOQL library helper: lint, index, search and render team SOQL queries.

Library location (first match wins): --path argument or the SOQL_LIBRARY_PATH
environment variable. There is no bundled library: the queries live only in the
team's private repository.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

STATUSES = {"draft", "validated", "obsolete"}
COSTS = {"low", "medium", "high"}
PARAM_TYPES = {"id", "string", "date", "datetime", "number", "choice"}
REQUIRED_KEYS = ["id", "title", "question", "org", "domain", "tags", "objects",
                 "parameters", "cost", "status", "owner"]

SQL_FENCE = re.compile(r"```sql\s*\n(.*?)\n```", re.S)
PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
KEY_RE = re.compile(r"^([A-Za-z_][\w-]*):(?:\s+(.*))?$")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ID_RE = re.compile(r"^[a-zA-Z0-9]{15}(?:[a-zA-Z0-9]{3})?$")
DATE_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}Z)?|TODAY|YESTERDAY|"
    r"THIS_(WEEK|MONTH|QUARTER|YEAR)|LAST_(WEEK|MONTH|QUARTER|YEAR)|"
    r"(LAST|NEXT)_N_(DAYS|WEEKS|MONTHS|QUARTERS|YEARS):\d+)$")
NUM_RE = re.compile(r"^-?\d+(\.\d+)?$")
MARKER_RE = re.compile(r"\s*--@\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([A-Za-z0-9_|-]+)\s*$")
HARDCODED_ID = re.compile(r"'([a-zA-Z0-9]{15}|[a-zA-Z0-9]{18})'")
NON_ENGLISH = re.compile(
    "[\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00bf\u00a1\u00e3\u00f5\u00e7"
    "\u00e0\u00e8\u00ec\u00f2\u00f9\u00e2\u00ea\u00f4\u00fc"
    "\u00c1\u00c9\u00cd\u00d3\u00da\u00d1]")
STOPWORDS = {"the", "a", "an", "of", "for", "by", "per", "is", "are", "how", "what",
             "much", "many", "to", "in", "on", "and", "or", "my", "me", "show",
             "list", "get", "all", "with", "from", "that", "this", "i", "we"}


def library_path(arg):
    p = arg or os.environ.get("SOQL_LIBRARY_PATH")
    if not p:
        sys.exit("ERROR: no library configured. Set SOQL_LIBRARY_PATH to your clone of the "
                 "APP-L2-UE SOQL library repository, or pass --path.")
    root = Path(p).expanduser()
    if not (root / "queries").is_dir():
        sys.exit("ERROR: %s has no 'queries' folder. Check SOQL_LIBRARY_PATH." % root)
    return root


def parse_scalar(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def parse_value(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        return [parse_scalar(x) for x in inner.split(",")] if inner else []
    return parse_scalar(v)


def parse_frontmatter(block):
    data = {}
    lines = block.split("\n")
    i = 0
    while i < len(lines):
        raw = lines[i]
        if not raw.strip() or raw.lstrip().startswith("#"):
            i += 1
            continue
        if raw[0] in " \t":
            raise ValueError("unexpected indentation: %r" % raw)
        m = KEY_RE.match(raw.rstrip())
        if not m:
            raise ValueError("cannot parse line: %r" % raw)
        key, val = m.group(1), m.group(2)
        i += 1
        if val is not None and val.strip() != "":
            data[key] = parse_value(val)
            continue
        items = []
        while i < len(lines) and (not lines[i].strip() or lines[i][0] in " \t"):
            s = lines[i].strip()
            i += 1
            if not s or s.startswith("#"):
                continue
            if s.startswith("- "):
                rest = s[2:].strip()
                mm = KEY_RE.match(rest)
                if mm and not rest.startswith(("\"", "'")):
                    items.append({mm.group(1): parse_value(mm.group(2) or "")})
                else:
                    items.append(parse_scalar(rest))
            else:
                mm = KEY_RE.match(s)
                if not items or not isinstance(items[-1], dict) or not mm:
                    raise ValueError("cannot parse line: %r" % s)
                items[-1][mm.group(1)] = parse_value(mm.group(2) or "")
        data[key] = items if items else ""
    return data


def load_query(path):
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        raise ValueError("missing frontmatter block delimited by ---")
    meta = parse_frontmatter(m.group(1))
    fences = SQL_FENCE.findall(m.group(2))
    return meta, fences, text


def query_files(root):
    return sorted((root / "queries").glob("*.md"))


def lint_file(path, root):
    errors, warnings = [], []
    try:
        meta, fences, text = load_query(path)
    except Exception as exc:
        return ["cannot parse file: %s" % exc], [], None, None

    for key in REQUIRED_KEYS:
        if key not in meta:
            errors.append("missing required field: %s" % key)
    if errors:
        return errors, warnings, meta, None

    qid = meta["id"]
    if not isinstance(qid, str) or not SLUG_RE.match(qid):
        errors.append("id must be a lowercase slug like 'milestone-remaining-budget'")
    elif qid != path.stem:
        errors.append("id '%s' must match the file name '%s'" % (qid, path.stem))

    for key in ("org", "domain"):
        if not isinstance(meta[key], str) or not SLUG_RE.match(meta[key]):
            errors.append("%s must be a lowercase slug like 'glis2e' or 'psa'" % key)

    for key in ("title", "question", "owner"):
        if not isinstance(meta[key], str) or not meta[key].strip():
            errors.append("%s must be a non-empty string" % key)
    for key in ("tags", "objects"):
        if not isinstance(meta[key], list) or not meta[key]:
            errors.append("%s must be a non-empty list like [a, b]" % key)
    if meta["cost"] not in COSTS:
        errors.append("cost must be one of: %s" % ", ".join(sorted(COSTS)))
    if meta["status"] not in STATUSES:
        errors.append("status must be one of: %s" % ", ".join(sorted(STATUSES)))
    if meta["status"] == "validated":
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(meta.get("validated_on", ""))):
            errors.append("validated queries need validated_on: YYYY-MM-DD")
        if str(meta["owner"]).strip().lower() == "unassigned":
            errors.append("validated queries need a real owner")

    params = meta["parameters"]
    declared = []
    if params == "":
        params = []
    if not isinstance(params, list):
        errors.append("parameters must be a list (use 'parameters: []' for none)")
        params = []
    for p in params:
        if not isinstance(p, dict) or "name" not in p:
            errors.append("each parameter needs a name")
            continue
        name = p["name"]
        declared.append(name)
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", name):
            errors.append("invalid parameter name: %s" % name)
        if p.get("type") not in PARAM_TYPES:
            errors.append("parameter %s: type must be one of %s" % (name, ", ".join(sorted(PARAM_TYPES))))
        if not str(p.get("description", "")).strip():
            errors.append("parameter %s: description is required" % name)
        if p.get("type") == "choice":
            opts = p.get("options")
            if not isinstance(opts, list) or not opts:
                errors.append("parameter %s: choice parameters need options: [a, b, c]" % name)
            elif "default" in p and p["default"] not in opts:
                errors.append("parameter %s: default must be one of its options" % name)

    if len(fences) != 1:
        errors.append("the body must contain exactly one ```sql fenced block (found %d)" % len(fences))
        sql = None
    else:
        sql = fences[0].strip()
        if not re.match(r"^SELECT\s", sql, re.I):
            errors.append("SOQL must start with SELECT (library is read-only)")
        if ";" in sql:
            errors.append("remove ';' from the SOQL")
        pmap = {p["name"]: p for p in params if isinstance(p, dict) and "name" in p}
        marked = set()
        for line in sql.split("\n"):
            if "--" not in line:
                continue
            mm = MARKER_RE.search(line)
            if not mm:
                errors.append("comments are not allowed in SOQL; only '--@ param=value' markers: %r" % line.strip())
                continue
            pname, pvals = mm.group(1), mm.group(2).split("|")
            spec = pmap.get(pname)
            if not spec or spec.get("type") != "choice":
                errors.append("marker uses '%s', which is not a declared choice parameter" % pname)
                continue
            marked.add(pname)
            for v in pvals:
                if v not in (spec.get("options") or []):
                    errors.append("marker value '%s' is not an option of parameter %s" % (v, pname))
        used = set(PLACEHOLDER.findall(sql)) | marked
        for name in sorted(used - set(declared)):
            errors.append("placeholder {{%s}} is not declared in parameters" % name)
        for name in sorted(set(declared) - used):
            errors.append("parameter '%s' is declared but never used" % name)
        if HARDCODED_ID.search(PLACEHOLDER.sub("X", sql)):
            warnings.append("possible hardcoded Salesforce Id in SOQL; use a parameter instead")

    scan = "\n".join(l for l in text.split("\n") if not l.startswith("owner:"))
    if NON_ENGLISH.search(scan):
        errors.append("non-English characters found; the library must be written in English")
    return errors, warnings, meta, sql


def collect(root):
    entries, seen = [], {}
    for path in query_files(root):
        errors, warnings, meta, sql = lint_file(path, root)
        if meta and "id" in meta:
            if meta["id"] in seen:
                errors.append("duplicate id also used in %s" % seen[meta["id"]])
            else:
                seen[meta["id"]] = path
        entries.append({"path": path, "errors": errors, "warnings": warnings,
                        "meta": meta, "sql": sql})
    return entries


def cmd_lint(args):
    root = library_path(args.path)
    entries = collect(root)
    bad = 0
    for e in entries:
        rel = e["path"].relative_to(root)
        for msg in e["errors"]:
            print("ERROR   %s: %s" % (rel, msg))
        for msg in e["warnings"]:
            print("WARNING %s: %s" % (rel, msg))
        bad += bool(e["errors"])
    print("%d queries checked in %s, %d with errors" % (len(entries), root, bad))
    return 1 if bad else 0


def cmd_index(args):
    root = library_path(args.path)
    entries = collect(root)
    valid = [e for e in entries if not e["errors"]]
    skipped = [e for e in entries if e["errors"]]
    groups = {}
    for e in valid:
        m = e["meta"]
        groups.setdefault((m["org"], m["domain"]), []).append(m)
    out = ["# SOQL Library Index", "",
           "Generated by the app-l2-ue-soql-library skill (library.py index). Do not edit by hand.", ""]
    for (org, domain) in sorted(groups):
        out.append("## %s / %s" % (org, domain))
        out.append("")
        for m in sorted(groups[(org, domain)], key=lambda x: x["id"]):
            out.append("- `%s` | %s | cost: %s | %s -- %s | tags: %s" % (
                m["id"], m["status"], m["cost"], m["title"], m["question"],
                ", ".join(m["tags"])))
        out.append("")
    with open(root / "INDEX.md", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out))
    print("INDEX.md written with %d queries" % len(valid))
    for e in skipped:
        print("SKIPPED %s (run lint)" % e["path"].relative_to(root))
    return 1 if skipped else 0


def tokens(s):
    return [t for t in re.findall(r"[a-z0-9_]+", s.lower()) if t not in STOPWORDS]


def score(meta, terms):
    fields = [(3, meta["title"]), (3, meta["question"]), (3, " ".join(meta["tags"])),
              (2, " ".join(meta["objects"])), (1, meta["id"].replace("-", " ")),
              (1, str(meta.get("notes", ""))), (1, str(meta.get("description", "")))]
    total = 0
    for term in terms:
        for weight, text in fields:
            toks = tokens(text)
            if term in toks:
                total += weight
            elif any(t.startswith(term) or term.startswith(t) for t in toks if len(t) > 3 and len(term) > 3):
                total += weight / 2.0
    return total


def cmd_search(args):
    root = library_path(args.path)
    terms = tokens(" ".join(args.terms))
    results = []
    for e in collect(root):
        if e["errors"]:
            continue
        m = e["meta"]
        if m["status"] == "obsolete" and not args.include_obsolete:
            continue
        if args.org and m["org"] != args.org:
            continue
        s = score(m, terms)
        if s >= 1.5:
            results.append((s, m, e["path"]))
    results.sort(key=lambda r: (-r[0], r[1]["id"]))
    if not results:
        print("No matching queries.")
        return 0
    for s, m, path in results[:args.limit]:
        print("%.1f  %s  [%s/%s]  status=%s cost=%s" % (s, m["id"], m["org"], m["domain"], m["status"], m["cost"]))
        print("      %s -- %s" % (m["title"], m["question"]))
        print("      file: %s" % path)
    return 0


def apply_markers(sql, meta, values):
    chosen = {}
    for p in meta["parameters"] if isinstance(meta["parameters"], list) else []:
        if p.get("type") != "choice":
            continue
        val = values.get(p["name"], p.get("default"))
        if val is None or str(val) == "":
            raise ValueError("missing parameter: %s (%s)" % (p["name"], p.get("description", "")))
        val = str(val)
        if val not in p.get("options", []):
            raise ValueError("parameter %s must be one of: %s" % (p["name"], ", ".join(p.get("options", []))))
        chosen[p["name"]] = val
    kept = []
    for line in sql.split("\n"):
        mm = MARKER_RE.search(line)
        if mm:
            if chosen.get(mm.group(1)) not in mm.group(2).split("|"):
                continue
            line = MARKER_RE.sub("", line)
        kept.append(line)
    return "\n".join(kept)


def render_sql(meta, sql, values):
    out = apply_markers(sql, meta, values)
    for p in meta["parameters"] if isinstance(meta["parameters"], list) else []:
        name, ptype = p["name"], p["type"]
        if ptype == "choice":
            continue
        val = values.get(name, p.get("default"))
        if val is None or str(val) == "":
            raise ValueError("missing parameter: %s (%s)" % (name, p.get("description", "")))
        val = str(val)
        if ptype == "id" and not ID_RE.match(val):
            raise ValueError("parameter %s must be a 15 or 18 character Salesforce Id" % name)
        if ptype == "date" and not DATE_RE.match(val):
            raise ValueError("parameter %s must be YYYY-MM-DD or a SOQL date literal" % name)
        if ptype == "datetime":
            if not DATE_RE.match(val):
                raise ValueError("parameter %s must be YYYY-MM-DD, YYYY-MM-DDTHH:MM:SSZ or a SOQL date literal" % name)
            if re.match(r"^\d{4}-\d{2}-\d{2}$", val):
                val += "T00:00:00Z"
        if ptype == "number" and not NUM_RE.match(val):
            raise ValueError("parameter %s must be numeric" % name)
        if ptype == "string":
            val = val.replace("\\", "\\\\").replace("'", "\\'")
        out = re.sub(r"\{\{\s*%s\s*\}\}" % re.escape(name), lambda _m: val, out)
    return out


def cmd_render(args):
    root = library_path(args.path)
    values = {}
    for kv in args.param or []:
        if "=" not in kv:
            print("ERROR: --param must look like name=value", file=sys.stderr)
            return 2
        k, v = kv.split("=", 1)
        values[k] = v
    for e in collect(root):
        if e["meta"] and e["meta"].get("id") == args.id:
            if e["errors"]:
                print("ERROR: query has lint errors; run lint", file=sys.stderr)
                return 1
            try:
                soql = render_sql(e["meta"], e["sql"], values)
            except ValueError as exc:
                print("ERROR: %s" % exc, file=sys.stderr)
                return 1
            m = e["meta"]
            print(json.dumps({
                "id": m["id"], "org": m["org"], "status": m["status"], "cost": m["cost"],
                "owner": m["owner"], "validated_on": m.get("validated_on", ""),
                "notes": m.get("notes", ""), "soql": soql}, indent=2))
            return 0
    print("ERROR: no query with id '%s'" % args.id, file=sys.stderr)
    return 1


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--path", help="library folder (default: $SOQL_LIBRARY_PATH)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lint").set_defaults(fn=cmd_lint)
    sub.add_parser("index").set_defaults(fn=cmd_index)
    s = sub.add_parser("search")
    s.add_argument("terms", nargs="+")
    s.add_argument("--limit", type=int, default=5)
    s.add_argument("--org")
    s.add_argument("--include-obsolete", action="store_true")
    s.set_defaults(fn=cmd_search)
    r = sub.add_parser("render")
    r.add_argument("id")
    r.add_argument("--param", action="append", help="name=value (repeatable)")
    r.set_defaults(fn=cmd_render)
    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
