# draw-diagram — a Claude Code skill

Author, iterate on, and render diagrams using **D2 as the semantic source of
truth**, shipping a polished SVG as the deliverable. The `.d2` file owns what the
diagram *means*; the rendered image is a build artifact that is checked against
it, never hand-edited into canon.

This README is the operator's guide: what the skill produces, how it stores it,
what it expects from your project, and how to install it. The full working
practice lives in [`SKILL.md`](SKILL.md); the deep reference material is in
[`references/`](references/).

> **D2 is the home tool, but the house style, the semantic-parity check, and the
> presentation-render pipeline now span three formats — Mermaid, PlantUML, and
> D2.** A project that authors most diagrams in Mermaid (e.g. for GitHub inline
> rendering) and reaches for PlantUML or D2 only when needed can still share **one**
> palette and run the **same** checks across all of them. The workflow is
> *format-first*: improve the diagram in its own tool with the shared house style,
> ship that if it clears the bar, and escalate to a crafted **presentation render**
> only when it doesn't (and only after asking). See
> [`references/presentation-render.md`](references/presentation-render.md) for the
> cross-tool detail and [One house style across the three tools](#one-house-style-across-the-three-tools) below.

---

## What it produces (the artifacts)

Each diagram is a **folder of role-named files**, not a loose pair. Running `ls`
on the folder is meant to brief you completely:

```
diagrams/
  _style/
    style.d2                 # shared house style — ONE copy, imported by every diagram
  ingest-pipeline/
    architecture.d2          # semantic source of truth (purpose/audience/scope header)
    presentation.py          # generator that emits the SVG — present only if one was used
    presentation.svg         # the shipped deliverable; carries a source-hash manifest
```

| File | Role | Commit? |
|------|------|---------|
| `architecture.d2` | semantic source — decides what the diagram means | **yes** |
| `_style/style.d2` | shared visual language (D2 classes/vars) | **yes**, once |
| `presentation.py` | generator (a small pure-stdlib script that writes the SVG) | **yes**, if used |
| `presentation.svg` | the deliverable; build output, stamped with its sources | **yes** |
| `*.preview.png`, raw D2 renders, composites | throwaway scratch for eyeballing | **no — gitignore** |

Two findings shaped this:

- **The deliverable SVG is both a deliverable and an un-regenerable source.** A
  semantic check proves it matches the `.d2`'s nodes and edges, but it captures
  *none* of the layout/aesthetic decisions — those exist only in the SVG (or its
  generator). So it must be committed; you can't rebuild it from the `.d2` alone.
- **A generator is often the real source.** Faced with a non-trivial diagram, the
  model tends to write a small Python script that *emits* the SVG (a node table, a
  palette, draw helpers) rather than hand-authoring `<path>` data — because that
  turns coordinate bookkeeping into code and makes iteration a one-line edit. When
  that happens, `presentation.py` is a **source artifact you keep**, not scratch.
  Edit it in place (no `rev2` copies — git holds history); the SVG is its output.

## Freshness guard

The committed SVG embeds a manifest of the sha256 of every input that determined
it — the `.d2`, the imported style, and the generator if any:

```
<!-- d2diag-sources
  architecture.d2        sha256:…
  ../_style/style.d2     sha256:…
  presentation.py        sha256:…
-->
```

This is **content-based on purpose.** Git does not preserve mtimes, so "the render
is older than its source" is meaningless after a clone — only a recorded hash
survives. Verify with one dependency-free command:

```
python3 ${CLAUDE_SKILL_DIR}/references/freshness.py check diagrams/ingest-pipeline/presentation.svg
```

It re-hashes the recorded sources and names any that drifted. Because it's pure
stdlib and needs no `d2`, it drops cleanly into a pre-commit hook or CI later.
(`freshness.py stamp <svg> <source>…` writes/updates the manifest; the generator
may write the manifest itself in the same format.)

---

## One house style across the three tools

The palette is defined **once**, in [`references/tokens.json`](references/tokens.json),
and fanned out to every tool by [`references/build-style.py`](references/build-style.py).
A diagram never invents colours; it maps its own domains onto generic slots, or tags
elements with a named role. Re-run `build-style.py` after editing `tokens.json` and
every generated file below updates together.

`tokens.json` holds three things:

- **`schemes`** — coordinated colour sets `scheme1..scheme6` (+ `external`, `neutral`),
  plus an optional project-supplied `domains` layer holding the REUSABLE domain names. A
  diagram tags a domain where the concept recurs, or a scheme where it does not; that choice is its *only* styling
  choice.
- **`roles`** — named semantic kinds (`svc`, `actor`, `decision`, `store`, `queue`,
  `source`, `process`, `artefact`, `infra`, `group`). Each carries a colour (a `slot`
  reference so it can't drift, or explicit hex) and a `shape`.
- **`edges`** — semantic connection kinds (`flow`, `human`, `publish`, `serve`, `weak`).

`build-style.py` generates, from those, one palette per format:

| Generated file | Tool | Applied by |
|------|------|-----------|
| `palette.d2` | D2 | `...@palette` then `{ class: admin }` |
| `style.d2` *(generated)* | D2 | `...@style` then `{ class: actor }` — the **role** vocabulary, with shapes |
| `palette.mmd` | Mermaid | paste the `classDef` block, then `class n admin` |
| `palette.css` | Mermaid | `mmdc -C palette.css` — no `classDef` in the `.mmd`; nodes just carry `class n admin` |
| `palette.puml` | PlantUML | `!include palette.puml` then `<<admin>>` |
| `palette.c4.puml` | C4-PlantUML | `!include` then `$tags="admin"` (+ `AddRelTag` for edges) |
| `roles.md` | all three | the cross-tool cheat sheet: each role's per-tool node syntax + shape fallbacks |

**Colour is fully exchangeable across the three tools** (a `source` node is the same
green in D2, Mermaid, and PlantUML). **Shape is set at the node** in Mermaid/PlantUML
(their styling can't set it) and the tools don't share every shape — Mermaid has no
`person` or `queue`, PlantUML has no `diamond` element — so `roles.md` gives the
per-tool node syntax and names the fallbacks.

### Offline C4-PlantUML and elk layout (vendored)

For the richer PlantUML look — coloured actor-cards, cylinders, nested box-in-box —
`references/c4/` **vendors C4-PlantUML** (the `C4_Container`/`C4_Context`/`C4` include
chain + `LICENSE`/`VENDOR.md`). A diagram `!include`s `c4/C4_Container.puml` then
`palette.c4.puml` and renders with `-DRELATIVE_INCLUDE=1`, so the C4 files resolve
locally and the render needs **no network**. `palette.c4.puml` also retags the C4
stock element defaults to house-neutral, so an untagged element renders neutral, not
C4-blue. (In a project, the same files are vendored under the house-style folder, so
a repo diagram imports `../_style/c4/…`.) `references/mermaid-elk.json` is the Mermaid
elk-renderer config (`mmdc -c mermaid-elk.json`) for when dagre's layout is too
tangled — kept as a file so no `%%{init}%%` directive sits in the `.mmd`. Reaching for
C4 vs a `.py` generator is covered in `references/presentation-render.md`.

### Presentation generators share their glyphs

When a presentation render is produced by a `.py` generator, **every shape and edge
comes from one shared library, [`references/glyphs.py`](references/glyphs.py)** (which
pulls colour/font from the same `tokens.json`) — a generator never hand-rolls its own
`<path>` cloud or `<polygon>` hexagon, the same drift risk as hard-coding hex. Import
what you need (`from glyphs import …`); the primitives are:

- **Nodes:** `card` (the roomy left-aligned house card; `datastore`→cylinder,
  `actor`→person icon inside, `stack`→offset copies for a `multiple`/artefact,
  `dash`→external), `c4_box` (the compact centre-aligned C4 card, `datastore`/`stack`
  too), `hexagon` (process), `cloud` (infra), `actor_node` (standalone outline actor),
  `boundary` (`[system]` box), `person` (the icon), `legend` (auto-sized), `text`.
- **Edges:** `edge(…, role=)` takes an edge role (`human`/`publish`/`serve`/`flow`/…)
  and pulls its colour, width, dash and label colour from `tokens.json`; `markers([roles])`
  emits the matching arrowheads (fixed size — they don't balloon on bold edges).

Colour is passed IN as a resolved style dict (`TOK["roles"][name]` or
`SCHEMES["schemeN"]` / `DOMAINS["admin"]`); glyphs never maps domains itself. Shape = kind (hexagon =
process, cloud = infra, cylinder = store, stack = multiple); the crafted look —
especially the human icon — is identical across every render and changes in one place.
If a shape you need is missing, ADD it to `glyphs.py` (and re-vendor) rather than
inlining it in one generator.

### Keeping both a native and a presentation render

When you keep both, name every file with the **format infix** so a diagram's
D2/Mermaid/PlantUML variants coexist and each records its tool:
`<name>-improved.<fmt>` is the improved (colour-free) source, `<name>-improved.<fmt>.svg`
is the format-improved **native** render (the tool draws it), `<name>-improved.<fmt>.py`
is the presentation generator, and `<name>-improved.<fmt>.py.svg` is the **presentation**
render it emits. The skill never overwrites the original `<name>.<fmt>` (or its render)
and never deletes/renames the user's files — it advises the manual rename instead.
(PlantUML strips the `.puml` on output, so its native render must be renamed from
`<name>-improved.svg` to `<name>-improved.puml.svg`.)

---

## What the skill expects from your project

### Where diagrams live → `CLAUDE.md` (optional)

The skill defaults to a `diagrams/` folder at the repo root. **If your project
keeps diagrams somewhere else, say so in the project's `CLAUDE.md`** — it's
already loaded into Claude's context every session, so this costs zero extra
tool calls and needs no config file or parser. Add a short block **only if you
differ from the defaults**:

```markdown
## Diagrams
- Diagrams live in src/content/patterns/<slug>/   (default is diagrams/)
- Shared D2 style: src/styles/diagram-style.d2 — new diagrams import it.
```

That's the entire contract. Nothing else in `CLAUDE.md` is required.

**Optional: split ship/source layout.** By default a diagram's source and its
shipped SVG sit in the same folder. If your publish step copies a *ship surface
by directory* (e.g. a public repo pulls a pattern folder and must never pick up
source artifacts), you can separate them — the deliverable at the ship root, the
source quarantined in a sibling `<slot>-source/` folder. Declare it with three
more lines, **only if you want the split**:

```markdown
## Diagrams
- Shipped diagram SVGs live at patterns/<id-slug>/   (default: beside the source)
- Diagram source lives in <slot>-source/ subfolders under the same root.
- Files inside a source folder echo the slot: <slot>.d2, <slot>.py, <slot>.d2.svg.
```

When a deliverable directory holds more than one diagram they're named by **slot**
(`architecture.svg`, `data-flow.svg`), not by the one-per-folder role-name
(`presentation.svg`). See "Diagram unit on disk" in `SKILL.md` for the full layout.

### Where the style lives → the `.d2` import (no config)

You do **not** configure the style path anywhere global. Each `.d2` declares its
own style with a relative import it needs in order to compile at all:

```d2
...@../../_style/style        # or wherever your shared style sits
```

The skill reads the style location straight from that line, and the freshness
manifest records it by hash. This is why the shared `style.d2` can live anywhere
reachable by a relative import — including a `src/styles/` shared across many
docs, in a different subtree from the diagrams themselves.

### Working directory

For *editing* an existing diagram, the skill leans on the path you point it at
(or the current working directory). It does not scan or guess. "Branch, revise a
diagram, open a PR" is just your normal git workflow wrapped around the file
edits — orthogonal to how the skill resolves paths.

---

## Dependencies

| Tool | Needed for | Required? |
|------|-----------|-----------|
| `d2` | rendering and the semantic equivalence check | **yes** — hard requirement |
| `rsvg-convert` (or `resvg`, Inkscape; `cairosvg` as no-sudo fallback) | rasterizing a crafted SVG to a PNG you can eyeball | effectively yes for the presentation path |
| `uv` | running a `presentation.py` generator with a pinned interpreter | recommended, not required (`python3` works) |
| `python3` | the bundled `freshness.py` / `check-presentation.py` / `build-style.py` (pure stdlib) | yes (any 3.x) |
| `mmdc` (`@mermaid-js/mermaid-cli`) | rendering a **Mermaid** source to SVG (`mmdc -b white`) | only when a diagram is authored in Mermaid |
| `plantuml` (+ Java, Graphviz `dot`) | rendering a **PlantUML** source to SVG | only when a diagram is authored in PlantUML |

The parity check (`check-presentation.py`) reads Mermaid/PlantUML **source text**, so
it needs neither `mmdc` nor `plantuml` — those are required only to *render* those
formats' native SVGs. The skill's **own scripts are bundled** and need no install —
only the external binaries above are system prerequisites. There is no manifest to declare them;
the skill's preflight (Step 0) detects what's missing and hands you a single
install message. Install guides: [`d2`](https://d2lang.com/tour/install/),
[`uv`](https://docs.astral.sh/uv/), and `librsvg2-bin` (`apt`/`brew`) for
`rsvg-convert`.

---

## Installing the skill

Bundled scripts are referenced via `${CLAUDE_SKILL_DIR}`, which resolves to the
skill's own directory regardless of where it's installed — so the scripts travel
with it:

**Install the built subset, not this directory.** `./build.sh` assembles `SKILL.md`
plus the shipped `references/` into `dist/draw-diagram/`; this source tree also holds
tests and other dev-only material that should not travel. It is deliberately
kept out of `~/.claude/skills/` so the skill never auto-triggers while it is being
worked on.

- **Personal:** `./build.sh` then copy `dist/draw-diagram/` to `~/.claude/skills/draw-diagram/`.
- **Project:** `./build.sh /path/to/project` installs into that repo's `.claude/skills/draw-diagram/`.
- **Plugin (this repo):** rebuild into `../skills/draw-diagram/` — see
  [`../README.md`](../README.md). Users then get it via
  `/plugin install draw-diagram@claude-goodies`.

The `allowed-tools` declaration in `SKILL.md`'s frontmatter pre-approves the
commands the skill runs (`d2`, `python3`, `uv`, a rasterizer), so they don't
prompt for permission while the skill is active.

> When working with a team, pin the `d2` version (and fonts) — render output
> drifts with both.

---

## Repository layout

```
SKILL.md                          # the practice: the full workflow Claude follows
README.md                         # this file
references/
  tokens.json                     # THE single source of the palette (cat slots + roles + edges)
  build-style.py                  # generates every palette below from tokens.json
  style.d2                        # GENERATED — the D2 role vocabulary (...@style)
  palette.d2                      # GENERATED — D2 generic cat slots (...@palette)
  palette.mmd / palette.css       # GENERATED — Mermaid classDef block / external stylesheet (mmdc -C)
  palette.puml / palette.c4.puml  # GENERATED — PlantUML <style> stereotypes / C4 tags
  roles.md                        # GENERATED — cross-tool role cheat sheet (per-tool node syntax)
  style.md                        # the house visual language, documented
  glyphs.py                       # shared SVG glyph library for presentation .py generators
                                  #   (person, card, c4_box, hexagon, cloud, actor_node,
                                  #    boundary, legend + role-coloured edge/markers)
  c4/                             # VENDORED C4-PlantUML (C4_Container/Context/… + LICENSE)
                                  #   — !include + -DRELATIVE_INCLUDE=1 renders C4 offline
  mermaid-elk.json                # Mermaid elk-renderer config (mmdc -c) — keeps the .mmd clean
  state-machine.d2                # GENERATED — D2 state-machine class vocabulary (...@state-machine)
  presentation-render.md          # the format-first workflow + AI-presentation contract, check, iteration
  check-presentation.py           # semantic-equivalence guard — D2, PlantUML AND Mermaid sources
  freshness.py                    # content-hash freshness guard (stamp + check)
  state-machines.md               # state-machine modelling convention
tests/                            # cold-context test diagrams and harness output
```

> The `palette.*`, `style.d2`, and `roles.md` files are **generated** — do not
> hand-edit them; edit `tokens.json` and re-run `build-style.py`.
