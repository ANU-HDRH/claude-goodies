# claude-goodies

An internal **Claude Code marketplace** for the ANU HDRH / RSE team. It bundles
the skills and frameworks we share, so any team member can install them into
Claude Code with one command.

It currently ships:

| Plugin         | What it is                                                                                   | Status |
|----------------|----------------------------------------------------------------------------------------------|--------|
| `draw-diagram` | Diagrams as code in **D2, Mermaid, or PlantUML**, one shared house style, a checked SVG out.  | ready  |
| `d2-diagrams`  | The original **D2-only** skill. Still here for anyone who wants D2 alone.                     | ready  |

`draw-diagram` is the one to reach for by default; it is the canonical home for the
skill and spans all three tools. See
[`plugins/draw-diagram/README.md`](plugins/draw-diagram/README.md).

> **Note:** The **Bower spec-driven development (SDD) framework** used to be
> distributed here. It has been removed from this marketplace — it better suits a
> `git clone` → scaffold → vendor-into-project workflow. It now lives at
> <https://github.com/ANU-HDRH/bower-framework>.

---

## For users: installing

Add this marketplace, then install the plugins you want.

```
# Add the marketplace (once)
/plugin marketplace add ANU-HDRH/claude-goodies

# Install a plugin
/plugin install draw-diagram@claude-goodies
```

You can also browse interactively with `/plugin`. To update later:

```
/plugin marketplace update claude-goodies
```

> Installing from a local checkout instead of GitHub? Point the marketplace at
> the path: `/plugin marketplace add /path/to/claude-goodies`.

Once installed, skills auto-trigger when relevant (e.g. ask Claude to "draw the
auth flow" and `draw-diagram` activates). You can also invoke a skill explicitly
by name.

---

## For maintainers: repository layout

This is a marketplace repo. The shape Claude Code expects:

```
claude-goodies/
  .claude-plugin/
    marketplace.json           # lists every plugin + where it lives
  plugins/
    draw-diagram/
      .claude-plugin/
        plugin.json            # this plugin's manifest
      skills/
        draw-diagram/SKILL.md  # a shipped skill
      _source/                 # (our convention) dev material, not shipped
    d2-diagrams/               # same shape
```

Plugins can live in-repo (under `plugins/`) or be referenced from an external
repo in `marketplace.json` via a `source` entry.

### Where things go

- **A new plugin** → a directory under `plugins/<name>/` with a
  `.claude-plugin/plugin.json`, then add an entry to
  `.claude-plugin/marketplace.json`.
- **Skills inside a plugin** → `plugins/<name>/skills/<skill-name>/SKILL.md`
  (plus any `references/`). Skills under `skills/` are auto-discovered.
- **Slash commands** → `plugins/<name>/commands/*.md`.
- **Subagents** → `plugins/<name>/agents/*.md`.
- **Hooks / MCP servers** → declared in the plugin's `plugin.json` (or a
  `hooks/` dir). See the Claude Code plugin docs.

A `_source/` directory (our own convention, prefixed with `_` so the loader
ignores it) is where we keep a skill's editable source, tests, and build script
when the shipped artifact is a built subset. See
[`plugins/draw-diagram/README.md`](plugins/draw-diagram/README.md) for the pattern,
including how to rebuild the shipped subset and re-vendor it into a consuming repo.

### Adding / updating a plugin

1. Create or edit files under `plugins/<name>/`.
2. Make sure `plugins/<name>/.claude-plugin/plugin.json` has a `name`,
   `version`, and `description`.
3. Ensure the plugin is listed in `.claude-plugin/marketplace.json`.
4. Bump the plugin `version` so installs pick up the change.
5. Commit and push. Users update with `/plugin marketplace update claude-goodies`.

### Plugin sources

- **draw-diagram** — originally developed in a standalone working repo. **This repo is
  now the one place it lives**; edit it here, under `_source/`, then rebuild the shipped
  subset.
- **d2-diagrams** — the earlier D2-only plugin, kept for anyone who wants D2 alone.

---

## References

- Claude Code plugins & marketplaces:
  <https://docs.anthropic.com/en/docs/claude-code/plugins>
