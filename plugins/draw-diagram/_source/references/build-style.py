#!/usr/bin/env python3
"""Generate per-tool house-style palettes from tokens.json — the single source of
truth for the shared, domain-agnostic colour palette.

tokens.json holds two layers, plus an external style and neutrals:

  * `schemes` — the colour layer. Each entry (scheme1..schemeN) is one coordinated
    visual identity: `fill`, `stroke`, `text`, and `tint`, where `tint` is the same
    identity applied to an enclosing frame. Names carry no meaning by design.
  * `domains` — the semantic layer, optional and project-specific. Each entry names
    a recurring concept and points at a scheme: `{"admin": {"scheme": "scheme1"}}`.
    A domain is a REFERENCE, never its own colour, so the two cannot drift.

Both layers are emitted identically, so a diagram tags whichever reads better —
`$tags="admin"` where the concept recurs across diagrams, `$tags="scheme2"` for
vocabulary local to one diagram. This emits the SAME palette for each renderer so
one edit recolours everything:

  * palette.d2   — D2 classes:      `...@palette`  then  `{ class: admin }`
  * palette.mmd  — Mermaid classDef: paste in,      then `class node admin`  (or `:::admin`)
  * palette.css  — Mermaid EXTERNAL stylesheet: `mmdc -C palette.css` (no classDef pasted;
                   the .mmd just tags nodes `class node admin` and carries zero colour)
  * palette.puml — PlantUML <style>: `!include palette.puml`, then `<<admin>>`

SVG generators instead load tokens.json directly. Re-run this after editing
tokens.json so every palette (and every diagram that imports one) stays in sync.
Pure stdlib.  Usage: python3 build-style.py [outdir]
"""
import json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
# Args: an optional positional OUTDIR and an optional `--tokens <path>`. A
# project with its own house style points --tokens at its tokens.json and OUTDIR
# at where its palettes should land, so one generator serves the skill's own
# defaults AND a repo's house style. Both default to this script's directory.
_args = sys.argv[1:]
tokens_path = os.path.join(here, "tokens.json")
outdir = here
_positional = []
_i = 0
while _i < len(_args):
    if _args[_i] == "--tokens" and _i + 1 < len(_args):
        tokens_path = _args[_i + 1]
        _i += 2
    else:
        _positional.append(_args[_i])
        _i += 1
if _positional:
    outdir = _positional[0]
with open(tokens_path, encoding="utf-8") as _tf:
    tok = json.load(_tf)
if "schemes" not in tok and "categories" in tok:
    sys.exit(
        f"{tokens_path}: this tokens.json still uses the old `categories` key.\n"
        "Rename it to `schemes`, rename its entries to scheme1..schemeN, and rename any\n"
        "`slot` reference key to `scheme`. Domain names move to a new `domains` section."
    )
schemes = tok["schemes"]
domains = tok.get("domains", {})
ext = tok["external"]
neu = tok["neutral"]
roles = tok.get("roles", {})
edges = tok.get("edges", {})
sm = tok.get("state_machine", {})

# Fail loudly on a domain pointing at a scheme that does not exist. Silence here would
# surface as an untagged element much later — an unknown tag renders with no colour and
# no warning in every one of the three tools.
for _name, _spec in domains.items():
    _target = _spec.get("scheme")
    if _target not in schemes:
        sys.exit(
            f"{tokens_path}: domain '{_name}' references scheme '{_target}', which is not "
            f"defined. Known schemes: {', '.join(schemes)}."
        )

# Every scheme, plus every domain resolved to its scheme's colours. The emit loops below
# iterate over this, so a domain gets exactly what a scheme gets in each of the five
# palettes — one colour, two names, and no second definition to drift.
paints = {**schemes, **{n: schemes[s["scheme"]] for n, s in domains.items()}}


def _ref(spec):
    """Resolve a `scheme` reference (never drifts) against schemes, or `external`."""
    return ext if spec["scheme"] == "external" else schemes[spec["scheme"]]


def rcol(spec):
    """(fill, stroke, text) for a role — from a `scheme` reference or explicit colours."""
    if "scheme" in spec:
        s = _ref(spec)
        return s["fill"], s["stroke"], s["text"]
    return spec["fill"], spec["stroke"], spec["text"]


def ecol(spec):
    return _ref(spec)["stroke"] if "scheme" in spec else spec["stroke"]


def smcol(spec):
    """(fill, stroke, text) for a state-machine role. Like rcol, but the pseudostate
    dots (initial/final) carry no label, so text defaults to the stroke."""
    if "scheme" in spec:
        s = _ref(spec)
        return s["fill"], s["stroke"], s["text"]
    return spec["fill"], spec["stroke"], spec.get("text", spec["stroke"])


# How each canonical role SHAPE is authored per tool. Colour arrives via the generated
# class/tag; shape must be written at the node in Mermaid/PlantUML, and the three tools do
# not share every shape — the fallback + note make the mismatch explicit (see roles.md).
#           shape        d2 shape     mmd-open  mmd-close  puml kw      note
SHAPE = {
    "rectangle": ("rectangle", '["',  '"]',  "rectangle", ""),
    "person":    ("person",    '(["', '"])', "actor",     "Mermaid has no person shape → stadium fallback"),
    "cylinder":  ("cylinder",  '[("', '")]', "database",  ""),
    "diamond":   ("diamond",   '{"',  '"}',  "rectangle", "PlantUML has no diamond element → rectangle + colour"),
    "queue":     ("queue",     '[["', '"]]', "queue",     "Mermaid has no queue shape → subroutine fallback"),
    "hexagon":   ("hexagon",   '{{"', '"}}', "rectangle", "PlantUML has no hexagon → rectangle + colour"),
    "cloud":     ("cloud",     '["',  '"]',  "cloud",     "Mermaid has no cloud shape → rectangle + colour"),
}


def write(name, content):
    p = os.path.join(outdir, name)
    open(p, "w", encoding="utf-8").write(content)
    print(f"  wrote {os.path.basename(p)}")


# ---- D2 ----
d2 = ["# GENERATED from tokens.json by build-style.py — do not hand-edit.",
      "# Import with `...@palette`, then tag a node with a domain or a scheme:",
      "#   `x: X { class: scheme1 }`  — a domain name works the same way where one is defined.",
      "# Add `-store` for a datastore (double border).", "", "classes: {"]
def d2cls(n, c, store=False):
    r, db = (6, "; double-border: true") if store else (8, "")
    return (f'  {n}: {{ shape: rectangle; style: {{ fill: "{c["fill"]}"; stroke: "{c["stroke"]}"; '
            f'font-color: "{c["text"]}"; border-radius: {r}{db} }} }}')
for n, c in paints.items():
    d2 += [d2cls(n, c), d2cls(n + "-store", c, True)]
d2.append(f'  external: {{ shape: rectangle; style: {{ fill: "{ext["fill"]}"; '
          f'stroke: "{ext["stroke"]}"; font-color: "{ext["text"]}"; border-radius: 8; stroke-dash: 4 }} }}')
d2.append("}")
write("palette.d2", "\n".join(d2) + "\n")

# ---- Mermaid ----
mmd = ["%% GENERATED from tokens.json by build-style.py — do not hand-edit.",
       "%% Paste these classDef lines into a flowchart, then tag nodes: `class x scheme1` or `x:::scheme1`."]
for n, c in paints.items():
    mmd.append(f"classDef {n} fill:{c['fill']},stroke:{c['stroke']},color:{c['text']};")
mmd.append(f"classDef external fill:{ext['fill']},stroke:{ext['stroke']},color:{ext['text']},stroke-dasharray:4 3;")
mmd.append("%% --- named roles (semantic; colour only — pick the node shape via syntax, see roles.md) ---")
for n, spec in roles.items():
    f, s, t = rcol(spec)
    mmd.append(f"classDef {n} fill:{f},stroke:{s},color:{t};")
mmd.append("%% --- state-machine roles (stateDiagram-v2: paste these, then e.g. `class Idle state`;")
mmd.append("%%     `[*]` renders the initial/final pseudostates natively, so start/final are for D2 only) ---")
for n, spec in sm.items():
    f, s, t = smcol(spec)
    mmd.append(f"classDef {n} fill:{f},stroke:{s},color:{t};")
write("palette.mmd", "\n".join(mmd) + "\n")

# ---- Mermaid external stylesheet (mmdc -C palette.css; no classDef pasted into the .mmd) ----
css = ["/* GENERATED from tokens.json by build-style.py — do not hand-edit. */",
       "/* Mermaid: render with `mmdc -C palette.css` and tag nodes `class <id> scheme1` (or `:::scheme1`);",
       "   the .mmd then carries NO colour. Subgraphs: `class <id> frame` (neutral) or `frame-scheme1` (tinted). */"]
def css_node(sel, c, dash=False):
    # descendant (not child `>`) selector: mermaid nests the shape element at
    # different depths per shape (stadium/pill vs rect vs cylinder), so `>` misses some.
    d = "; stroke-dasharray:4 3 !important" if dash else ""
    return (f".{sel} rect, .{sel} polygon, .{sel} path "
            f"{{ fill:{c['fill']} !important; stroke:{c['stroke']} !important{d}; }}\n"
            f".{sel} .nodeLabel, .{sel} span, .{sel} p {{ color:{c['text']} !important; }}")
for n, c in paints.items():
    css.append(css_node(n, c))
css.append(css_node("external", ext, dash=True))
css.append(f".cluster.frame rect {{ fill:{neu['faint']} !important; stroke:{neu['border']} !important; "
           f"stroke-dasharray:6 4 !important; }}")
for n, c in paints.items():
    css.append(f".cluster.frame-{n} rect {{ fill:{c['tint']} !important; stroke:{c['stroke']} !important; "
               f"stroke-dasharray:6 4 !important; }}")
css.append("/* --- named roles (colour; shape author-chosen, see roles.md) --- */")
for n, spec in roles.items():
    f, s, t = rcol(spec)
    css.append(css_node(n, {"fill": f, "stroke": s, "text": t}))
css.append("/* --- state-machine roles (for stateDiagram-v2 via `mmdc -C`; inline classDef in palette.mmd is the primary path) --- */")
for n, spec in sm.items():
    f, s, t = smcol(spec)
    css.append(css_node(n, {"fill": f, "stroke": s, "text": t}))
write("palette.css", "\n".join(css) + "\n")

# ---- PlantUML (plain: <style> by stereotype) ----
pu = ["' GENERATED from tokens.json by build-style.py — do not hand-edit.",
      "' !include this file, then tag elements with the matching stereotype: rectangle \"X\" <<scheme1>>",
      "<style>"]
for n, c in paints.items():
    pu.append(f"  .{n} {{ BackgroundColor {c['fill']}; LineColor {c['stroke']}; FontColor {c['text']}; }}")
pu.append(f"  .external {{ BackgroundColor {ext['fill']}; LineColor {ext['stroke']}; FontColor {ext['text']}; }}")
for n, spec in roles.items():
    f, s, t = rcol(spec)
    pu.append(f"  .{n} {{ BackgroundColor {f}; LineColor {s}; FontColor {t}; }}")
pu.append("  ' --- state-machine roles: `state \"Idle\" as idle <<state>>`; [*] gives initial/final natively ---")
for n, spec in sm.items():
    f, s, t = smcol(spec)
    pu.append(f"  .{n} {{ BackgroundColor {f}; LineColor {s}; FontColor {t}; }}")
pu.append("</style>")
write("palette.puml", "\n".join(pu) + "\n")

# ---- C4-PlantUML (AddElementTag; gives box+person-icon via Person(), natively) ----
c4 = ["' GENERATED from tokens.json by build-style.py — do not hand-edit.",
      "' With C4_Container.puml included, !include this then pass $tags=\"scheme1\" (or a domain name) to Person()/Container()/etc.",
      "' C4 Person() draws a coloured BOX WITH A PERSON ICON inside — the house 'actor-card' form, natively."]

# House DEFAULTS: retag the C4 stock element styles so an UNTAGGED element renders
# in house colours (neutral card, house actor, house external, house group boundary,
# house edge) instead of stock C4 blue. UpdateElementStyle overrides the base style
# a C4_* file registered; it is included AFTER C4_Container.puml so these win.
# Tagging is still the FLOOR — these defaults only catch elements you forgot to tag.
actor_f, actor_s, actor_t = rcol(roles["actor"]) if "actor" in roles else (neu["faint"], neu["border"], neu["ink"])
group_f, group_s, group_t = rcol(roles["group"]) if "group" in roles else (neu["faint"], neu["border"], neu["muted"])
c4.append("' --- house defaults for UNtagged elements (override C4 stock blue) ---")
# base element default → house neutral card
for base in ("person",):
    c4.append(f'UpdateElementStyle("{base}", $bgColor="{actor_f}", $fontColor="{actor_t}", $borderColor="{actor_s}")')
for base in ("system", "container", "component"):
    c4.append(f'UpdateElementStyle("{base}", $bgColor="{neu["surface"]}", $fontColor="{neu["ink"]}", $borderColor="{neu["border"]}")')
# external elements → tokens.external
for base in ("external_person", "external_system", "external_container", "external_component"):
    c4.append(f'UpdateElementStyle("{base}", $bgColor="{ext["fill"]}", $fontColor="{ext["text"]}", $borderColor="{ext["stroke"]}")')
# boundaries → house group colours (bg default transparent; border+font carry the look)
c4.append(f'UpdateBoundaryStyle($bgColor="{group_f}", $fontColor="{group_t}", $borderColor="{group_s}")')
# relationships → house neutral edge
c4.append(f'UpdateRelStyle($textColor="{neu["edge"]}", $lineColor="{neu["edge"]}")')
c4.append("' --- role/domain tags (pass via $tags=\"...\"; these are the intended, tagged path) ---")

for n, c in paints.items():
    c4.append(f'AddElementTag("{n}", $bgColor="{c["fill"]}", $fontColor="{c["text"]}", $borderColor="{c["stroke"]}")')
c4.append(f'AddElementTag("external", $bgColor="{ext["fill"]}", $fontColor="{ext["text"]}", $borderColor="{ext["stroke"]}")')
# The scheme table as preprocessor JSON, plus ONE generic procedure. Declaring a LOCAL
# domain is then `$DOMAIN("legacy", "scheme4")` — the same shape a reusable domain has in
# tokens.json (`{"legacy": {"scheme": "scheme4"}}`), with the scheme named rather than
# baked into an identifier. It registers the name as both an element tag and a tinted
# boundary tag, so a local domain behaves exactly as a reusable one does.
c4.append("' --- declare a LOCAL domain: $DOMAIN(\"legacy\", \"scheme4\") ---")
_tbl = {n: {"bg": c["fill"], "fg": c["text"], "ln": c["stroke"], "tint": c["tint"]}
        for n, c in schemes.items()}
c4.append("!$SCHEMES = " + json.dumps(_tbl, separators=(",", ":")))
c4.append("!procedure $DOMAIN($name, $scheme)")
c4.append('AddElementTag($name, $bgColor=$SCHEMES[$scheme].bg, $fontColor=$SCHEMES[$scheme].fg, $borderColor=$SCHEMES[$scheme].ln)')
c4.append('AddBoundaryTag($name, $bgColor=$SCHEMES[$scheme].tint, $fontColor=$SCHEMES[$scheme].fg, $borderColor=$SCHEMES[$scheme].ln)')
c4.append("!endprocedure")
# Category BOUNDARY tags: same domain colour as the element tag but the pale
# `tint` fill, so a System_Boundary($tags="scheme1") reads as a tinted frame
# — the boundary colour lives here in the house style, never baked into a .puml.
for n, c in paints.items():
    c4.append(f'AddBoundaryTag("{n}", $bgColor="{c["tint"]}", $fontColor="{c["text"]}", $borderColor="{c["stroke"]}")')
for n, spec in roles.items():
    f, s, t = rcol(spec)
    c4.append(f'AddElementTag("{n}", $bgColor="{f}", $fontColor="{t}", $borderColor="{s}")')
for n, spec in edges.items():   # C4 relationship colours
    st = ecol(spec)
    c4.append(f'AddRelTag("{n}", $textColor="{st}", $lineColor="{st}")')
write("palette.c4.puml", "\n".join(c4) + "\n")

# ---- D2 role vocabulary (style.d2) — GENERATED from tokens.roles/edges (was hand-written) ----
sd = ["# GENERATED from tokens.json by build-style.py — do not hand-edit.",
      "# The house ROLE vocabulary for D2: spread in with `...@style`, then tag objects by role,",
      "# e.g. `api: API Gateway { class: svc }`. Colours mirror tokens.json; shapes are D2-native",
      "# (in Mermaid/PlantUML a role gives colour only — pick the shape per roles.md).",
      "", "vars: {", "  d2-config: { theme-id: 0; pad: 40 }", "}", "", "classes: {"]
for n, spec in roles.items():
    f, s, t = rcol(spec)
    shp = spec.get("shape", "rectangle")
    pre = "" if shp == "rectangle" else f"shape: {shp}; "
    body = f'fill: "{f}"; stroke: "{s}"; stroke-width: {spec.get("sw", 2)}; font-color: "{t}"'
    if "radius" in spec:
        body += f'; border-radius: {spec["radius"]}'
    if spec.get("multiple"):
        body += '; multiple: true'
    sd.append(f'  # {spec.get("desc", "")}')
    sd.append(f'  {n}: {{ {pre}style: {{ {body} }} }}')
sd.append('  # a third-party / out-of-our-control system (dashed)')
sd.append(f'  external: {{ style: {{ fill: "{ext["fill"]}"; stroke: "{ext["stroke"]}"; '
          f'stroke-width: 2; stroke-dash: 4; font-color: "{ext["text"]}" }} }}')
sd.append('  # on-canvas note / legend. Use a PLAIN quoted label with your own \\n breaks, NOT a |md|')
sd.append('  # block (d2 clips a long single-line md and shows only the first paragraph). One per diagram.')
sd.append(f'  caption: {{ style: {{ fill: "{neu["faint"]}"; stroke: "{neu["hairline"]}"; '
          f'stroke-width: 1; font-size: 14; font-color: "{neu["muted"]}" }} }}')
for n, spec in edges.items():
    st = ecol(spec)
    body = f'stroke: "{st}"'
    if "width" in spec:
        body += f'; stroke-width: {spec["width"]}'
    if "dash" in spec:
        body += f'; stroke-dash: {spec["dash"]}'
    sd.append(f'  # {spec.get("desc", "")} (edge)')
    sd.append(f'  {n}: {{ style: {{ {body} }} }}')
sd.append("}")
write("style.d2", "\n".join(sd) + "\n")

# ---- D2 state-machine convention (state-machine.d2) — GENERATED (was hand-written) ----
# D2 has no state grammar; these classes carry the convention (initial dot, final
# double-border, choice diamond, error state), coloured from tokens.state_machine so
# one edit there recolours state machines in every tool.
smd = ["# GENERATED from tokens.json by build-style.py — do not hand-edit.",
       "# D2 has no state-machine grammar, so a state machine is a general graph that reads",
       "# as one by applying these classes. Spread this in ALONGSIDE the house style:",
       "#   ...@style",
       "#   ...@state-machine",
       "# then: initial `i: \"\" { class: start }`, a state `S { class: state }`, a choice",
       "# `c: \"\" { class: choice }`, final `done: DONE { class: final }`, and containers `{ class: composite }`.",
       "# Mermaid (stateDiagram-v2) and PlantUML (state) instead use their native `[*]` for",
       "# initial/final and take these same colours from palette.mmd / palette.puml.",
       "", "classes: {"]
for n, spec in sm.items():
    f, s, t = smcol(spec)
    shp = spec.get("shape", "rectangle")
    pre = "" if shp == "rectangle" else f"shape: {shp}; "
    body = f'fill: "{f}"; stroke: "{s}"; stroke-width: {spec.get("sw", 2)}'
    if spec.get("double"):
        body += "; double-border: true"
    if "text" in spec:
        body += f'; font-color: "{t}"'
    if "radius" in spec:
        body += f'; border-radius: {spec["radius"]}'
    smd.append(f'  # {spec.get("desc", "")}')
    smd.append(f'  {n}: {{ {pre}style: {{ {body} }} }}')
smd.append("}")
write("state-machine.d2", "\n".join(smd) + "\n")

# ---- roles.md — the cross-tool exchange sheet (same role name in D2/Mermaid/PlantUML) ----
rm = ["# Roles — one vocabulary across D2, Mermaid and PlantUML (GENERATED from tokens.json).",
      "",
      "**Colour is identical in every tool** (generated into each palette). **Shape is set at the",
      "node**, and the three tools don't share every shape, so the columns give the per-tool node",
      "syntax; a role's colour still applies even when the shape falls back.",
      "",
      "| Role | fill / stroke | D2 | Mermaid | PlantUML | Shape note |",
      "|---|---|---|---|---|---|"]
for n, spec in roles.items():
    f, s, _ = rcol(spec)
    _, mo, mc, pk, note = SHAPE[spec.get("shape", "rectangle")]
    rm.append(f"| `{n}` | {f} / {s} | `x: L {{ class: {n} }}` | `x{mo}L{mc}:::{n}` | "
              f"`{pk} \"L\" <<{n}>>` | {note or '—'} |")
rm += ["", "## Schemes and domains — the colour vocabulary", "",
       "A **scheme** is one coordinated visual identity: fill, stroke, text, and a `tint` used",
       "for an enclosing frame. Scheme names carry no meaning. A **domain** names a recurring",
       "concept and points at a scheme, so both render the same colour and cannot drift.",
       "",
       "Tag a **domain** where the concept recurs across diagrams. Tag a **scheme** only for",
       "vocabulary local to one diagram, and give that diagram a legend saying what it means.",
       "A name earns a place in `domains` once it is tagged in more than one diagram.",
       "",
       "| Name | Kind | fill / stroke | D2 | Mermaid | PlantUML | C4 |",
       "|---|---|---|---|---|---|---|"]
for n, c in paints.items():
    kind = f"domain → `{domains[n]['scheme']}`" if n in domains else "scheme"
    rm.append(f"| `{n}` | {kind} | {c['fill']} / {c['stroke']} | `{{ class: {n} }}` | "
              f"`:::{n}` | `<<{n}>>` | `$tags=\"{n}\"` |")
rm += ["",
       "A frame tinted to match: D2 `class: " + next(iter(paints)) + "-store` for a datastore;",
       "Mermaid `class <id> frame-<name>`; C4 `System_Boundary(..., $tags=\"<name>\")`.",
       "Declare a LOCAL domain with the procedure the C4 palette emits, naming a scheme:",
       "`$DOMAIN(\"legacy\", \"scheme4\")`, then tag it. D2: `vars: { legacy: scheme4 }` then",
       "`class: ${legacy}`. Never copy hex into a diagram.", ""]
rm += ["", "Edge roles (colour a connection):", "",
       "| Edge | stroke | D2 | Mermaid | PlantUML (C4) |", "|---|---|---|---|---|"]
for n, spec in edges.items():
    rm.append(f"| `{n}` | {ecol(spec)} | `a -> b {{ class: {n} }}` | "
              f"`a -->|L| b` then `class`/`linkStyle` | `Rel(a, b, \"L\", $tags=\"{n}\")` |")
rm += ["", "State-machine roles — one colour source, three grammars. D2 has no state grammar,",
       "so it imports `state-machine.d2` and tags nodes; Mermaid (`stateDiagram-v2`) and PlantUML",
       "(`state`) have native grammars where `[*]` draws the initial/final pseudostates, and these",
       "colours arrive via the generated `palette.mmd` / `palette.puml`.",
       "",
       "| Role | fill / stroke | D2 (`...@state-machine`) | Mermaid (`stateDiagram-v2`) | PlantUML (`state`) |",
       "|---|---|---|---|---|"]
for n, spec in sm.items():
    f, s, _ = smcol(spec)
    rm.append(f"| `{n}` | {f} / {s} | `S {{ class: {n} }}` | `class S {n}` | `state \"S\" as s <<{n}>>` |")
rm += ["",
       "`start` / `final` are D2-only styling (the dot and double-border dot); in Mermaid and",
       "PlantUML write `[*]` and the tool renders those pseudostates for you."]
write("roles.md", "\n".join(rm) + "\n")

print(f"generated palettes (d2, mmd, css, puml, c4) + style.d2 + state-machine.d2 + roles.md "
      f"from tokens.json ({len(schemes)} schemes, {len(domains)} domains, "
      f"{len(roles)} roles, {len(edges)} edges, "
      f"{len(sm)} state-machine roles)")
