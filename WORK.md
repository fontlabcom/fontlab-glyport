---
this_file: WORK.md
---

## 2026-12-23 — 1.2.18 documentation

Reconciled the release notes and checked the documented requirements against
the branch. The prior arm64 Python 3.11 record has 30 passing embedded-mask tests
and 135 passing kerning tests. Its kerning-round full suite had 7,508 passes,
30 failures and 10 skips. Later commits restored the data and fixture bytes and
corrected the README contract. The retained records do not show a fresh full
run at branch HEAD.

Seven focused source documentation checks and seven site contract checks
passed. The site checks used the existing generated output.

An isolated call reproduced an `AttributeError` in the real-use comparison of
a changed layer with a bare shared-element ID. Fresh archives, live FontLab,
Windows workflows, the published site’s light theme, and the 1.2.18 CI, GitHub
release and PyPI checks remain open.

## 2026-12-23 — Issue 280 T24, whole-master kerning

On `8368730` a complete plain dict failed on an unchanged missing group,
while an older dict silently deleted a later pair. The first focused run
had 10 failures, including the missing editable copy API. The tool fake now
erases a pair on zero and ignores deletion of an absent pair.

Edit `font.kerning[master.id].copy()` and assign it back. The copy records
the source font and master, glyph IDs, native names and values. The writer
uses the checked pairs even if FontLab's history marker did not advance.
A fresh copy can omit known pairs, including orphans. A nonempty plain dict
must account for every existing pair. An explicit `{}` clears the master.
Independent review reproduced and then verified fixes for a stale cleared
copy and reused IDs in another model.

All 135 focused tests passed. Coverage was 98% each for `kerning.py` and
`fontlab_kerning.py`. Ruff reported the same two findings in
`test_issue106_round16.py` before and after. The arm64 Python 3.11 README
command ran in scratch copies of Glyport, App and Pens because the Pens
build writes a generated version file. The changed source, tests and guide
matched the worktree byte for byte. The full suite went from 7,496 to 7,508
passes with the same 30 failing test IDs and 10 skips in both runs. No
native FontLab or AnekLatin check ran.

## 2026-12-23 — Issue 280 T06, Glyport round 1

Seven of the 30 embedded-mask tests failed on `02af67f`. They reproduced a
stale history entry after a two-anchor replacement, two hint preflight failures,
two sparse-master collisions and two existing-layer collisions. All 30 now
pass, including the auto-layer guard, a subsequent foreground edit and
simulated Undo.

Both offline environments used the frozen App snapshot. Its isolated editable
build used `SETUPTOOLS_SCM_PRETEND_VERSION=1.2.44` because the snapshot lacks
Git metadata. Isolated imports resolved the snapshot's mask module. The two
child-process import failures in the earlier report did not reproduce.

| Full pytest run | Passed before | Passed after | Failures | Errors | Skips |
| --- | ---: | ---: | ---: | ---: | ---: |
| Python 3.14 without Fly on PYTHONPATH | 7,238 | 7,247 | 260 | 16 | 13 |
| arm64 Python 3.11 with Fly on PYTHONPATH | 7,487 | 7,496 | 30 | 0 | 10 |

Failure and error IDs matched exactly within each pair. The Python 3.14
baseline used an archive of `02af67f` with the sibling Fly source available
for tests that explicitly locate it. The focused run covered 86% of
`fontlab_backend.py` (1,655 passed, four skipped). Eleven distribution and
dependency checks passed with a fresh wheel and sdist. Ruff reported the
same two findings in `test_issue106_round16.py` before and after.

The 260 original failures break down as follows. Missing Fly on the import path
accounts for 230 failures and all 16 setup errors. Adding Fly to the Python 3.14
run of those seven files left only two archive checks failing. The remaining
30 failures cover positional-name hashes (17), script-suffix hashes (9), README
length and table parsing (2), and the manifest and GetGo fixture hashes (2).
Those failures were open at this checkpoint. Live FontLab history and
published App availability were outside this offline check.

## 2026-11-24 — Release and planning checks

The fly-january 0.2.1 merge passed the strict site build and all 37 documentation tests. For this housekeeping round, fresh wheel and sdist checks passed all 13 archive and installer tests. The full runtime suite passed 7,503 tests with three optional API audits skipped on arm64 Python 3.11.14 with Instamix 1.0.18.

The release scripts passed Bash syntax checks and `release.yml` passed actionlint. The v1.2.16 GitHub release run completed its PyPI job. Both published archives matched their PyPI hashes and the sdist installer matched the owner’s source. The required publisher identity is in CHANGELOG.

The documented bare Ruff command passed with Ruff 0.17.5. PLAN and TODO retain the native, provider, licence and owner decisions. Issue 123 remains paused and private Pages publication remains on hold. The recorded App/Pens index failures and incomplete graph results still limit integration and cleanup.
