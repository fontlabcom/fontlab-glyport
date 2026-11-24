---
this_file: WORK.md
---

## 2026-11-24 — Release and planning checks

The fly-january 0.2.1 merge passed the strict site build and all 37 documentation tests. For this housekeeping round, fresh wheel and sdist checks passed all 13 archive and installer tests. The full runtime suite passed 7,503 tests with three optional API audits skipped on arm64 Python 3.11.14 with Instamix 1.0.18.

The release scripts passed Bash syntax checks and `release.yml` passed actionlint. The v1.2.16 GitHub release run completed its PyPI job. Both published archives matched their PyPI hashes and the sdist installer matched the owner’s source. The required publisher identity is in CHANGELOG.

The documented bare Ruff command passed with Ruff 0.17.5. PLAN and TODO retain the native, provider, licence and owner decisions. Issue 123 remains paused and private Pages publication remains on hold. The recorded App/Pens index failures and incomplete graph results still limit integration and cleanup.
