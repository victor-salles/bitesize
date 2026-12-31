# Temporary Pillow security source pin

**Scope:** CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9, affecting Pillow through
13.0.0. The official correction was merged on November 27, 2026, as
[upstream PR #10641](https://github.com/python-pillow/Pillow/pull/10641), commit
[f1d7ae17507a9131ee5f7599dd045a6ef4d40e08](https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08).
The upstream signed commit and archive digest were independently verified.
No published fixed version was available on December 31, 2026.
[13.1.0 is scheduled for January 2](https://github.com/python-pillow/Pillow/milestone/67).

The exact official archive and SHA-256 are pinned in requirements.txt. Pip
verifies the archive hash before building its native wheel. At runtime and in
CI, we check the installed archive provenance and version (13.1.0.dev0),
required image/font codecs, and the upstream corrected arithmetic.

The default PyPI advisory service cannot look up that unreleased version and
reports an unavailable record. We explicitly verify this one source pin rather
than silently dropping it from the scan. Both PyPI and OSV audit the same
installed runtime dependency set. Every unexpected skipped, missing,
duplicate, mismatched or vulnerable package fails CI; OSV must return an
audited entry for the pinned Pillow version and zero known findings. No CVE
ignore flags are used. OSV's commit queries did not distinguish the fixed
commit from its vulnerable parent, so an empty commit query is NOT treated as
proof. The upstream provenance and regression check establish the specific
fix, not comprehensive coverage of unreleased development code.

## Removal (expires after January 5, 2027 UTC)

1. Confirm a published stable release contains the upstream fix and the
   advisory identifies it as patched.
2. Replace the archive requirement with a minimum fixed stable version.
3. Remove the temporary source-provenance/expiry checks and the PyPI
   unavailable-record special case; retain both complete audits and their
   fail-closed inventory checks. Revert the source build dependencies if
   prebuilt official wheels suffice.
4. Run audit, pytest (including EPUB/cover/chart/font regressions), migrations,
   and Docker smoke tests before deployment.
