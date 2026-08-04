# Roles — one vocabulary across D2, Mermaid and PlantUML (GENERATED from tokens.json).

**Colour is identical in every tool** (generated into each palette). **Shape is set at the
node**, and the three tools don't share every shape, so the columns give the per-tool node
syntax; a role's colour still applies even when the shape falls back.

| Role | fill / stroke | D2 | Mermaid | PlantUML | Shape note |
|---|---|---|---|---|---|
| `svc` | #eef2ff / #4f46e5 | `x: L { class: svc }` | `x["L"]:::svc` | `rectangle "L" <<svc>>` | — |
| `actor` | #f1f5f9 / #475569 | `x: L { class: actor }` | `x(["L"]):::actor` | `actor "L" <<actor>>` | Mermaid has no person shape → stadium fallback |
| `decision` | #fff1f2 / #e11d48 | `x: L { class: decision }` | `x{"L"}:::decision` | `rectangle "L" <<decision>>` | PlantUML has no diamond element → rectangle + colour |
| `store` | #fffbeb / #d97706 | `x: L { class: store }` | `x[("L")]:::store` | `database "L" <<store>>` | — |
| `queue` | #ecfdf5 / #059669 | `x: L { class: queue }` | `x[["L"]]:::queue` | `queue "L" <<queue>>` | Mermaid has no queue shape → subroutine fallback |
| `source` | #c9f7c9 / #1f8b1f | `x: L { class: source }` | `x["L"]:::source` | `rectangle "L" <<source>>` | — |
| `process` | #ede9fe / #6d28d9 | `x: L { class: process }` | `x["L"]:::process` | `rectangle "L" <<process>>` | — |
| `artefact` | #fef3c7 / #b45309 | `x: L { class: artefact }` | `x["L"]:::artefact` | `rectangle "L" <<artefact>>` | — |
| `infra` | #cce5ff / #4682b4 | `x: L { class: infra }` | `x["L"]:::infra` | `rectangle "L" <<infra>>` | — |
| `group` | #fafafa / #cbd5e1 | `x: L { class: group }` | `x["L"]:::group` | `rectangle "L" <<group>>` | — |

## Schemes and domains — the colour vocabulary

A **scheme** is one coordinated visual identity: fill, stroke, text, and a `tint` used
for an enclosing frame. Scheme names carry no meaning. A **domain** names a recurring
concept and points at a scheme, so both render the same colour and cannot drift.

Tag a **domain** where the concept recurs across diagrams. Tag a **scheme** only for
vocabulary local to one diagram, and give that diagram a legend saying what it means.
A name earns a place in `domains` once it is tagged in more than one diagram.

| Name | Kind | fill / stroke | D2 | Mermaid | PlantUML | C4 |
|---|---|---|---|---|---|---|
| `scheme1` | scheme | #cce5ff / #4682b4 | `{ class: scheme1 }` | `:::scheme1` | `<<scheme1>>` | `$tags="scheme1"` |
| `scheme2` | scheme | #ffe4e1 / #8b0000 | `{ class: scheme2 }` | `:::scheme2` | `<<scheme2>>` | `$tags="scheme2"` |
| `scheme3` | scheme | #c9f7c9 / #1f8b1f | `{ class: scheme3 }` | `:::scheme3` | `<<scheme3>>` | `$tags="scheme3"` |
| `scheme4` | scheme | #fef3c7 / #b45309 | `{ class: scheme4 }` | `:::scheme4` | `<<scheme4>>` | `$tags="scheme4"` |
| `scheme5` | scheme | #ede9fe / #6d28d9 | `{ class: scheme5 }` | `:::scheme5` | `<<scheme5>>` | `$tags="scheme5"` |
| `scheme6` | scheme | #e0e7ff / #4338ca | `{ class: scheme6 }` | `:::scheme6` | `<<scheme6>>` | `$tags="scheme6"` |

A frame tinted to match: D2 `class: scheme1-store` for a datastore;
Mermaid `class <id> frame-<name>`; C4 `System_Boundary(..., $tags="<name>")`.
Declare a LOCAL domain with the procedure the C4 palette emits, naming a scheme:
`$DOMAIN("legacy", "scheme4")`, then tag it. D2: `vars: { legacy: scheme4 }` then
`class: ${legacy}`. Never copy hex into a diagram.


Edge roles (colour a connection):

| Edge | stroke | D2 | Mermaid | PlantUML (C4) |
|---|---|---|---|---|
| `flow` | #2f4b7c | `a -> b { class: flow }` | `a -->|L| b` then `class`/`linkStyle` | `Rel(a, b, "L", $tags="flow")` |
| `human` | #b45309 | `a -> b { class: human }` | `a -->|L| b` then `class`/`linkStyle` | `Rel(a, b, "L", $tags="human")` |
| `publish` | #8b0000 | `a -> b { class: publish }` | `a -->|L| b` then `class`/`linkStyle` | `Rel(a, b, "L", $tags="publish")` |
| `serve` | #4682b4 | `a -> b { class: serve }` | `a -->|L| b` then `class`/`linkStyle` | `Rel(a, b, "L", $tags="serve")` |
| `weak` | #94a3b8 | `a -> b { class: weak }` | `a -->|L| b` then `class`/`linkStyle` | `Rel(a, b, "L", $tags="weak")` |

State-machine roles — one colour source, three grammars. D2 has no state grammar,
so it imports `state-machine.d2` and tags nodes; Mermaid (`stateDiagram-v2`) and PlantUML
(`state`) have native grammars where `[*]` draws the initial/final pseudostates, and these
colours arrive via the generated `palette.mmd` / `palette.puml`.

| Role | fill / stroke | D2 (`...@state-machine`) | Mermaid (`stateDiagram-v2`) | PlantUML (`state`) |
|---|---|---|---|---|
| `start` | #1e293b / #1e293b | `S { class: start }` | `class S start` | `state "S" as s <<start>>` |
| `state` | #ffffff / #475569 | `S { class: state }` | `class S state` | `state "S" as s <<state>>` |
| `final` | #1e293b / #1e293b | `S { class: final }` | `class S final` | `state "S" as s <<final>>` |
| `choice` | #fff1f2 / #e11d48 | `S { class: choice }` | `class S choice` | `state "S" as s <<choice>>` |
| `composite` | #fafafa / #cbd5e1 | `S { class: composite }` | `class S composite` | `state "S" as s <<composite>>` |

`start` / `final` are D2-only styling (the dot and double-border dot); in Mermaid and
PlantUML write `[*]` and the tool renders those pseudostates for you.
