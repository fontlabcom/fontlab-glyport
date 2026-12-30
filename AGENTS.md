---
this_file: AGENTS.md
---

# Guide for changing fontlab-glyport

Glyport runs Glyphs.app scripts, plugins and Cocoa/Vanilla user interfaces in FontLab.
In the FontLab scripting workspace, read the workspace `AGENTS.md` first; this file adds
the rules of this repository. Then read [PLAN.md](PLAN.md) and [TODO.md](TODO.md).

## Owner priority: functional progress first (2026-11-15)

Future agents must make large, swift advances in working functionality. Prioritize visible user problems and useful, coherent feature increments. This instruction sets the work order and supersedes older requirements to complete exhaustive testing or build test infrastructure before ordinary implementation.

Keep packages coherent and compatible. Check shared APIs, imports and lazy aliases, data formats, dependency direction, object ownership and lifetime, installers, launchers and examples. Update affected providers and consumers together; preserve existing supported behavior and avoid dependency cycles.

During implementation, use the smallest meaningful smoke checks and focused regression tests for the changed behavior and affected package boundaries. Detailed testing, exhaustive coverage, broad performance studies and full acceptance matrices can follow in a later testing pass. Do not let test harnesses, sandbox/supervisor design, repeated unchanged suites, evidence machinery or review paperwork become the main project. Build such infrastructure only when a concrete functional defect or necessary safety constraint requires it.

Record deferred checks and known limits plainly. Do not call untested native, installed or published behavior verified. Keep existing mandatory delivery hooks, preservation rules, licence/privacy obligations, repository exclusions and explicit native/publication holds intact. When one action is held, continue other authorized functional work instead of expanding unrelated infrastructure.

Choose the next substantial useful feature or shared fix and carry its affected providers and consumers together. Timebox supporting investigation; once focused checks establish a usable increment, continue functionality work. Queue detailed testing for a later pass with its concrete remaining checks instead of letting test infrastructure displace product delivery.

## Layout

| Path | Content |
| --- | --- |
| `src/fontlab_glyport/` | The compatibility runtime; the README has a module map |
| `tests/` | Tests that run outside FontLab |
| `native-drivers/`, `realuse/` | Drivers and result checks for runs in FontLab, with fixtures |
| `Scripts/` | Three demo scripts |
| `src_docs/md/`, `src_docs/md/guides/` | Site pages and compatibility guides; `docs/` is generated |

## Boundaries

- Glyport holds Glyphs behavior, including Cocoa and Vanilla. General FontLab and Qt code belongs in fontlabapp; fontParts and UFO belong in Fontport.
- User scripts use App through Fly (`from fly import ap`). The library itself imports App directly, because Fly must not become a dependency.
- `ask_string` returns raw values and keeps Glyphs error behavior. App's `run_text_dialog` turns them into text, so do not use it there.
- FontLab for macOS runs arm64 Python 3.11. Keep imports of host modules lazy: `run_python` stops a script after 5 seconds.
- Unsupported features raise a named error. Do not claim support that no test or FontLab run shows.
- The candidate of Issue 207 is separate from this source. Compare it with the current runtime and its consumers before you use it, and keep its provenance. Issue 123 stays paused. Issue 210 is about a later plugin design.

## Commands

You need arm64 CPython 3.11, uv, Ruff and the sibling checkouts `../fontlab-fontlabapp`
(1.2.44 or later), `../fontlab-python-pens` (1.0.0 or later) and `../fontlab-fly` (1.3.0 or
later). Clear all `SETUPTOOLS_SCM_PRETEND_VERSION*` variables first (see DEPENDENCIES.md)
and set the folders of `FONTLAB_SCRATCH` as in the README. Use a new cache when the App
metadata is old.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="src:../fontlab-fly/src" uv run --no-config --python cpython-3.11-macos-aarch64-none --no-project --with pytest --with fonttools --with fissix --with glyphslib --with-editable ../fontlab-fontlabapp --with-editable ../fontlab-python-pens --with-editable . python -B -m pytest -q -p no:cacheprovider
```

Add `tests/test_*docs.py tests/test_*distribution.py` at the end for the documentation and
distribution tests only. Four archive tests need `GLYPORT_DISTRIBUTION_DIR` with one new
wheel and sdist. The cold-import test starts `python -I`, so App and Pens must be installed
in the test interpreter. `./test.sh` resolves the project with the sibling App and Pens.

```bash
ruff check --no-cache --output-format concise src tests native-drivers
```

Site: use a Python 3.13 environment with `src_docs/requirements.txt` (hash-locked), then
`sh src_docs/build.sh` and `python -m unittest discover -s tests_docs -v`. The pre-push gate
does not run `tests_docs`. A push to `main` rebuilds `docs/`, commits it and checks it with a
second build. Do not edit `docs/` by hand. The workflow must not request Pages builds
itself; a test checks that.

## Pinned files

- Do not run a formatter over the repository. The version 1.2.17 release reformatted pinned data and broke its checksums.
- Keep the bytes of `realuse/` (manifest, fixtures, GetGo notes), of the data in `src/fontlab_glyport/data/` and of the original scripts and plugins.
- Everything in the README below `# Glyport` must also be in `src_docs/md/index.md`, word for word. The README names one App version, the floor of `pyproject.toml`, lists every App module that Glyport imports and repeats no sentence. The text of the nine guides in `src_docs/md/guides/` is pinned by hash in `tests_docs/test_site.py`.
- `install.vfpy` is shared: keep it byte-identical in every installer repository.
- Code is Apache-2.0. Keep the Unicode-3.0 and CC0 terms of the bundled data, `NOTICE` and all licence texts.

## FontLab traps

- PythonQt widgets/models are in QtGui; QObject is in private. Native instances reject extra attributes; Python subclasses cannot shadow native slots. Call protected native event handlers on their native class explicitly.
- Disconnect owned signals before close/deleteLater. Table-item lookups lose Python subclass attributes; retain Python-side state separately. Never negate Qt wrappers; negate coordinates.
- Catch paintEvent exceptions and end QPainter in finally; an escaping exception with an active painter can crash FontLab.
- Imported modules persist across Remopy calls. After closing old handles, load this checkout first, purge stale modules and assert module.__file__; installed canonical sources otherwise shadow tests.
- Client timeouts do not stop host execution. Enforce host deadlines/cancellation through cleanup and receipt writes. Never clear async exceptions with PyThreadState_SetAsyncExc(..., NULL).
- FontLab 9.2.9835 never frees the strings and `fl*` objects that its getters return ([fontlab/fl#8772](https://github.com/Fontlab/fl/issues/8772)). In a loop over a whole font, read names, Unicode values and layers from `package.fgPackage`. FontGate cuts the location off a layer name (`Brace:wt=400` becomes `Brace`), so never use its layer names to find such layers; read those from `flGlyph.layers`.
- FontLab 9.2 can store a background (mask) inside its layer. `getMaskLayer(False)` then returns a view with the id and name of the owner. Delete a mask with `layer.clearMask()`.
- Never read fgPackage on an unregistered flPackage. Never call a native constructor with arguments that are not proven in the C++ source; a wrong count has crashed FontLab. Use keyword arguments for optional native constructor parameters; positional overload dispatch differs from stubs.
- cloneCustom with a nonempty contour map failed on 9784. Shape clones can alter raw connection bits and drop ShapeData notes; node clones on 9787 lose explicit zero/fractional corner_smooth and other scalars. Prove detached ownership and preserve all raw fields.
- Rebinding cloned layers requires takeShapes then re-add after assigning the destination glyph. removeAllShapes drops owner registrations. Prove explicit component reference layers after save/reopen.
- Never notify auto layers; notification can rebuild unrelated composites. Refuse unsafe automatic-dependency renames. UpdateAll can queue unrelated semantic updates; check successive edits and never clear queues or normalize dates to hide changes.
- VFJ save/reopen on 9784 can convert a trailing Smooth cubic control to On. Check reopened node types and closed topology, not coordinates alone.
- Existing pin moves to origin can fail Redo on 9784; new named pins need explicit appearance. Metadata scans through fgGlyph can clear the FontGate note mirror. Preserve native notes, history and dirty state.
- FL.fl.Select/Unselect can crash with a Glyph window active. Require a verified active Font window before selection writes.
- Native text paths can truncate NUL or lose input-method text. Standalone Qt repairs do not clear the PythonQt hold. QFileDialog/QColorDialog can touch shared state despite non-native options; retain dialog restoration gates.

## Proof in FontLab

- Source tests, imports, stubs and standalone Qt do not prove native behavior. A selected fixture does not prove the whole script collection.
- Record the FontLab build and the paths of the installed packages. Compare the complete font, user interface and caches, dirty state, Undo and Redo, and the saved and reopened file. Read the dirty state with `flPackage.getProperty("__has_history_changes")`; window flags are not enough.
- Collect all prepared, changed and pending layer owners before each write. Component history tuples are dependencies, not glyphs.
- Package edits, new glyphs and master writes need App's check for the matching current Font window and a history check on the GUI thread. Recovery restores the data before it checks publication and keeps a failure for a retry. Never clear the native pending queue.

## Live font testing in FontLab (owner instruction, 2026-11-10)

Test, verify and edit in the font that is open in FontLab 9. Don't hold back
because the owner might be working on it. Just work in it. If no font is open,
open a VFJ from `~/Desktop` first (File > Open, or `fontlab.flPackage(path)`
and `flWorkspace.instance().addPackage`). Those VFJs are for agents. Add glyphs,
kerning pairs, elements, contours, masters or anything else the test needs,
and save the files when that helps. This replaces older rules that required an
empty FontLab session or forbade editing open fonts. Only one native run at a
time: use the workspace's shared lock. Don't quit or restart FontLab, and don't
close fonts from Python, because that has crashed the host. Never touch FontLab
preferences, the Output panel and folders, or the global update queues.

## Changes, review and delivery

- Before you edit a symbol, find its callers, tests, exports and documentation. Use the code graph for impact and check stale, empty or unknown results against the source. Check the graph changes again before a commit.
- Work in a separate clone or worktree of the current `origin/main`. FontLab loads the owner's checkout, so a change there is live. Never pull, switch, reset, stash or clean it.
- Commit, tag, push or release only with an explicit order. For read-only Git in the owner's checkout, set `GIT_OPTIONAL_LOCKS=0`.
- Keep at least 80% coverage for every production module that you change. A reviewer who did not write the change must check it before the commit.
- Before you integrate, fetch `origin/main` again, keep both sides' work and all CHANGELOG, PLAN and TODO entries, and run the checks on the merged result. Push through the pre-push hook. Never use `--no-verify`, never force-push and never rewrite published history. Then check the remote commit and its CI run.
- Delegated agents never commit, push or tag. Use one writer for each worktree.
- Before you remove an old branch or file, prove that its work is integrated and that nobody uses it, and keep a recoverable copy of unique work. Keep sealed reports, licences, archives and private data.
- Never publish credentials, private configuration, private paths or private source.
- CHANGELOG holds finished, checked work. TODO holds open work and native checks that still have to run. PLAN holds the larger remaining work. WORK.md holds the current round only.
- Report FontLab, FontGate and pyfontgate defects only as detailed issues in [fontlab/fl](https://github.com/fontlab/fl/issues), with a reproduction and a suggested change. Do not open pull requests for them and never edit the local C++ source.
- For graph work in a separate clone, set `GITNEXUS_HOME` and `GITNEXUS_STORAGE_PATH` to two folders of your own before the first call. Do not use the global MCP defaults, `list-repos`, setup or bootstrap there, and do not edit the global registry. Record the command and settings. If an index lands outside your folders, keep the evidence and get a review before you repair only your own entry; never restore an old copy of the whole registry.

## Release

1. Put the new version at the top of CHANGELOG and commit everything. `release.py` commits all pending changes, untracked files included.
2. Run the pre-push gate by hand first, because the script makes the tag before the push.
3. Run `./release.py`. `uvx gitnextver` commits and tags, `./build.py` builds the tag, then the branch and the tag are pushed together. Every pushed `vX.Y.Z` tag starts `release.yml`, which makes the GitHub release and uploads to PyPI with trusted publishing; no token is needed. `./publish.py` does the same and waits for PyPI.
4. Check the tag, the CI run, the GitHub release and the files on PyPI.

Install only released, checked packages into the FontLab 9 user folder, and record the
installed version first so that it can be restored. The editable installs there belong to
the owner: do not install or uninstall them.
