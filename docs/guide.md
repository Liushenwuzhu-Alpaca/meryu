# Meryu · Installation and development

[← Meryu](../README.md)

## First Light: six design groups

1. **Opening gallery and file icons (星野画廊).** A new-session home shows one of two paired night/day paintings according to Tern's intro style: *A Letter to the Stars* (《写给群星的一封信》, Shockwave) or *Moon Moor* (《月泊》, Dot-matrix). With Random selected, the host picks the painting per pane; it stays fixed within the session across tab switches and day/night changes, and `/new` in the same pane does not redraw it. Paired file icons cover the file tree and related icon surfaces, with extension and folder fallbacks and host state badges kept visible.
2. **Harbor return and Moon Tide (回港与月汐).** *Harbor return* is the Reader artwork and *Moon Tide* is the Reader composer treatment. Reader artwork is retained in lone, split, and zoomed desktop panes and while a response is generating; it is not applied to phone, picture-in-picture, or glimpse panes. The frame and reading mask scale together instead of disappearing below 1100 px. Moon Tide stays behind the native stop and skip controls.
3. **Hanging chord and page edge (悬弦与书口).** Horizontal tabs get the active-tab hanging chord, page-edge marks on the tab strip, and small terminal, close, and add ornaments. Vertical tabs style session rows as thin pages with a page-open animation; vertical tabs do not display the horizontal hanging chord. Hit targets and text stay fixed, reduced motion drops the animation, and high contrast hides the ornaments.
4. **Returning chord and crown (回弦、《诸天加冕》).** The file tree gets returning-chord hover, current, and focus marks, branch and joint art, and the end-of-scroll crown. These appear in tiled layouts for both horizontal and vertical tabs; a long file tree must be scrolled to the bottom to see the crown. The host still owns row virtualization and interaction.
5. **Star Chart and Astral instruments (星图、星仪).** The Star Chart styles the command palette as Vista Base: edges unfold on open, category and selected-row changes show a flowing highlight and ink stroke, and a no-match state shows the leaping fish. Reduced motion keeps static artwork; high contrast keeps the native palette. Astral instruments draw CPU bars, memory segments, the network curve, disk free space, and the elastic gap ornament while keeping native readings (CPU, memory, network, disk, and clock) and the detail popover. Widget layout is unchanged; add missing widgets with **Edit widgets…**. High contrast keeps native styling.
6. **Star letter, Star words, and Star mail (星笺、星语、星邮).** Star letter styles the composer desk, model and effort choosers, focused border, and send keycap. Star words adds menu and tooltip artwork; Star mail adds notification artwork. These apply only where the host exposes the matching structure, and high contrast keeps native controls. Notification warning and error artwork is not wired to real severity levels, so native warning and error icons remain.

<a id="安装与更新"></a>

## Installation and update

Observatory Preview installs separately from the stable `meryu` Tern plugin. Version 0.3.0 updates the same `meryu-preview` plugin as First Light 0.2.0.

### Observatory Preview from an archive

Check the SHA-256 of `meryu-observatory-preview-0.3.0.zip` or `.tar.gz` against the matching entry in `SHA256SUMS`. Extract it into an empty directory. Run the following command from the parent of `tern-preview/`, which contains the plugin files, `LICENSE` and `NOTICE`:

```sh
tern plugin install ./tern-preview
```

`install` copies the package into Tern's plugins directory and reloads the daemon plugins. To update from a newer archive, extract it and run:

```sh
tern plugin install ./tern-preview --force
```

Run `tern plugin list` and check that `meryu-preview` shows `0.3.0`. `--force` replaces an installed copy, not a link.

To roll back, extract [First Light 0.2.0](https://github.com/Liushenwuzhu-Alpaca/meryu/releases/tag/tern-preview-v0.2.0) into a separate directory and run `tern plugin install ./tern-preview --force` there. Restart Tern and check the version and your theme selection.

### Observatory Preview from a source checkout

From the repository root run:

```sh
python scripts/install.py --tern-preview
```

The script links `meryu-preview` to the repository's `tern-preview/` directory; keep that directory in place. The equivalent direct command is `tern plugin link ./tern-preview`. Update a linked install by running the script again or reloading the plugin. Do not run the archive install and the source link for the same plugin ID at once: `--force` will not convert a linked copy. Clean up and unlink the old method first.

### Select the preview themes

After install or reload, open Tern and press `Ctrl+Shift+M`, or go to **Settings › Appearance › Theme**. Select **Meryu Observatory Preview** once for dark and once for light. If you want colors only, select **Meryu Preview** on both sides instead. If only one side shows the artwork, check which theme is selected on the other side. The plugin also provides the command-palette actions **同步 Meryu Preview 主题** and **移除 Meryu Preview 主题文件**.

### Stop using Observatory Preview

1. Switch back to another theme.
2. Open the command palette and run **移除 Meryu Preview 主题文件** to remove the copied theme files.
3. Then remove the plugin with the command that matches how it was installed:
   - archive install (copied): `tern plugin remove meryu-preview`
   - source link (linked): `tern plugin unlink meryu-preview`

Run the cleanup command before `remove` or `unlink`. If the plugin is only disabled or unlinked without cleanup, the theme files can remain in Tern's theme directory, and loading the plugin again re-syncs them.

### Stable themes and Skill

All commands below run from the repository root. The repository already contains generated themes, so first installs and updates can call [scripts/install.py](../scripts/install.py) directly. Choose the row you need:

| Target | Command | Required CLI tools |
| :-- | :-- | :-- |
| Antigravity | `python scripts/install.py --antigravity` | — |
| Tern (stable) | `python scripts/install.py --tern` | `tern` |
| Tern Observatory Preview (source link) | `python scripts/install.py --tern-preview` | `tern` |
| Tern Observatory Preview (archive copy) | `tern plugin install ./tern-preview` | `tern`; run in the extracted archive directory |
| VS Code | `python scripts/install.py --vscode` | `code`; set `VSCODE_CLI` for another command such as `code-insiders` |
| Design-system Skill | `python scripts/install.py --skill` | — |

To install all stable targets, run `python scripts/install.py`. It skips the VS Code extension when the `code` command is missing, and aborts when `tern` is missing. The install script does not choose a theme or change appearance preferences.

- **Antigravity:** the plugin is synced to `~/.gemini/config/plugins/meryu/` by default. In the Plugins page click **Apply**; choose **Meryu Nocturne** for dark and **Meryu Glacier** for light.
- **Tern (stable):** the install script links the `meryu` plugin to this repository's `tern/` directory; keep that directory. Press `Ctrl+Shift+M` to select the dark and light themes separately. See the [Tern guide](../tern/README.md) for the difference between the two variants and optional widgets.
- **Design-system Skill:** the contents of `.agents/skills/meryu-aesthetic/` and the repository-root `palette.json` are synced to `~/.gemini/config/skills/meryu-aesthetic/` by default. The installed palette is a copy for reference; when changing colors, edit the repository palette and sync again.

You can set `AGY_PLUGIN_DIR` and `AGY_SKILL_DIR` for Antigravity and the Skill respectively. **Use a dedicated directory**: updates overwrite matching files but leave unrelated files in place.

### VS Code

The install script packages the extension offline from the theme JSON in the repository and installs it. You can also [build](#build-and-checks) first, then choose “Install from VSIX...” in the Extensions view and open `vscode/meryu.vsix`.

Press `Ctrl+K Ctrl+T` to select **Meryu Nocturne** or **Meryu Glacier**. To follow the system light/dark preference, add this to your user `settings.json`:

```json
{
    "window.autoDetectColorScheme": true,
    "workbench.preferredDarkColorTheme": "Meryu Nocturne",
    "workbench.preferredLightColorTheme": "Meryu Glacier"
}
```

The themes adapt to both modern and traditional VS Code interfaces. Plain read-only variables and properties keep their original colors; numbers, booleans, and enum members use cinnabar. Function declarations stand out more than calls, depending on the language service and syntax support. The extension uses only native color interfaces: it does not inject CSS, change user settings, or layer on the Star Chart wallpaper, glass blur, or motion of Tern's Meryu Observatory.

## Platform and verification

Preview 0.3.0 targets Tern 1.0.7 on Linux. The plugin supports Linux, macOS and Windows configuration paths, but desktop behavior on macOS and Windows is unverified. See [CHANGELOG.md](../CHANGELOG.md) for known limitations. Archive installation requires the `tern` command.

<a id="修改配色与图形"></a>

## Changing colors and artwork

All three hosts share the palette in [palette.json](../palette.json). The formal SVG originals for the crescent and wordmark are in [brand/](../brand/). After editing source files, build first, then install the themes that need updating. Do not edit `*/themes/`, `antigravity/assets/*.svg`, `tern/crescent.svg`, or `vscode/icon.png` by hand: these generated files are committed so the themes can be installed directly.

| Path | Responsibility |
| :-- | :-- |
| [scripts/palette.py](../scripts/palette.py) | Parses color names, composites translucent layers and syntax lightness levels, and provides WCAG contrast calculations |
| [scripts/identity.py](../scripts/identity.py) | Generates shared badges and paths from brand SVG |
| [antigravity/scripts/build.py](../antigravity/scripts/build.py) | Maps theme fields, controls the star-chart composition and wallpaper lighting, and uses the [lens mask](../antigravity/assets/src/lens-g2-mask.webp) |
| [Tern build and runtime entry](../tern/README.md#构建与运行边界) | Maps omp and terminal colors and generates Observatory CSS; host component coverage is in the [Tern component map](../tern/component-map.md) |
| [vscode/scripts/build.py](../vscode/scripts/build.py) and [syntax.py](../vscode/scripts/syntax.py) | Maps workbench, integrated terminal, TextMate, and semantic highlighting |

<a id="色板字段"></a>

### Palette fields

| What you want to change | Where to change it in `palette.json` |
| :-- | :-- |
| Shell, sidebar, reading area, overlays | `shell`, `chrome`, `paper`, and `card` under `dark` or `light` |
| Current item, links, selection | `line` is the positioning main line, `optic` is readable cyan text, and `beam` is for lighting and selection |
| Keywords, functions, constants, and other syntax colors | `syntax` maps syntax roles to base color names; `constant` is separate from the error color `seal` |
| Cards, edges, selected backgrounds | `layers` defines source and separate dark/light hexadecimal alpha levels; layers with `over` composite against the specified base first |
| Tern and VS Code cursor and ANSI 16 colors | `terminal.dark` and `terminal.light`; ANSI order is the standard eight colors followed by the bright eight |

Base colors use `#RRGGBB` or can reference a color name from the same mode. For example, changing `dark.line` also changes the night main line, strings that reference it, and the terminal cursor. To change only night strings, change `dark.string` rather than `line`.

Both modes share the syntax mapping: keywords cobalt, functions cyan, strings gold, numbers and constants cinnabar, types lavender, and comments gray-blue. Tern and VS Code share the terminal cursor and ANSI 16 colors; the night cursor is amber-gold and the day cursor is deep cyan.

New applications read `PALETTES["dark"]` and `PALETTES["light"]` from `scripts.palette`, and map `vars`, `syntax`, `detail`, and `effects` themselves; do not import another application's build script.

<a id="构建与校验"></a>

## Build and checks

With Python 3.12+, run the [build script](../scripts/build.py) from the repository root; it generates the themes for the three hosts and `vscode/meryu.vsix`. After changing the crescent or badge colors, regenerate `vscode/icon.png` with `resvg`; if `resvg` is missing, the build keeps the PNG already in the repository.

```sh
python scripts/build.py
```

The build audits WCAG contrast for the three hosts and statically checks Tern CSS. If `xmllint` is available, it also checks the Antigravity SVG files. Any failed check makes the script exit with a non-zero status.

To build only Tern themes, including preview output:

```sh
python tern/scripts/build.py
```

To build local preview archives and checksums:

```sh
python scripts/package_preview.py <output-directory>
```

This writes `meryu-observatory-preview-0.3.0.zip`, `meryu-observatory-preview-0.3.0.tar.gz`, and `SHA256SUMS`. A successful build confirms generated outputs and checks only; it does not prove that a host loaded the plugin or that a release was published.

## License

Original source code, build and installation scripts, and documentation are licensed under the MIT License. Original artwork, including illustrations, emblems, badges, the crescent and wordmarks, icons, and original SVG artwork embedded in stylesheets or JSON, is licensed under CC BY-NC 4.0 with attribution to “Meryu contributors”. Third-party material is excluded from both licenses and remains under its own terms. See [LICENSE](../LICENSE) for the full terms. Release archives include `LICENSE` and `NOTICE` inside the `tern-preview/` package.

### Build all packages

Source commands require Python 3.12+. Bash and PowerShell wrappers are available as `scripts/build.sh`, `scripts/install.sh` and their `.ps1` equivalents. Use a new empty directory. These commands do not publish or install into your profile:

```sh
python scripts/package_all.py ../meryu-dist
python scripts/check_portable.py ../meryu-dist
```

Check downloads against `SHA256SUMS`. Prebuilt packages need no build tools:

- Tern: extract either archive format and run `tern plugin install ./tern` or `tern plugin install ./tern-preview`.
- VS Code: choose **Install from VSIX…** in Extensions.
- Antigravity: place the extracted `meryu/` folder under `~/.gemini/config/plugins/` or your custom plugin directory.
- Skills: extract `meryu-aesthetic/` or `stellar-light/` into your tool’s Skills directory. The artist profile ships separately in `art-profile.zip`.
