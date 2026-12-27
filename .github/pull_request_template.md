## Summary

What changes, and why? Link the issue or design note when one exists.

## Affected surfaces

- [ ] Tern — Meryu (pure JSON colors)
- [ ] Tern — Meryu Observatory (stable CSS)
- [ ] Tern — Meryu Observatory Preview (`tern-preview/`, independent plugin)
- [ ] Antigravity
- [ ] VS Code themes / extension
- [ ] Slides / illustrations / Stellar Light
- [ ] Design system Skill / `palette.json` / brand artwork
- [ ] Repository tooling, build scripts, or documentation

## What changed

- Source of truth edited (for example `palette.json`, `brand/`, `tern/scripts/`, `antigravity/scripts/`, `vscode/scripts/`):
- Generated outputs rebuilt:
- Runtime dependencies added (none expected):
- For a new visual direction, link the design discussion and identify the chosen draft:

## Visual notes

For visual changes, state the goal in a sentence and what a person should recognize at a glance.
Include before/after images when possible, with the theme, mode, window size, scale, and state
(for example selected, hover, keyboard focus, error) noted. Say which part is a chosen direction and
which part is still an experiment. For the Tern preview, keep preview-only work in `tern-preview/`
and its generator inputs under `tern/scripts/preview/`.

## Verification

Check only what applies. List skipped checks and explain any gaps below.

- [ ] `python scripts/build.py` passes locally.
- [ ] Slides: `python slides/build.py` passes and the affected pages were previewed.
- [ ] Tracked generated files are up to date (`git diff --exit-code` after a rebuild).
- [ ] Checked in an isolated host instance, not the daily profile.
- [ ] Checked dark and light modes.
- [ ] Checked high contrast and reduced motion where the host supports them.
- [ ] For Tern: checked a long list to its end and back (first/last item reachable, selection matches target).
- [ ] Not checked (list below) — unverified cases are stated, not implied.

Notes on environments, host versions, and anything left unverified:

## Checklist

- [ ] I edited source files rather than generated files (`*/themes/`, `antigravity/assets/*.svg`, `tern/crescent.svg`, `vscode/icon.png`, `tern-preview/themes/`).
- [ ] Stable and preview channels are not mixed; installing this change does not overwrite the stable theme unless intended.
- [ ] The change preserves native interaction, layout, and user settings unless the design explicitly requires otherwise.
- [ ] No secrets, private data, or unlicensed third-party assets are included.
- [ ] New artwork is original and compatible with the repository license (code MIT, original artwork CC BY-NC 4.0; third-party material excluded).
- [ ] Documentation or changelog notes are updated when the change is user-visible.

## Release note

One or two user-facing sentences for the changelog. Say "none" for internal-only changes.
