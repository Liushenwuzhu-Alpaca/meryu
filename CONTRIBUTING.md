# Contributing to Meryu

Meryu includes themes for Antigravity, Tern and VS Code, a slide system, and two Skills for design and illustration.

## Start with the task

Check [open issues](https://github.com/Liushenwuzhu-Alpaca/meryu/issues) and linked PRs for overlapping work. Small fixes can go straight to a PR. For work that spans sessions, record the goal, scope, dependencies and an observable acceptance check in an issue. Keep progress there; put lasting decisions and their reasons in the relevant design or engineering guide.

For a new visual direction, shared palette or identity change, discuss the intended experience before investing in implementation. A sketch, editable example or working prototype in context is enough to start. A design contribution does not require code. The project lead decides the artistic direction and release scope; maintainers can review and merge routine changes within their delegated area. Passing CI does not imply visual acceptance.

## Creating with AI

AI-assisted work is welcome. Use any tools you like. Inspect the result yourself, supply editable sources and reproducible checks, and confirm you have the rights to contribute the work. A maintainer should be able to continue it from a clean checkout and the issue alone. Sharing techniques is encouraged; model names, private prompts and conversation exports are not required.

## Design and scope

- The design system in [`.agents/skills/meryu-aesthetic/design.md`](.agents/skills/meryu-aesthetic/design.md) is the source of truth for color roles and visual rules. Interface usage and host limits are in [`.agents/skills/meryu-aesthetic/scenarios.md`](.agents/skills/meryu-aesthetic/scenarios.md) and the [Tern component map](tern/component-map.md).
- Themes change appearance. Native interaction, geometry, layout, virtual lists, and user settings belong to the host and should stay intact unless a host interface explicitly supports the change.
- Keep readability and host behavior ahead of decoration. Preserve focus, selection, hover, diff, diagnostic, and error signals. State what has not been verified instead of assuming it works.
- The stable themes and the standalone Tern Observatory Preview are separate channels. Preview work stays in `tern-preview/` and its generator inputs under `tern/scripts/preview/`; it must not overwrite the stable `tern/` plugin or other hosts' themes.
- The repository does not accept new runtime dependencies without discussion. Builds use Python 3.12+, and the installed themes are plain JSON, CSS, SVG, and Luau already in the tree.

## Repository map

| Path | Role |
| :-- | :-- |
| `palette.json` | Shared dark and light palette, syntax mapping, layers, terminal colors |
| `brand/` | Original crescent and wordmark SVG artwork |
| `antigravity/` | Antigravity themes, wallpapers, and build script |
| `tern/` | Stable Tern plugin, generators, and preview generator inputs |
| `tern-preview/` | Standalone Tern Observatory Preview plugin and generated themes |
| `vscode/` | VS Code color themes, build, syntax mapping, and extension packaging |
| `slides/` | [Reveal.js theme, templates, artwork and preview instructions](slides/README.md) |
| `.agents/skills/` | Meryu Aesthetic and Stellar Light Skills |
| `scripts/` | Shared palette, identity, install, build, and preview packaging tools |
| `*/themes/`, `antigravity/assets/*.svg`, `tern/crescent.svg`, `vscode/icon.png` | Generated outputs committed for direct installation |

Do not edit generated files by hand. Edit the source of truth and rebuild:

- Palette or brand changes: edit `palette.json` or `brand/`, then run the full build.
- Antigravity: `antigravity/scripts/build.py`.
- Tern and preview: `tern/scripts/build.py`, with component generators in `tern/scripts/observatory.py`, `tern/scripts/workbench.py`, and `tern/scripts/preview/`.
- VS Code: `vscode/scripts/build.py`, `vscode/scripts/syntax.py`, and `vscode/scripts/package.py`.
- Slides: `python slides/build.py` rebuilds the theme and checks contrast. Preview the affected pages in both modes.
- New hosts should read `PALETTES["dark"]` and `PALETTES["light"]` from `scripts.palette` and map `vars`, `syntax`, `detail`, and `effects` themselves instead of importing another host's build script.

## Development setup

You need Python 3.12+. Icon generation uses `resvg`; without `resvg`, the existing `vscode/icon.png` is kept. Installation is described in the [README](README.md#安装与更新); the standalone Tern preview is described in the [Tern guide](tern/README.md#独立预览版).

Build and run the checks from the repository root:

```sh
python scripts/build.py
```

The build generates all three hosts and the VS Code VSIX, audits WCAG contrast for the generated themes, statically checks Tern CSS, and checks Antigravity SVG files when `xmllint` is available. A non-zero exit means a check failed.

To rebuild only the Tern themes (including the preview outputs):

```sh
python tern/scripts/build.py
```

A successful build means the outputs were regenerated and the checks passed. It does not prove the theme loads in a real host or that a release exists. CI runs the same build and confirms tracked outputs are unchanged after rebuild.

## Checking visual changes

Use an isolated host profile or a dedicated test account, not your daily workspace. Never test against private repositories, accounts, or conversation content.

At minimum, check what your change touches:

- Both night and day modes, at the intended window size and scale.
- States that must stay distinct: selected, hover, keyboard focus, current hit, diagnostic, diff addition/removal, and error.
- A long list: scroll to the end and back, click the last item, and confirm the target and selection match.
- High contrast and reduced motion where the host supports them; check that state remains readable when decoration is removed.
- For Tern preview changes, the standalone `meryu-preview` plugin. Do not treat screenshots from an offline replay as proof that the installed plugin loads.

Performance and full accessibility have not been verified for every surface. If your change touches animation, large backgrounds, long lists, or contrast, record what you measured or checked, and list what you could not verify. Do not claim a frame-rate or screen-reader result you did not observe.

## Preview vs. stable

- The standalone preview plugin has its own manifest (`tern-preview/plugin.toml`), files, and version. It is installed only with `python scripts/install.py --tern-preview` and does not replace the stable `meryu` plugin.
- Preview files are limited to the plugin manifest, window script, and generated theme files present in `tern-preview/`. The preview must not require local experiments or files outside the repository.
- Candidate preview release notes and known limitations live in [CHANGELOG.md](CHANGELOG.md). A preview version is not a claim that the design has been promoted to the stable theme or published as a release.
- Release archives, tags, and publishing are maintainer decisions. Do not add release artifacts to a pull request.

## Issues and privacy

Use the issue forms in `.github/ISSUE_TEMPLATE/` for bug reports and suggestions. Include the host and version, theme variant, mode, environment, and reproduction steps. Keep examples reproducible with public or synthetic data.

Before posting, remove API keys, tokens, passwords, account names, private repository paths and names, customer data, and private conversation content. Crop or blur screenshots of real sessions. If redaction is not possible, describe the state instead of uploading the image.

## Licenses and contributions

See [LICENSE](LICENSE) for the full terms.

- Original source code, build and installation scripts, and documentation are licensed under the MIT License.
- Original visual artwork, including illustrations, emblems, badges, the crescent and wordmarks, icons, and original SVG artwork embedded in stylesheets or JSON, is licensed under CC BY-NC 4.0, with attribution to "Meryu contributors".
- Third-party material is excluded from both licenses and remains under its own terms. Do not contribute third-party code, icons, artwork, fonts, or other assets unless their license permits inclusion and the source and license are clearly stated.
- The Meryu name, crescent mark, wordmarks, and logos are marks of the Meryu contributors and are not licensed for use implying endorsement.

By contributing, you confirm that you have the right to submit the change under these terms and that it contains no secrets or private data.

## Pull requests

Use a short-lived branch such as `fix/reader-focus` or `art/gallery-dawn` and open a PR against `main`. Use scoped Conventional Commits for commits and the PR title, for example `fix(tern): preserve focus in split panes`. Link the relevant issue and any design decision. Keep the PR focused, follow the template, and name checks you did not run. Include a release note for visible changes.

Wait for the required CI checks and resolve review conversations. Maintainers normally squash merge using the PR title. A merge does not create a release or authorize deployment.
