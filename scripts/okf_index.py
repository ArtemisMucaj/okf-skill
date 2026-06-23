#!/usr/bin/env python3
"""
okf_index.py — Deterministically (re)generate every index.md in an OKF bundle.

Reads the bundle folder directly (plain files on disk) — no Obsidian, no network,
no eval. Output is sorted and stable, so re-running with no content changes
produces no diff. Run it whenever you add, rename, or remove a concept.

For each directory it writes an index.md listing:
  - subdirectories (linked as `name/`)
  - concept files (linked by relative filename, with title + description pulled
    from their frontmatter)

index.md files carry NO frontmatter, except the bundle-root index.md, which keeps
(or is given) an `okf_version` declaration.

Usage:
  python okf_index.py wiki [--okf-version 0.1]

PyYAML is used if present; otherwise a built-in minimal parser handles the small
YAML subset OKF frontmatter uses.
"""
from __future__ import annotations
import os
import re
import sys
import argparse

RESERVED = {"index.md", "log.md"}

try:
    import yaml  # type: ignore
    _HAVE_YAML = True
except Exception:
    _HAVE_YAML = False


def split_frontmatter(text):
    if not text.startswith("---"):
        return None, text
    lines = text.splitlines(keepends=True)
    if lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "".join(lines[1:i]), "".join(lines[i + 1:])
    return None, text


def parse_fm(fm):
    if fm is None:
        return {}
    if _HAVE_YAML:
        try:
            d = yaml.safe_load(fm)
            return d if isinstance(d, dict) else {}
        except Exception:
            return {}
    d = {}
    for line in fm.splitlines():
        if line.startswith(" ") or not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_\-]+)\s*:\s*(.*)$", line)
        if m:
            d[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return d


def concept_meta(path):
    try:
        fm, _ = split_frontmatter(open(path, encoding="utf-8").read())
    except Exception:
        return {}
    return parse_fm(fm)


def title_for(meta, filename):
    t = meta.get("title")
    if t:
        return str(t)
    stem = os.path.splitext(filename)[0]
    return stem.replace("-", " ").replace("_", " ").strip().title()


def build_index(dirpath, bundle_root, okf_version):
    is_root = os.path.abspath(dirpath) == os.path.abspath(bundle_root)
    subdirs, concepts = [], []
    for name in sorted(os.listdir(dirpath)):
        if name.startswith("."):
            continue
        full = os.path.join(dirpath, name)
        if os.path.isdir(full):
            subdirs.append(f"* [{name}/]({name}/)")
        elif name.endswith(".md") and name not in RESERVED:
            meta = concept_meta(full)
            title = title_for(meta, name)
            desc = meta.get("description", "")
            line = f"* [{title}]({name})"
            if desc:
                line += f" - {desc}"
            concepts.append(line)

    out = []
    if is_root:
        ver = okf_version
        if ver is None:
            existing = os.path.join(dirpath, "index.md")
            if os.path.exists(existing):
                fm, _ = split_frontmatter(open(existing, encoding="utf-8").read())
                ver = parse_fm(fm).get("okf_version")
        if ver:
            out += ["---", f'okf_version: "{ver}"', "---", ""]

    heading = os.path.basename(os.path.abspath(dirpath)) or "Bundle"
    out.append(f"# {heading.replace('-', ' ').replace('_', ' ').title()}")
    out.append("")
    if subdirs:
        out += ["## Subdirectories", ""] + subdirs + [""]
    if concepts:
        out += ["## Concepts", ""] + concepts + [""]
    return "\n".join(out).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description="Generate OKF index.md files.")
    ap.add_argument("bundle")
    ap.add_argument("--okf-version", default=None)
    args = ap.parse_args()
    if not os.path.isdir(args.bundle):
        print(f"not a directory: {args.bundle}", file=sys.stderr)
        sys.exit(2)

    written = 0
    for root, _d, _f in os.walk(args.bundle):
        rel_dir = os.path.relpath(root, args.bundle)
        if rel_dir != "." and any(p.startswith(".") for p in rel_dir.split(os.sep)):
            continue
        target = os.path.join(root, "index.md")
        new = build_index(root, args.bundle, args.okf_version)
        old = open(target, encoding="utf-8").read() if os.path.exists(target) else None
        rel = os.path.relpath(target, args.bundle)
        if new != old:
            open(target, "w", encoding="utf-8").write(new)
            print(f"updated {rel}")
            written += 1

    print(f"done: {written} index.md file(s) changed")


if __name__ == "__main__":
    main()
