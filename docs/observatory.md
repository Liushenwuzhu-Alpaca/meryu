[← Meryu](../README.md) · [简体中文](observatory.zh-CN.md)

# Observatory · First Light

First Light is a standalone preview of Observatory for Tern. After installation, press `Ctrl+Shift+M` and choose **Meryu Observatory Preview** for both light and dark modes. Paired images show dark mode on the left and light mode on the right.

[Setup and removal](guide.md#installation-and-update) · [Known limitations](../CHANGELOG.md)

## Opening gallery

I drew two pairs of illustrations for the new session screen. Switching themes changes the light in the scene. To see the other painting, change the intro style in Tern.

**A Letter to the Stars** · Shockwave

![A Letter to the Stars, original opening artwork](images/letter.png)

**Moon Moor** · Dot-matrix

![Moon Moor, original opening artwork](images/moor.png)

With Random selected, Tern picks a painting for each pane. Switching tabs or running `/new` in the same pane keeps that painting.

File icons also come in two sets. Tern’s status badges remain visible.

![Selected file icons](../.agents/skills/meryu-aesthetic/plates/files.png)

## Harbor Return and Moon Tide

When a conversation starts, the opening illustration gives way to Harbor Return, a frame around the Reader. It scales with each split pane. A mask keeps the artwork behind the text column out of view. Below it, Moon Tide frames the composer without moving the stop or skip buttons.

![Upper right corner of Harbor Return and the Moon Tide composer](images/reader.png)

*Reader details rendered separately in a browser using the preview CSS. The frame is hidden on phones and in picture-in-picture and glimpse panes.*

## Hanging Chord and Page Edge

A hanging chord marks the active horizontal tab, with fine ticks along the edge of the strip. In the vertical layout, a page unfolds when you switch sessions. The label and click target stay in place.

![Vertical tab opening like a page](../.agents/skills/meryu-aesthetic/plates/page.gif)

## Returning Chord and the Crown

The file tree distinguishes the current file, keyboard focus, and hover. Move the pointer across a filename to see a fine line of light pass beneath it.

![Highlight beneath a filename](../.agents/skills/meryu-aesthetic/plates/ripple.gif)

Scroll to the end of a long file tree to find the crown beneath the last file.

<p align="center"><img src="images/crown.png" width="480" alt="Detail from the bottom of the Tern file tree"></p>

## Star Chart and Astral Instruments

The edges of Star Chart unfold when you open the command palette. Light follows the active category, and a fresh stroke marks each selected row. A search with no matches reveals a leaping fish.

![Search for split, combining two Tern screenshots](images/horizon.png)

The status bar uses bars for CPU usage, segments for memory, and a curve for network activity. The disk widget shows free space. Hover over a widget for details or use **Edit widgets…** to add one.

![Detail of the Tern status bar](images/instruments.png)

## Star Letter, Star Words, and Star Mail

Star Letter covers the input field, model and reasoning effort selectors, and send key. The border lights up when the field has focus. Star Words adds details to menus and tooltips. Star Mail frames notifications, keeping Tern’s own icons for warnings and errors.

![Star Mail notification animation](../.agents/skills/meryu-aesthetic/plates/mail.gif)

The three animations on this page are browser recreations. Reduced motion disables the page turn and Star Chart transitions. In high contrast, some controls retain their native appearance. See [the six design groups](guide.md#first-light-six-design-groups) for details.
