# OKF v0.1 cheatsheet

Open Knowledge Format v0.1 — published by Google Cloud, 2026-06-12.
Canonical spec: https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md
Apache-2.0. "If you can `cat` a file, you can read OKF; if you can `git clone` a repo, you can ship it."

## Mental model
- **Bundle** = a directory tree of markdown files. The unit of distribution.
- **Concept** = one markdown file = one unit of knowledge.
- **Concept ID** = file path minus `.md` (`tables/users.md` → `tables/users`).
- **Frontmatter** = YAML block delimited by `---` at the top.
- **Body** = everything after the frontmatter; free-form markdown.
- **Link** = standard markdown link between concepts (relationship is implied by prose).
- **Citation** = link to an external source backing a claim.

## Frontmatter fields
| Field        | Status      | Notes |
|--------------|-------------|-------|
| `type`       | REQUIRED    | non-empty string; not centrally registered; consumers must tolerate unknown values |
| `title`      | recommended | display name; consumers may derive from filename if absent |
| `description`| recommended | one sentence; used in index entries and previews |
| `resource`   | optional    | canonical URI of the underlying asset; omit for abstract ideas |
| `tags`       | optional    | YAML list of short strings |
| `timestamp`  | optional    | ISO 8601 datetime of last meaningful change |
| (extensions) | optional    | any producer key; consumers preserve and don't reject |

## Conventional body headings
`# Schema` (columns/fields) · `# Examples` (usually fenced code) · `# Citations` (numbered external sources).
Producers SHOULD favor structural markdown (headings, lists, tables) over prose.

## Cross-linking (§5)
- Absolute (bundle-relative): `/tables/customers.md` — spec-recommended (stable when files move).
- Relative: `./other.md`, `../tables/orders.md` — also supported.
- Links are untyped directed edges; relationship kind comes from prose.
- Broken links are tolerated (may be not-yet-written knowledge).

## Reserved filenames (§3.1, §6, §7)
- `index.md` — directory listing for progressive disclosure. **No frontmatter**, except the bundle-root `index.md` may declare only `okf_version: "0.1"`.
- `log.md` — change history. Date headings `## YYYY-MM-DD`, **newest first**; entries are prose with a conventional leading bold word (`**Update**`, `**Creation**`, `**Deprecation**`).
- All other `.md` files are concepts.

## Conformance (§9) — what a validator must enforce
A bundle is conformant iff:
1. Every non-reserved `.md` file has a parseable YAML frontmatter block.
2. Every frontmatter block has a non-empty `type`.
3. `index.md` / `log.md` follow §6 / §7 when present.

Consumers MUST NOT reject a bundle for: missing optional fields · unknown `type`
values · unknown extra keys · broken cross-links · missing `index.md`. The
permissive model is intentional so bundles survive growth, refactoring, and
agent generation.

## Versioning (§11)
`<major>.<minor>`. Minor = backward-compatible additions. Major = breaking
changes (renamed required fields / reserved filenames). A bundle may declare its
target version via `okf_version` in the root `index.md` frontmatter (the only
place frontmatter is allowed in an index file).

## Minimal conformant concept
```
---
type: Concept
---
# Anything
```
Everything beyond `type` is optional.
