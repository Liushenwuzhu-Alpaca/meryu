# Changelog

Meryu's hosts and preview channel are versioned independently:

| Deliverable | Current version | Notes |
| :-- | :-- | :-- |
| Tern plugin `meryu` | 1.2.0 | Stable color themes and optional widgets; unchanged by the preview entry below |
| Antigravity plugin `meryu` | 1.2.0 | Unchanged by the preview entry below |
| VS Code extension `meryu` | 1.3.0 | Unchanged by the preview entry below |
| Tern plugin `meryu-preview` | 0.3.0 (pre-release candidate) | Standalone Observatory Preview; planned tag `tern-preview-v0.3.0` |

## Tern Observatory Preview 0.3.0 — Pre-release candidate

This update to [First Light 0.2.0](https://github.com/Liushenwuzhu-Alpaca/meryu/releases/tag/tern-preview-v0.2.0)
keeps the same `meryu-preview` plugin ID. It changes the desktop Observatory
styles, not the color-only themes or the stable `meryu` plugin.

### Changes

- **Reader composer (内湾):** The shoreline fades behind activity, queued messages and
  retry hints without shifting the controls. Queue rows lose their filled strips,
  and selected completions and attachment numbers use the day and night theme accents.
- **Reader sessions (分汊):** Model and session pickers distinguish the highlighted
  candidate from the current checkmark. Rewind keeps the artwork clear of the
  transcript, and compaction summaries highlight the token counts.
- **Usage:** Narrow split panes wrap the overview figures and quota rows so that
  amounts and reset times remain visible. The overview may need more scrolling.
- **Reader collaboration (候灯):** A lantern marks an unanswered question in an
  inactive split pane. In narrow desktop panes the return button moves 13 px
  towards the edge and shows its line count above it, clear of Submit.
  Task cards, Agent Hub, permission prompts and plan notes get distinct accents.
- **Reader tools (测深):** Command output, file boundaries in multi-file edits,
  search hits, diagnostics and the active checklist item have distinct markers.
  Tool cards use fewer horizontal rules without moving their controls.
- **Media and reading (装帧):** Reader frames grouped images and diagrams and
  highlights display equations. Spine links turn markers on one line; Console
  marks prompts with a slim edge. No new background ornaments are added.
- **Reader fixes:** Session deletion prompts wrap in narrow panes. For very long
  titles, scroll the message to read the full warning without moving the buttons.
  Full-page settings dim the illustration behind the navigation labels.
- **Night Reader (分潮):** The lighthouse reflection now shares opacity masks
  across ripples to reduce rendering work when zooming split panes.
- **Reader opening:** The lighthouse and shoreline fade behind startup notices
  so warnings and update text stay readable without moving the artwork.
- **Day Reader:** Standard width pre-renders the water and distant shore to
  reduce work during split-pane zoom. The lighthouse, rooflines and gold accents
  remain vector artwork. Wide and Full keep their existing backgrounds.

### Installation and rollback

Choose `meryu-observatory-preview-0.3.0.zip` or
`meryu-observatory-preview-0.3.0.tar.gz` and verify it against `SHA256SUMS`.
Extract into an empty directory. Run `tern plugin install ./tern-preview` there,
adding `--force` to replace a copied install. To roll back, run the same update
command from a separate directory containing the extracted **0.2.0** package.
Linked installations use a different [update procedure](docs/guide.md#installation-and-update).

### Verification and limitations

- Both 0.3.0 archives passed command-line installation checks. Updating from
  0.2.0 and rolling back preserved the test settings. The theme files and
  plugin script match the build tested in a running window. Restarting the
  desktop app after rollback has not been verified.
- Checked Reader in both appearances on Linux with Tern 1.0.7. The day and night
  rendering changes reduced GPU time in local split-pane zoom tests against
  earlier Preview builds. Occasional CPU spikes remain unexplained. These are
  not comparisons with stable or a frame-rate guarantee.
- Fine water lines can look softer at high display scales. The day stylesheet
  is about 371 KiB larger than the all-vector version.
- Native warning and error toasts use the same triangle with different colors.
  Full live agent workflows, screen readers, and macOS and Windows desktop
  behavior have not been verified.

## Tern Observatory Preview 0.2.0 — "First Light" (pre-release)


### Scope

- Applies only to the Tern desktop application and the standalone `meryu-preview` plugin linked from
  `tern-preview/`.
- Includes the paired night and day preview themes (`Meryu Observatory Preview`) and the
  color-only pair (`Meryu Preview`).
- Does not change the stable Tern `meryu` plugin, Antigravity themes, VS Code themes, the
  pure-color `Meryu` theme, the design-system Skill, or the shared palette.
- The plugin is self-contained under `tern-preview/` and has no runtime dependency on local
  experiment folders. It does not overwrite the stable `meryu` plugin when both are installed.

### Added in First Light (0.2.0)

- **Opening gallery (星野画廊):** new-session home shows one of the selected paintings,
  *A Letter to the Stars* (Shockwave) or *Moon Moor* (Dot-matrix), with paired night and day
  artwork. With Random selected, the host picks per pane; the painting stays fixed within the
  session across tab switches and day/night changes, and `/new` does not redraw it in the same pane.
  Entering a conversation restores the regular reading layout.
- **Harbor return and Moon Tide (回港与月汐):** *Harbor return* is the Reader artwork and *Moon
  Tide* is the Reader composer treatment. Reader artwork is retained in lone, split, and zoomed
  desktop panes and while a response is generating; it is not applied to phone, picture-in-picture,
  or glimpse panes. The frame and reading mask scale together instead of disappearing below
  1100 px. Moon Tide stays behind the native stop and skip controls.
- **Hanging chord and page edge (悬弦与书口):** horizontal tabs get the active-tab hanging chord,
  page-edge marks on the tab strip, and small terminal, close, and add ornaments. Vertical tabs
  style session rows as thin pages with a page-open animation; vertical tabs do not display the
  horizontal hanging chord. Hit targets and text stay fixed, reduced motion drops the animation,
  and high contrast hides the ornaments.
- **Returning chord and crown (回弦、《诸天加冕》):** the file tree gets returning-chord hover,
  current, and focus marks, branch and joint art, and the end-of-scroll crown. These appear in
  tiled layouts for both horizontal and vertical tabs; a long file tree must be scrolled to the
  bottom to see the crown. The host still owns row virtualization and interaction.
- **File icons:** paired day and night file icons for the file tree and related icon surfaces, with
  extension and folder fallbacks and host state badges kept visible.
- **Star Chart command palette (星图):** Vista Base palette styling. The top and bottom edges unfold
  on open; switching categories and the selected row show a flowing highlight and ink stroke; a
  no-match state shows the leaping fish artwork. Reduced motion keeps the static artwork, and high
  contrast keeps the native palette.
- **Astral status widgets (星仪):** dedicated drawing for the CPU column, memory segments, network
  curve, disk free-space display, and elastic gap ornament, while keeping native readings and the
  detail popover. Widget layout is not modified; add missing widgets with **Edit widgets…**.
- **Star letter, Star words, and Star mail (星笺、星语、星邮):** Star letter styles the composer
  desk, model and effort choosers, focused border, and send keycap. Star words adds menu and
  tooltip artwork. Star mail adds notification artwork — bough, wing seal, page-reveal and fold,
  case clasp, kept lamp II, and echo. These decorations apply only where the host exposes the
  matching structure, and high contrast keeps native controls. Notification warning and error
  artwork is not wired to real severity levels, so native warning and error icons remain.

### Fixed in the 0.2.0 candidate

- Keep Reader artwork visible in split and zoomed panes and during response generation; scale the
  frame and reading mask together instead of zeroing the art below 1100 px.
- Preserve Moon Tide behind the native stop and skip controls.

### Earlier preview iterations

These are development versions of `meryu-preview`, kept for history; none was published.

- **0.1.2:** added the Vista Base command palette (星图) on top of the paired gallery themes.
- **0.1.1:** added the Astral status widgets (星仪).
- **0.1.0:** introduced the independent Observatory Preview plugin with paired gallery themes, the
  shell ornaments, file icons, command palette, and Reader composer.

### Known limitations and unverified areas

- **Mail severity is not wired to real warning and error levels.** The warning and error drafts
  (惊羽、交羽) were selected as artwork but are not connected to the host's real warning and error
  severities. They must not replace native warning or error icons until the host exposes a reliable
  distinction and the result is checked against real notifications, including messages with no
  button, several buttons, and long text. Native icons remain for warning and error levels.
- **Long notifications, narrow windows, and overlapping popovers are unverified.** Long message or
  notification lists, placing the end of a long list, narrow windows, and menus, tooltips, command
  palette, and notifications overlapping each other have not been fully checked. The same applies
  to long command lists and submenus in narrow windows.
- **Long file trees are only partly checked.** Scroll to the end and back, first and last item
  reachability, expanding and collapsing, clicking the last item, and keeping fixed controls usable
  on the integrated build still need to be confirmed. The end-of-scroll crown requires reaching the
  bottom of the tree.
- **Platform and host coverage are unverified beyond the test target.** The test target is Linux
  with Tern 1.0.4. `window.luau` resolves Tern's config directory for Linux, macOS, and Windows
  conventions, but other platforms and host versions have not been verified for this release.
- **Long conversations and the composer are only partly checked.** Daily long conversations with
  multiline input and attachments, focus between split panes, and pending-response states have not
  all been confirmed. Existing offline replay screenshots show only that replay, not that the
  installed plugin loaded in a daily session.
- **Performance is unverified.** Frame-cost comparisons against the stable theme for long file-tree
  scrolling, long conversations, command palette animation, and split panes have not been measured.
  Static estimates or screenshots are not performance measurements. No frame-rate or smoothness
  claim is made.
- **Accessibility is only partly verified.** The build audits WCAG contrast for generated palettes,
  but full accessibility has not been verified. Screen-reader use, complete keyboard traversal,
  high-contrast behavior in every scene, reduced-motion behavior in every scene, and narrow windows
  (for example 800 × 600) still need checking. High contrast hides the gallery, keeps native
  command palette and widget styling, and keeps native controls; those fallbacks are not a claim
  that every scene has been tested.
- **Trial status.** The integrated build has passed construction, isolated loading, and some manual
  checks. Full-scenario acceptance has not been performed, and the preview has not been recommended
  for promotion into the stable theme. Machine coverage is limited to the repository build and
  packaging checks; those checks show generated outputs and archives are consistent, not that a
  host loaded them.

### Installation and removal

The preview is installed explicitly and does not replace the stable `meryu` Tern plugin. There are
two installation routes for `meryu-preview`; do not run the archive install and the source link
for the same plugin ID at once, because `--force` will not convert a linked copy. Clean up and
unlink the old method before switching routes.

**From a release archive (copied install).** Extract `meryu-observatory-preview-0.2.0.zip` or
`.tar.gz`. The archive has a top-level `tern-preview/` directory containing the plugin files plus
`LICENSE` and `NOTICE`. From the extracted directory run:

```sh
tern plugin install ./tern-preview
```

`install` copies the package into Tern's plugins directory and reloads the daemon plugins; the
extracted directory can be moved afterwards. To update from a newer archive, extract it and run:

```sh
tern plugin install ./tern-preview --force
```

`--force` replaces an installed copy; it never replaces a linked copy.

**From a source checkout (linked install).** From the repository root run:

```sh
./scripts/install.sh --tern-preview
```

The script links `meryu-preview` to the repository's `tern-preview/` directory; keep that directory
in place. The equivalent direct command is `tern plugin link ./tern-preview`. Update a linked
install by running the script again or reloading the plugin.

**Select the preview themes.** Open Tern and press `Ctrl+Shift+M`, or go to
**Settings › Appearance › Theme**. Select **Meryu Observatory Preview** once for dark and once for
light; for colors only, select **Meryu Preview** on both sides instead. If only one side shows the
artwork, check which theme is selected on the other side. The plugin also provides the
command-palette actions **同步 Meryu Preview 主题** and **移除 Meryu Preview 主题文件**.

**Stop using First Light.**

1. Switch back to another theme.
2. Open the command palette and run **移除 Meryu Preview 主题文件** to remove the copied theme files.
3. Remove the plugin with the command that matches how it was installed:
   - archive install (copied copy): `tern plugin remove meryu-preview`
   - source link (linked copy): `tern plugin unlink meryu-preview`

Run the cleanup command before `remove` or `unlink`. If the plugin is only disabled or unlinked
without cleanup, the theme files can remain in Tern's theme directory, and loading the plugin again
re-syncs them.

See the [Tern guide](tern/README.md#独立预览版) for details and the [main README](README.md#安装与更新)
for the other installation targets. Local preview archives are built with
`uv run --no-project python scripts/package_preview.py <output-directory>`, which writes
`meryu-observatory-preview-0.2.0.zip`, `meryu-observatory-preview-0.2.0.tar.gz`, and `SHA256SUMS`
with a top-level `tern-preview/` directory plus `LICENSE` and `NOTICE`. Archives are not uploaded
or published by this change.
