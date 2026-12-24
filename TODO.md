---
this_file: TODO.md
---

# Open tasks

The codes (C13-…) are the row names of the workspace's native checklist.

## In FontLab, with the released packages

Record the FontLab build and package paths, and compare the whole font, dirty state, Undo, Redo and the reopened file.

- [ ] Backgrounds that FontLab 9.2 stores inside their layer: transforms, Undo, Redo and reopen. In the same session check kerning of a whole master and shared components.
- [ ] C13-06: on all four test fonts check duplicate, interpolating and stored layers, order, exact edits, Undo, Redo and reopen. The iterator for stored-only layers in Transform is still missing.
- [ ] C13-23: review the history guards for deleting and preparing glyphs again (fontlab/fl#8573). Check new glyphs, the current-glyph fallback, Font window edits, focus changes, retry and recovery. Issue 123 stays paused.
- [ ] C13-02/32: run all 17 native rows with their wrappers and resources, including errors and disposal.
- [ ] C13-05/26N/28/36: run a reporter from the installed wheel. Check drawing order, late teardown, `FILTER_MENU` through App's `OwnedMenus.own_menu`, filter Apply, Cancel and window close, export, and the phases that must refuse.
- [ ] C13-29/30/31: run each Vanilla and Cocoa consumer. Check sessions, tabs, boxes and stacks, resize, images, keys, callbacks, tables, choices, numbers, text input methods and repeated close.
- [ ] C13-58: open and close the three report windows of the demo scripts and compare the open documents before and after.
- [ ] C13-17: run the original scripts and keep the full list with every failure.
- [ ] C13-09/53: record font type, URL and file events and the default resources. Run the original manager workflows, including Chinese and Hangul.
- [ ] C13-19/51: edit, refresh and reset names and suffixes with real managers. Check ROS, Arabic, extra Unicode values and the refusals.
- [ ] C13-18/44: check `unicodeLegacy`, global lookup and copy against all 72,131 keys, with collision order and the Arabic refusal.
- [ ] C13-20/40 and C13-21/41: check script, `storeScript`, case and `storeCase` edits and resets with custom managers.
- [ ] C13-39: import and copy layers with no name, an empty name and a name, with master and background, and reopen.
- [ ] Issue 255: run the launcher from the released package: source selection, refusals, cancel and dialogs.
- [ ] Run the CLI `--native` route with an own fixture and receipt, and measure the coverage of the native drivers (0 to 50.98% in the last release audit).
- [ ] Issue 271: run the released installer on macOS and Windows and check each package, Script and Extension. Finish the independent review of the installer.
- [ ] Run the main workflows in FontLab for Windows. Include C13-42/46: text and object parameters outside macOS, order, changes inside lists, moves between owners, Undo and reopen.

## Code and data

- [ ] `same_layer` in `native-drivers/realuse/realuse_oracle.py` raises `AttributeError` for a changed layer that holds only the id of a shared element. Fix it and test with and without locked shared components.
- [ ] Fix the current-layer, Glyph Info and window-lifetime faults that maintained scripts show, together with App and Pens.
- [ ] C13-22/48/49: compare the Issue 207 candidate with the current providers. Run Glyph Info with custom, global and local managers for profiles 2, 3 and 4 and check all six fields and the refusals.
- [ ] C13-43: get legal, exact ROS mappings with their source before replacement is enabled.
- [ ] C13-52: run the loaders P01 to P32 and the document discovery P28 to P31 with legal resources and matching archives.
- [ ] Point the notes about native evidence in the compatibility guide and in `tests/test_glyphsapp_fontlab_bridge.py` to this list instead of `WORK.md`. The guide is pinned by hash.

## Packages, licences and site

- [ ] C13-25: test the App floor (1.2.44) with the published App package and real consumers. The lock still uses the sibling checkout.
- [ ] C13-35: finish the per-file licence inventory, classify the Unicode and CC0 data and run `tests/test_issue111_distribution.py` on new archives.
- [ ] C13-37/38: after that, build from a clean source, record the hashes and check both installed provider sets, their consumers and the authored examples.
- [ ] Look at the [published site](https://code.fontlab.com/fontlab-glyport/) in the light theme.

## Paused by the owner

- [ ] C13-13/16/54: wait until Issue 123 starts again. Then list the remaining 26 + 25 physical checks and the expected results of the 1,580 factory queries, and run the original workflows.
- [ ] Keep the old branches of Issues 123 and 201: `integrate-20261104` (cb791beb), issue-201 (25e0e0ea), `issue-201-archive-20261103` (fd9f5c12) and six `issue-123-*-2026110x` from 77c936ae9. Compare them with `main` and save unique work before removing any.
