# okf-wiki — skill

Maintain an LLM-wiki-style knowledge base in **Google's Open Knowledge Format
(OKF v0.1)** inside your existing **Obsidian** vault, with a **raw → wiki**
pipeline: capture sources in `raw/`, distill and refine them into conformant OKF
concepts in `wiki/`. Vault I/O uses the **`obsidian` CLI** (kepano/obsidian-skills);
`wiki/index.md` is kept current by a small deterministic generator the agent runs.

```
okf-wiki/
├── SKILL.md                       # the skill (read by your agent)
├── README.md                      # this file
├── reference/
│   └── okf-v0.1-cheatsheet.md     # distilled OKF spec
└── scripts/
    └── okf_index.py               # deterministic index.md generator (stdlib; no Obsidian)
```

## Vault layout

```
YourVault/
├── (your existing notes …)        # untouched
├── raw/                           # staging: unrefined captures (NOT an OKF bundle)
│   └── archive/                   # optional: distilled sources
└── wiki/                          # the OKF bundle: refined concepts
    ├── index.md                   # generated
    ├── log.md
    ├── topics/ · playbooks/ · decisions/ · references/ …
```

`wiki/` is the OKF bundle — all OKF rules (frontmatter+`type`, relative links,
generated `index.md`, conformance) apply there. `raw/` is a plain staging folder:
not indexed, not conformance-checked, allowed to be messy. Defaults are at the
vault root; both are configurable.

## The raw → wiki pattern

1. **Capture** a source into `raw/` (defuddle URLs first), one file per source.
2. **Distill** it into `wiki/` concept(s) in your own words, citing the original
   source; mark the raw file `status: distilled`.
3. **Refine** over repeated passes — tighten, merge, split, cross-link, reconcile,
   deprecate; bump `timestamp` and log each pass. OKF has no merge semantics, so
   contradictions are flagged, not overwritten.
4. **Compact** — archive or delete fully-distilled raw files, then regenerate the
   wiki index.

## Prerequisite: kepano/obsidian-skills + a running Obsidian

The CLI talks to a live Obsidian instance, so Obsidian must be open for note
operations.

## How it works

- **Vault interaction goes through the loaded Obsidian skills** (kepano/obsidian-skills:
  obsidian-cli, obsidian-markdown, defuddle). The skill expresses intent (capture,
  distill, update a field, add a citation, prepend a log entry, cross-link…) and
  leaves the exact syntax to those skills, since their verbs/flags vary by version.
  Using Obsidian **backlinks** to audit relationships between concepts is
  recommended.
- **`wiki/index.md` is generated, not hand-written.** Run the generator whenever a
  concept is added, renamed, or removed (or its title/description changes):
  ```bash
  python3 scripts/okf_index.py wiki --okf-version 0.1
  ```
  It reads the bundle folder directly (no Obsidian, no network), writes a sorted,
  idempotent listing per directory, and only rewrites files that changed. `raw/`
  is never indexed.

## Validate (wiki/ only)

Read the `wiki/` files and confirm: every concept has a non-empty `type`;
non-root `index.md` files have no frontmatter; `log.md` is newest-first. For a
deterministic check, run Google's reference OKF validator over `wiki/`. `raw/` is
not validated.

## Notes

- `index.md` is for **progressive disclosure / navigation**, not search — there's no query engine behind it. Search comes from Obsidian (its own search),
  `grep`/`ripgrep`, or git.
- OKF is **format, not platform**: plain markdown + YAML frontmatter; no official "OKF CLI" — authoring is just writing files.
- v0.1 is a draft (no typed relationships or contradiction-merge), so the skill flags conflicts rather than overwriting.
