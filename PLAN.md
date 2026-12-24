---
this_file: PLAN.md
---

# Remaining work

[TODO.md](TODO.md) has the single checks. This page says what they are for and which
rules the work must keep.

## Native behavior

The runtime passes its tests outside FontLab, but only selected workflows ran inside it.
The next goal is one session with the released packages on all four test fonts: layers,
backgrounds, kerning, history, plugins and windows. Compare complete fonts and reopened
files. Fix a shared cause in the package that owns it: Glyphs behavior here, general Qt
and FontLab code in App, fontParts and UFO in Fontport.

Keep these results: a second context is refused; `ask_string` returns raw values; pending
masters stay part of the declared slots; a retry keeps its owners and original data; the
history of windows and of kerning tools stays separate; background painting, unsupported
phases and literal NUL text are refused. The goal of 80% Glyphs compatibility needs the
original script list, not selected fixtures.

## Glyph Info and managers

Compare the Issue 207 candidate with the current providers before any of it is used.
Then check `GSGlyph.glyphInfo` and `GSGlyphsInfo` in profiles 2, 3 and 4 with real
managers and legal resources:

- Keep raw records unchanged, and keep the difference between a missing glyph, a missing resource and an unsupported feature.
- Constructors, parser, reset, sidebar, filters, counts, caches, reload and the placeholder-font cache.
- Foundation, CoreFoundation, CoreGraphics and CoreText calls, including shared allocation, guards and the error argument.
- The full tables: 72,131 primary and legacy names, 38,206 Chinese positions with four inputs, 11,172 Hangul syllables with 44,289 lookups.
- Names, suffixes, production names, Arabic stages, script and case resets, copied and detached glyphs.
- Custom parameters: order, duplicates, inactive entries, number conversion and raw ROS text.

Unicode 17 results on macOS 27.2 count for that platform only.

## Packages and installer

Test the published App at the declared floor instead of the sibling source. Qualify the
installer and the launcher on macOS and Windows. After the licence inventory, build one
clean set of packages and run all consumers and examples on it. Do not open or replace
excluded providers. Rewrite code with a GPL origin from scratch; keep the notices of BSD
and MIT code.

## Paused

Issue 123 stays paused by the owner. Its branches, original scripts and open checks are
kept. When it starts again, compare them with the current source before anything is
promoted or removed.
